"""Draw the shareable company images from the program data. No model involved.

    .venv/bin/python build_infographics.py     # -> infographics/*.html and *.png

One dot is one speaker, counted once per company even if they spoke at two
events (the dot is then split). PNGs are rendered with Google Chrome."""
from __future__ import annotations

import collections
import html
import pathlib
import subprocess

import sessions as S

OUT = pathlib.Path(__file__).parent / "infographics"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
W, H = 1080, 1350
# Not the Atlas conference colors: those are too close for color-blind readers.
CONF = {"london-2026": ("London", "#157347"), "boston-2026": ("Boston (AI)", "#4a9be8"),
        "sf-2026": ("San Francisco", "#e0861a"), "nyc-2026": ("New York (AI)", "#7b2fa6")}
TOP = 4            # rows for companies with at least this many speakers

CSS = f"""
*{{box-sizing:border-box}} html,body{{margin:0}}
body{{width:{W}px;height:{H}px;background:#F7F6F2;color:#202725;padding:64px 64px 48px;display:flex;flex-direction:column;
 font-family:-apple-system,"SF Pro Text","Segoe UI",Roboto,sans-serif;overflow:hidden}}
.kick{{font-size:24px;font-weight:600;color:#087581;margin:0 0 14px}}
h1{{font-family:"Iowan Old Style","Palatino Linotype",Palatino,Georgia,serif;font-weight:600;font-size:66px;line-height:1.06;letter-spacing:-.02em;margin:0}}
.sub{{font-size:27px;line-height:1.4;color:#4f5853;margin:18px 0 0}}
.key{{display:flex;flex-wrap:wrap;gap:8px 28px;font-size:23px;color:#4f5853;margin:28px 0 0;align-items:center}}
.key span{{display:flex;gap:10px;align-items:center}} .key i{{width:22px;height:22px;border-radius:50%}}
.rows{{margin:22px 0 0;border-top:2px solid #DDDFD8}}
.row{{display:grid;grid-template-columns:196px 1fr 52px;align-items:center;height:59px;border-bottom:1px solid #DDDFD8}}
.row b{{font-size:28px;font-weight:600}} .row em{{font-style:normal;font-size:30px;font-weight:700;text-align:right;font-variant-numeric:tabular-nums}}
.dots{{display:flex;gap:7px}} .dots i{{width:37px;height:37px;border-radius:50%}}
.facts{{display:grid;grid-template-columns:1fr 1fr;gap:20px;margin:auto 0}}
.fact{{background:#e1eff0;border-radius:18px;padding:22px 26px}}
.fact strong{{display:block;font-size:44px;line-height:1.1;font-family:"Iowan Old Style",Palatino,Georgia,serif}}
.fact p{{font-size:24px;line-height:1.35;margin:8px 0 0;color:#35403c}}
.foot{{font-size:19px;line-height:1.4;color:#626b66;margin:0}}
.names{{flex:1;margin:26px 0 20px;display:flex;flex-direction:column;justify-content:space-between}}
.names h2{{font-size:21px;color:#087581;font-weight:600;margin:0 0 6px}}
.names p{{margin:0;line-height:1.42}} .names s{{text-decoration:none;white-space:nowrap}} .names u{{text-decoration:none;color:#a9b0aa;padding:0 .32em}}
"""


def people(company: str) -> list[list[str]]:
    """The conferences each of the company's speakers spoke at."""
    order = list(CONF)
    who = [sorted({x["conference"] for x in p["sessions"]}, key=order.index)
           for p in S.speakers_by_company(company)["speakers"]]
    return sorted(who, key=lambda c: [order.index(x) for x in c])


def dot(confs: list[str]) -> str:
    cs = [CONF[c][1] for c in confs]
    step = 100 / len(cs)
    stops = ",".join(f"{c} {i * step:.1f}% {(i + 1) * step:.1f}%" for i, c in enumerate(cs))
    return f'<i style="background:linear-gradient(90deg,{stops})"></i>'


def page(body: str, title: str) -> str:
    return (f'<!doctype html><html lang="en"><meta charset="utf-8"><title>{title}</title>'
            f"<style>{CSS}</style><body>{body}</body></html>")


def ranking(cs: list[dict]) -> str:
    top = [c for c in cs if c["speakers"] >= TOP]
    rows, split = "", False
    for c in top:
        who = people(c["company"])
        if len(who) != c["speakers"]:
            raise SystemExit(f"{c['company']}: {len(who)} people found but {c['speakers']} counted")
        split |= any(len(x) > 1 for x in who)
        rows += (f'<div class="row"><b>{html.escape(c["company"])}</b>'
                 f'<div class="dots">{"".join(map(dot, who))}</div><em>{c["speakers"]}</em></div>')
    one = sum(c["speakers"] == 1 for c in cs)
    every = [c["company"] for c in cs if len(c["conferences"]) == len(CONF)]
    key = "".join(f'<span><i style="background:{c}"></i>{n}</span>' for n, c in CONF.values())
    return page(f"""<p class="kick">QCon 2026 · four conferences</p>
<h1>{len(cs)} organizations had speakers at QCon. Most had just one.</h1>
<p class="sub">The {len(top)} with {TOP} or more. Each dot is one speaker{"; a split dot spoke at two events" if split else ""}.</p>
<div class="key">{key}</div><div class="rows">{rows}</div>
<div class="facts"><div class="fact"><strong>{one} of {len(cs)}</strong><p>organizations had a single speaker</p></div>
<div class="fact"><strong>{" and ".join(every)}</strong><p>{"is the only one" if len(every) == 1 else "are the only ones"} with speakers at all four conferences</p></div></div>
<p class="foot">Unofficial. Counted from job titles on the public session pages of QCon London, QCon AI Boston, QCon San Francisco and QCon AI New York. Each person is counted once per organization.</p>""",
                "QCon 2026: organizations with the most speakers")


def everyone(cs: list[dict]) -> str:
    groups = collections.defaultdict(list)
    for c in cs:
        groups[c["speakers"] if c["speakers"] < TOP else TOP].append(c["company"])
    label = {TOP: f"{TOP} or more speakers", 3: "3 speakers", 2: "2 speakers", 1: "1 speaker"}
    size = {TOP: 34, 3: 27, 2: 23, 1: 19}
    blocks = "".join(
        f'<div><h2>{label[n]} · {len(groups[n])} organizations</h2><p style="font-size:{size[n]}px;font-weight:{600 if n > 2 else 400}">'
        + " ".join(f"<s>{html.escape(x)}{'<u>·</u>' if k < len(groups[n]) - 1 else ''}</s>"
                     for k, x in enumerate(sorted(groups[n], key=str.lower))) + "</p></div>"
        for n in sorted(groups, reverse=True))
    return page(f"""<p class="kick">QCon 2026 · four conferences</p>
<h1 style="font-size:54px">All {len(cs)} organizations with a speaker. Is yours here?</h1>
<div class="names">{blocks}</div>
<p class="foot">Unofficial. From job titles on the public session pages of QCon London, QCon AI Boston, QCon San Francisco and QCon AI New York. Speakers whose title names no organization are not included.</p>""",
                "QCon 2026: every organization")


def main() -> None:
    OUT.mkdir(exist_ok=True)
    cs = S.rank_companies()["companies"]
    for name, doc in (("companies-1-ranking", ranking(cs)), ("companies-2-everyone", everyone(cs))):
        f = OUT / f"{name}.html"
        f.write_text(doc)
        subprocess.run([CHROME, "--headless=new", "--hide-scrollbars", "--force-device-scale-factor=2",
                        f"--window-size={W},{H}", f"--screenshot={f.with_suffix('.png')}", f.as_uri()],
                       check=True, capture_output=True, timeout=60)
        print(f"wrote {f.with_suffix('.png')}")


if __name__ == "__main__":
    main()
