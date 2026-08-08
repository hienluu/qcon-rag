#!/usr/bin/env python3
"""Parse downloaded QCon session pages into sessions.jsonl.

Reads the HTML in boston-2026/ (plus its manifest.jsonl for url mapping) and
emits one JSON record per session. Every extracted field is nullable: pages
vary (16/52 have no Topics, unconference sessions have no Speaker), so a
missing field yields null/[] and is reported in the coverage summary rather
than raising.
"""
from __future__ import annotations

import json
import pathlib
import re
from html.parser import HTMLParser

HTML_DIR = pathlib.Path(__file__).parent / "boston-2026"
OUT = pathlib.Path(__file__).parent / "boston-2026-sessions.jsonl"
CONFERENCE = "QCon AI Boston"
YEAR = 2026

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
        if paras := div.paragraphs():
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


def parse_date(raw: str | None) -> dict:
    out = {"date_raw": raw, "day_of_week": None, "date": None,
           "start_time": None, "timezone": None, "duration_minutes": None}
    if not raw or not (m := DATE_RE.search(raw)):
        return out
    out["day_of_week"] = m["dow"]
    if (mon := MONTHS.get(m["mon"].title())):
        out["date"] = f"{YEAR}-{mon:02d}-{int(m['day']):02d}"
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


def parse_file(path: pathlib.Path, url: str | None, kind: str, slug: str) -> dict:
    html_text = path.read_text(encoding="utf-8", errors="replace")
    frag = main_fragment(html_text)
    root = parse_dom(frag) if frag else Node("#root")

    h1 = root.find("h1")
    abstract = extract_abstract(root)
    rec = {
        "id": f"boston2026/{kind}/{slug}",
        "url": url,
        "conference": CONFERENCE,
        "year": YEAR,
        "kind": kind,
        "slug": slug,
        "title": (h1.text() if h1 else None) or None,
        "abstract": "\n\n".join(abstract) or None,
        "abstract_paragraphs": abstract,
        "speakers": extract_speakers(root),
        "location": sidebar_value(root, "Location"),
        "topics": extract_topics(root),
        "source_file": path.name,
    }
    rec.update(parse_date(sidebar_value(root, "Date")))
    return rec


# --------------------------------------------------------------------------
def main() -> None:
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
        records.append(parse_file(f, m.get("url"), kind, slug))

    OUT.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in records))

    # coverage report — which nullable fields are actually null
    n = len(records)
    print(f"wrote {OUT.name}: {n} records\n")
    print(f"{'field':<20} {'present':>8}  missing")
    for field in ("title", "abstract", "speakers", "date", "start_time",
                  "duration_minutes", "location", "topics", "url"):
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
