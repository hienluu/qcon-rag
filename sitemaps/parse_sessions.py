#!/usr/bin/env python3
"""Parse downloaded QCon session pages into <conf>-sessions.jsonl.

    python sitemaps/parse_sessions.py --conf sf-2026

Reads the conference's HTML dir (plus its manifest.jsonl for url mapping) and
emits one JSON record per session. Every extracted field is nullable: pages
vary (16/52 Boston pages have no Topics, unconference sessions have no Speaker),
so a missing field yields null/[] and is reported in the coverage summary rather
than raising.

Three page layouts exist. Boston uses a sidebar of labelled <h4>s; SF puts date,
time, duration and room in one hero line and the rest in labelled <h2> cards
(detected by the hero title id); NYC has a similar hero marked by an `ai-tag`
span, publishes no duration, topics or track, and separates the room with "·".
"""
from __future__ import annotations

import argparse
import datetime
import json
import pathlib
import re
from html.parser import HTMLParser

import conferences

HERE = pathlib.Path(__file__).parent

VOID = {"img", "br", "hr", "input", "meta", "link", "source", "area", "base", "col"}
MONTHS = {m: i for i, m in enumerate(
    "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(), 1)}


# --------------------------------------------------------------------------
# minimal DOM
# --------------------------------------------------------------------------
class Node:
    __slots__ = ("tag", "attrs", "children", "parent")

    def __init__(self, tag, attrs=None, parent=None):
        self.tag, self.attrs, self.children, self.parent = tag, attrs or {}, [], parent

    @property
    def cls(self) -> str:
        return self.attrs.get("class") or ""

    def walk(self):
        for c in self.children:
            if isinstance(c, Node):
                yield c
                yield from c.walk()

    def find_all(self, tag=None, cls_has=None, text=None):
        out = []
        for n in self.walk():
            if tag and n.tag != tag:
                continue
            if cls_has and not all(t in n.cls for t in cls_has):
                continue
            if text is not None and n.text() != text:
                continue
            out.append(n)
        return out

    def find(self, *a, **kw):
        r = self.find_all(*a, **kw)
        return r[0] if r else None

    def text(self) -> str:
        parts = []
        for c in self.children:
            parts.append(c if isinstance(c, str) else c.text())
        return re.sub(r"\s+", " ", " ".join(p for p in parts if p)).strip()

    def paragraphs(self) -> list[str]:
        return [t for p in self.find_all("p") if (t := p.text())]

    def blocks(self) -> list[str]:
        """Paragraphs, headings and list items in document order.

        paragraphs() alone drops <li> text, and abstracts put their key
        takeaways in bullet lists. List items keep a "- " marker so they read
        as a list in chunk text; a <p> inside an <li> is part of that item."""
        out: list[str] = []

        def visit(n: "Node") -> None:
            for c in n.children:
                if not isinstance(c, Node):
                    continue
                if c.tag in ("p", "li", "h2", "h3", "h4", "h5"):
                    if t := c.text():
                        out.append(f"- {t}" if c.tag == "li" else t)
                else:
                    visit(c)

        visit(self)
        return out

    def next_sibling(self, tag):
        """First following sibling with the given tag."""
        if not self.parent:
            return None
        sibs = [c for c in self.parent.children if isinstance(c, Node)]
        try:
            i = sibs.index(self)
        except ValueError:
            return None
        return next((s for s in sibs[i + 1:] if s.tag == tag), None)


class DOM(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("#root")
        self.cur = self.root

    def handle_starttag(self, tag, attrs):
        n = Node(tag, dict(attrs), self.cur)
        self.cur.children.append(n)
        if tag not in VOID:
            self.cur = n

    def handle_startendtag(self, tag, attrs):
        self.cur.children.append(Node(tag, dict(attrs), self.cur))

    def handle_endtag(self, tag):
        n = self.cur
        while n is not self.root:
            if n.tag == tag:
                self.cur = n.parent
                return
            n = n.parent

    def handle_data(self, data):
        if data.strip():
            self.cur.children.append(data)


def parse_dom(fragment: str) -> Node:
    d = DOM()
    d.feed(fragment)
    return d.root


# --------------------------------------------------------------------------
# field extraction
# --------------------------------------------------------------------------
def main_fragment(html_text: str) -> str | None:
    i, j = html_text.find("<main"), html_text.find("</main>")
    if i == -1 or j == -1:
        return None
    frag = html_text[i:j]
    return re.sub(r"<script.*?</script>|<style.*?</style>", "", frag, flags=re.S)


def extract_abstract(root: Node) -> list[str]:
    """First non-empty .prose block — the talk body, before the Speaker rule."""
    for div in root.find_all("div", cls_has=["prose"]):
        if "mt-4" in div.cls:          # speaker bio, not abstract
            continue
        if paras := div.blocks():
            return paras
    return []


def extract_speakers(root: Node) -> list[dict]:
    """Detail blocks in the left column. The sidebar repeats name+tagline only,
    so keying off .mb-12.md:flex avoids double-counting."""
    speakers = []
    for blk in root.find_all("div", cls_has=["mb-12", "md:flex"]):
        name_el = blk.find("h4")
        if not name_el or not name_el.text():
            continue
        tagline_el = next((p for p in blk.find_all("p")
                           if "font-mono" in p.cls and "text-skin-accent" in p.cls), None)
        bio_el = blk.find("div", cls_has=["mt-4", "prose"])
        profile = next((a.attrs.get("href") for a in blk.find_all("a")
                        if (a.attrs.get("href") or "").startswith("/speakers/")), None)
        photo = next((i.attrs.get("src") for i in blk.find_all("img")), None)
        socials = {}
        for a in blk.find_all("a"):
            label, href = a.attrs.get("aria-label"), a.attrs.get("href")
            if label and href:
                socials[label.lower()] = href
        speakers.append({
            "name": name_el.text() or None,
            "tagline": (tagline_el.text() if tagline_el else None) or None,
            "bio": "\n\n".join(bio_el.paragraphs()) if bio_el else None,
            "profile_url": profile,
            "photo_url": photo,
            "socials": socials or None,
        })
    return speakers


def sidebar_value(root: Node, label: str) -> str | None:
    for h4 in root.find_all("h4"):
        if h4.text() == label and "uppercase" in h4.cls:
            p = h4.next_sibling("p")
            if p and p.text():
                return p.text()
    return None


def extract_topics(root: Node) -> list[str]:
    for h4 in root.find_all("h4"):
        if h4.text() == "Topics" and h4.parent:
            tags = [c.text() for c in h4.parent.children
                    if isinstance(c, Node) and c.tag in ("a", "span")
                    and "rounded-xl" in c.cls and c.text()]
            if tags:
                return tags
    return []


DATE_RE = re.compile(
    r"(?P<dow>\w+)\s+(?P<mon>\w{3})\w*\s+(?P<day>\d{1,2})"
    r"(?:\s*/\s*(?P<time>\d{1,2}:\d{2}\s*[AP]M)\s*(?P<tz>[A-Z]{2,4}))?"
    r"(?:\s*\(\s*(?P<dur>\d+)\s*(?P<unit>minute|hour)s?\s*\))?", re.I)


def parse_date(raw: str | None, year: int) -> dict:
    out = {"date_raw": raw, "day_of_week": None, "date": None,
           "start_time": None, "timezone": None, "duration_minutes": None}
    if not raw or not (m := DATE_RE.search(raw)):
        return out
    out["day_of_week"] = m["dow"]
    if (mon := MONTHS.get(m["mon"].title())):
        out["date"] = f"{year}-{mon:02d}-{int(m['day']):02d}"
    if m["time"]:
        t = m["time"].replace(" ", "").upper()
        hh, mm = int(t[:-5].split(":")[0]), t[:-2].split(":")[1]
        if t.endswith("PM") and hh != 12:
            hh += 12
        elif t.endswith("AM") and hh == 12:
            hh = 0
        out["start_time"] = f"{hh:02d}:{mm}"
    out["timezone"] = m["tz"]
    if m["dur"]:                       # sidebar uses "50 minutes" or "1 hours"
        mult = 60 if (m["unit"] or "minute").lower() == "hour" else 1
        out["duration_minutes"] = int(m["dur"]) * mult
    return out


# --------------------------------------------------------------------------
# SF layout: hero line + labelled <h2> cards
# --------------------------------------------------------------------------
# "Monday Nov 16 / 11:45AM PST (50 minutes), Seacliff ABC at Hyatt Regency, San Francisco"
# "Monday Nov 16 / 09:00AM PST (1 hour 10 minutes), Grand Ballroom at Hyatt Regency, ..."
SF_DUR_RE = re.compile(r"\((?:\s*(?P<h>\d+)\s*hours?)?(?:\s*(?P<m>\d+)\s*minutes?)?\s*\)")


def sf_hero(root: Node) -> tuple[Node | None, str | None]:
    for h1 in root.find_all("h1"):
        if h1.attrs.get("id") in ("session-title", "keynote-title"):
            p = h1.next_sibling("p")
            return h1, (p.text() if p else None) or None
    return None, None


def sf_card(root: Node, label: str) -> Node | None:
    """The card whose <h2> heading is `label` (Speaker, Abstract, Topics, ...)."""
    for h2 in root.find_all("h2"):
        if h2.text() == label and h2.parent:
            return h2.parent
    return None


def sf_schedule(raw: str | None, year: int) -> dict:
    out = parse_date(raw, year)
    out["location"] = None
    if out["date"]:
        # The site occasionally mislabels the weekday ("Monday Nov 17" on a
        # sponsored slot). The calendar date is the consistent field; derive the
        # weekday from it so "Tuesday" filters can't miss that session.
        out["day_of_week"] = datetime.date.fromisoformat(out["date"]).strftime("%A")
    if not raw:
        return out
    if (m := SF_DUR_RE.search(raw)) and (m["h"] or m["m"]):
        out["duration_minutes"] = int(m["h"] or 0) * 60 + int(m["m"] or 0)
    _, sep, place = raw.partition("),")
    if sep and (room := place.split(" at ", 1)[0].strip()):
        out["location"] = room
    return out


def sf_speakers(root: Node) -> list[dict]:
    """Speaker card only shows name + tagline; bios live on the profile page."""
    card = sf_card(root, "Speaker")
    speakers = []
    for entry in (card.find_all("div", cls_has=["speaker-entry"]) if card else []):
        name_el = entry.find("h3")
        if not name_el or not name_el.text():
            continue
        tagline_el = name_el.next_sibling("p")
        profile = next((a.attrs.get("href") for a in entry.find_all("a")
                        if (a.attrs.get("href") or "").startswith("/speakers/")), None)
        photo = next((i.attrs.get("src") for i in entry.find_all("img")), None)
        speakers.append({
            "name": name_el.text(),
            "tagline": (tagline_el.text() if tagline_el else None) or None,
            "bio": None,
            "profile_url": profile,
            "photo_url": photo,
            "socials": None,
        })
    return speakers


def sf_fields(root: Node, title_el: Node, hero: str | None, year: int) -> dict:
    abstract_card = sf_card(root, "Abstract")
    prose = abstract_card.find("div", cls_has=["prose"]) if abstract_card else None
    abstract = prose.blocks() if prose else []
    topics_card = sf_card(root, "Topics")
    track_card = sf_card(root, "Part of the track")
    track_el = track_card.find("span") if track_card else None
    return {
        "title": title_el.text() or None,
        "abstract_paragraphs": abstract,
        "speakers": sf_speakers(root),
        # linked topics are <a>, unlinked ones <span>
        "topics": [t for n in (topics_card.walk() if topics_card else [])
                   if n.tag in ("a", "span") and "rounded-md" in n.cls and (t := n.text())],
        "track": (track_el.text() if track_el else None) or None,
        **sf_schedule(hero, year),
    }


# --------------------------------------------------------------------------
# NYC layout
# --------------------------------------------------------------------------
def nyc_hero(root: Node) -> Node | None:
    return next((s for s in root.find_all("section")
                 if s.find("span", cls_has=["ai-tag"]) and s.find("h1")), None)


def nyc_abstract(root: Node) -> list[str]:
    card = sf_card(root, "Abstract")
    prose = card.find("div", cls_has=["prose"]) if card else None
    return prose.blocks() if prose else []


def nyc_speakers(root: Node) -> list[dict]:
    card = next((c for label in ("Speaker", "Speakers", "Keynote speaker", "Keynote speakers")
                 if (c := sf_card(root, label))), None)
    speakers = []
    for a in (card.find_all("a") if card else []):
        href = a.attrs.get("href") or ""
        if not href.startswith("/speakers/") or not a.parent:
            continue
        ps = [p.text() for p in a.parent.find_all("p")]
        if not ps or not ps[0]:
            continue
        img = a.parent.parent.find("img") if a.parent.parent else None
        speakers.append({
            "name": ps[0],
            "tagline": (ps[1] if len(ps) > 1 else None) or None,
            "bio": None,
            "profile_url": href,
            "photo_url": img.attrs.get("src") if img else None,
            "socials": None,
        })
    return speakers


def nyc_fields(root: Node, hero: Node, year: int) -> dict:
    # "Wednesday Dec 16 / 10:30AM EST · Newport GBR 2" (room sometimes absent).
    # A second hero line gives the event's date range; require the time.
    raw = next((t for p in hero.find_all("p")
                if re.search(r"/ *\d{1,2}:\d{2}", t := p.text())), None)
    when = parse_date(raw, year)
    if when["date"]:
        when["day_of_week"] = datetime.date.fromisoformat(when["date"]).strftime("%A")
    return {
        "title": hero.find("h1").text() or None,
        "abstract_paragraphs": nyc_abstract(root),
        "speakers": nyc_speakers(root),
        "topics": [],                       # not published on NYC pages
        "track": None,
        "location": ((raw or "").partition("·")[2].strip() or None),
        **when,
    }


def boston_fields(root: Node, year: int) -> dict:
    h1 = root.find("h1")
    return {
        "title": (h1.text() if h1 else None) or None,
        "abstract_paragraphs": extract_abstract(root),
        "speakers": extract_speakers(root),
        "topics": extract_topics(root),
        "track": None,                      # Boston pages don't name a track
        "location": sidebar_value(root, "Location"),
        **parse_date(sidebar_value(root, "Date"), year),
    }


def parse_file(path: pathlib.Path, url: str | None, kind: str, slug: str,
               conf: dict) -> dict:
    html_text = path.read_text(encoding="utf-8", errors="replace")
    frag = main_fragment(html_text)
    root = parse_dom(frag) if frag else Node("#root")

    title_el, hero = sf_hero(root)
    if title_el:
        f = sf_fields(root, title_el, hero, conf["year"])
    elif nyc := nyc_hero(root):
        f = nyc_fields(root, nyc, conf["year"])
    else:
        f = boston_fields(root, conf["year"])
    abstract = f.pop("abstract_paragraphs")
    return {
        "id": f"{conf['id_prefix']}/{kind}/{slug}",
        "url": url,
        "conference": conf["name"],
        "conference_id": conf["id"],
        "year": conf["year"],
        "kind": kind,
        "slug": slug,
        "title": f.pop("title"),
        "abstract": "\n\n".join(abstract) or None,
        "abstract_paragraphs": abstract,
        "speakers": f.pop("speakers"),
        "location": f.pop("location"),
        "topics": f.pop("topics"),
        "track": f.pop("track"),
        "source_file": path.name,
        **f,                                # date_raw, day_of_week, date, start_time, ...
    }


# --------------------------------------------------------------------------
def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--conf", default=conferences.DEFAULT, choices=list(conferences.CONFERENCES))
    conf = conferences.get(ap.parse_args().conf)
    HTML_DIR, OUT = HERE / conf["html_dir"], HERE / conf["out"]

    manifest = {}
    mpath = HTML_DIR / "manifest.jsonl"
    if mpath.exists():
        for line in mpath.read_text().splitlines():
            if line.strip():
                m = json.loads(line)
                manifest[m["file"]] = m

    records = []
    for f in sorted(HTML_DIR.glob("*.html")):
        m = manifest.get(f.name, {})
        kind = m.get("kind") or f.name.split("-", 1)[0]
        slug = m.get("slug") or f.stem.split("-", 1)[1]
        records.append(parse_file(f, m.get("url"), kind, slug, conf))

    OUT.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in records))

    # coverage report — which nullable fields are actually null
    n = len(records)
    print(f"wrote {OUT.name}: {n} records\n")
    print(f"{'field':<20} {'present':>8}  missing")
    for field in ("title", "abstract", "speakers", "date", "start_time",
                  "duration_minutes", "location", "topics", "track", "url"):
        missing = [r for r in records if not r.get(field)]
        print(f"{field:<20} {n - len(missing):>4}/{n:<3}  "
              + (", ".join(r["slug"][:34] for r in missing[:3])
                 + (f" +{len(missing) - 3} more" if len(missing) > 3 else "")))
    multi = [r for r in records if len(r["speakers"]) > 1]
    print(f"\nmulti-speaker sessions: {len(multi)}")
    nobio = [r for r in records for s in r["speakers"] if not s["bio"]]
    print(f"speakers missing bio:   {len(nobio)}")


if __name__ == "__main__":
    main()
