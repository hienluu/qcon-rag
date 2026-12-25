---
name: Program Atlas
description: "An editorial research brief over four QCon programs: paper-toned
  surfaces, a serif for statements and a sans for everything scanned, a blue
  accent that marks what is interactive or synthesized, tinted panels for the
  key moments, and conference colors for provenance."
applies-to: static/atlas.html (the explorer, static/index.html, is a separate
  glass-box tool and does not follow this file)

colors:
  # light                          # dark
  bg:        "#f6f5f1"             # "#141412"   page; warm paper, never pure white
  surface:   "#ffffff"             # "#1c1c19"   the one raised level: dialog, ask box, expanded row
  surface-2: "#efede7"             # "#24241f"   tonal fills: map tiles, segment track, chips at rest
  line:      "#dcd9d0"             # "#33332d"   hairlines between rows and sections
  line-2:    "#c9c5ba"             # "#45453d"   control outlines (pills, inputs)
  fg:        "#1c1b18"             # "#ecebe6"   all body text
  dim:       "#5f5c54"             # "#a8a59b"   secondary text, eyebrows
  dimmer:    "#8c887d"             # "#77746b"   meta lines, counts; never for anything a reader must read
  accent:    "#1f5f8b"             # "#7db4dc"   links, focus ring, the Ask button, progress
  accent-soft: "#e3edf4"           # "#1d2a33"   hover and selection tint only
  warn:      "#a4461d"             # "#e48a5c"   review mode and "not covered" only
  warn-soft: "#f8e7dc"             # "#33231a"
  ldn:       "#3f8a4f"             # "#74c387"   QCon London
  bos:       "#2b7a9e"             # "#5fb3d6"   QCon AI Boston
  sf:        "#c9731c"             # "#e6a05a"   QCon San Francisco
  nyc:       "#7d4fa8"             # "#b38ad9"   QCon AI New York

palettes: |
  The tokens above are the default palette ("Current"). The five candidates
  from PROGRAM_ATLAS_COLOR_SYSTEM.md override the same tokens via
  :root[data-palette]: teal (Editorial Teal, the doc's recommendation), slate,
  olive, indigo, amber. Light values are the doc's; dark values (except
  Teal's, which the doc gives) and surface2/line2/dimmer/tints are derived.
  Every text pair passes WCAG AA, which needed darker light accents:
  teal #087F8C->#087581, slate #2563EB->#2461e6, amber #A65D16->#9f5915.
  line2 is the control border (>=3:1); line is decorative.
  Mode: Auto follows the OS; Light or Dark force it via :root[data-theme],
  and every dark rule has a [data-theme="dark"] twin. The header shows all
  three as an icon switch (half circle, sun, moon; the current one pressed
  and accent-colored) because a single cycling "Auto" button didn't say what
  it controlled. The same switch, with text labels, heads the "Appearance"
  drawer (the tab on the right window edge) above the palettes. Both are
  kept per browser.
  New components use tokens only (including --on-accent for text on accent
  fills and --error), never literal colors.

typography:
  serif: '"Iowan Old Style","Palatino Linotype",Palatino,Georgia,serif'
  sans:  '-apple-system,BlinkMacSystemFont,"Segoe UI",Inter,Roboto,sans-serif'
  mono:  'ui-monospace,SFMono-Regular,Menlo,Consolas,monospace'

radius: {sm: 6px, md: 10px, lg: 14px, full: 999px}
spacing: 4px base; 8 / 12 / 16 / 24 / 32 / 48 in use
measure: 70ch for any paragraph a reader is meant to read
---

# Program Atlas design

## Overview

The Atlas is read by staff engineers, architects and directors who want to
know what practitioners are doing about a problem. It should feel like a
well-edited research brief: quiet, dense where density helps, and honest
about where its claims come from. The voice is the *program's*, not ours, so
the chrome stays out of the way and the talks carry the page.

Three moves define it:

1. **Two voices.** The serif is for the few things a reader *reads as a
   statement*: the question, the answer's takeaway, theme names, talk titles
   in the dialog. Everything scanned or operated is sans: approach names and
   summaries, section headings, the rail, lists, controls, meta. Hierarchy
   comes from size and from switching family, not from heavy weights.
2. **Cards for things you open, tints for things that matter.** Approaches,
   and rail items are `surface` cards with a 1px `line` border that
   turns `accent` on hover or when open. The takeaway sits in the tinted lens
   panel (`accent-soft`, 3px `accent` left border), and so does the blind-spot
   card; quotes sit on a neutral `surface-2` panel. Never a card inside a card.
3. **Color has jobs.** The page is not monochrome, but every color means
   something: `accent` (blue) marks interaction and the Atlas's own
   synthesis (lens labels, "Atlas synthesis", evidence-kind labels); the four
   conference colors mark provenance (badges, dots, and the tint of citation
   chips); `warn` is for review mode and "not covered".
   (Revised 2026-12-07: a hairline-only, near-monochrome version read as
   too plain; the tinted panels and cards were restored.)

## Typography

| Role | Family | Size / line | Weight | Used for |
|---|---|---|---|---|
| page-title | serif | 24 / 1.25, 21 on mobile | 500 | map intro sentence |
| theme-title | serif | 34 / 1.15 | 600 | theme name |
| question | serif | 26 / 1.25, 22 on mobile | 600 | the asked question; kept near the takeaway's size because the reader already knows it |
| takeaway | serif | 20 / 1.45 | 400 | the answer's takeaway (30 words max), theme tagline |
| section | sans | 19 / 1.3 | 600 | section headings, sentence case ("What the talks describe") |
| row-title | sans | 16 / 1.35 | 600 | approach names, talk titles in lists |
| body | sans | 15 / 1.6 | 400 | approach summary and detail, rail text |
| eyebrow | sans | 12 / 1.3, `.06em` tracking, uppercase | 700 | sparingly: the lens label above the takeaway, conference names |
| meta | sans | 13 / 1.4 | 400 | speakers, companies, counts |
| micro | sans | 11 / 1.3 | 700 | conference badges, "new to you" |
| mono | mono | 13 | 400 | numbers in tiles only |

- Serif text is never bold beyond 600, and never used for a button label.
- Italic serif is for the theme tagline only.
- No text below 11px. `dimmer` text is never the only place a fact appears.

## Layout

- Container 1240px, 20px gutters, 16px under 600px. No horizontal scroll at
  any width.
- Reading pages (theme, answer) are a main column plus a 300px rail; the rail
  drops below the main column under 960px and becomes collapsed sections.
- Vertical rhythm: 32px between sections, 12–16px inside a row, 8px between
  related controls.
- The map is the only page that uses a grid of objects; everything else is a
  single column of rows.

## Components

### Conference badge and dot
`LDN` `BOS` `SF` `NYC` in micro type, white on the conference color, radius
`sm`. A 10px dot in the same color is the compact form, and is always paired
with text ("3 talks · NYC, BOS"), never shown alone. A mix bar (6–8px,
segments in conference colors) shows a theme's spread across events on the
map. These are the only places conference colors appear.

### Theme list (front page)
One panel per area in an even two-column grid (one column below 960px), with
an `accent-soft` header band: area name, "6 themes · 63 talks". Inside, one
hairline row per theme, most talks first: serif name, one short sans line
(about 60 characters, never clipped), mix bar, count. Every bar shares one
scale across the page, so length means talks and any two can be compared.
With conferences filtered, counts show only those and the other segments dim.
Short lines live in `insights/overrides.json` (`short`), editable in Review
mode; the full tagline is on the theme page.

### Ask box
The one prominent control: `surface`, `line-2` border, radius 12px, focus
border `accent`. The Ask button is the only filled `accent` button in the
product.

### Section heading
Sentence-case `section` heading, optionally followed by a `meta` note
("4 approaches · 11 talks"). Sections have no borders or fills of their own;
32px or more of space separates them. Uppercase eyebrows are reserved for
small labels, not section titles.

### Card and row
Approaches, follow-up suggestions and the blind spot are cards: `surface`
fill, 1px `line` border, radius `md`, 10px apart; hover or open turns the
border `accent` (approach cards also carry a 3px left border that turns
`accent` when open). The blind-spot card always has the `accent` border.
Talk lists stay as hairline rows, since they are long and uniform.

### Talk row
Conference badge, then the title as a `row-title` button (opens the dialog),
then speakers with companies in `meta`. Keynotes say "keynote" in the meta
line, not with a second badge.

### Citation
Inline references in model text are never shown as bare numbers. Every
`[n]` is rendered as a small chip: the cited talk's conference dot plus a
short label (company, or the title's lead words). Clicking, tapping or
pressing Enter on it opens a preview in place: title, speakers, conference,
the verified quote from that talk's abstract if the answer has one, and links
to the talk and to its entry under "Supporting talks & evidence". Hover may
preview too, but never as the only way in. Closing it returns focus to the
chip. Previews say "from the abstract"; abstracts are the only source.

### Dialog
The only shadowed surface (`0 20px 60px rgba(0,0,0,.35)`), radius `lg`,
720px max. Serif title, sans everything else, official link and theme link in
a hairline-topped footer.

### Segment and pill
Lens switcher and filters are pills (`full` radius) on a `surface-2` track;
the selected segment is `surface` with a 1px shadow. Chips that navigate
(theme chips) are outlined pills. Suggested and recent questions on the front
page are plain `accent` links, so they don't read as filters.

## The front page

One question box, then the themes. The box holds the question on its own line
and, under it, what shapes the answer: "Answer for" (the lens) and "Search"
(the conference). The header shows neither; it gets the lens switch back on
theme and answer pages, where the lens changes the text. Below the box: two
suggestions (unasked ones first) and up to two recent questions, never the same
question twice. Then the conference buttons, "All" first, which filter the
themes; one selected conference also sets "Search". Typed text survives
changing any of these. Mode and palette live in one place, the drawer behind
the header's appearance button.

## The answer page

The answer is the product, and its job is to be scanned first and read
second (targets: the conclusion in 5 seconds, the approaches in 30). Order,
top to bottom:

1. **Question** (serif) with a crumb line above it giving scope, and a meta
   line with the real count of talks the answer cites: "Based on 8 talks from
   4 conferences". A talk given at two conferences counts once and carries both
   badges. The crumb line has "Copy link"; the link includes the lens, so the
   person who opens it sees the same view.
2. **Takeaway**: in the tinted lens panel, an `accent` eyebrow with the lens
   ("Takeaway for architects"), then the takeaway in serif, citations resolved.
3. **Not covered** notice, if any, in `warn-soft`, before everything else.
4. **What the talks describe**: the approaches, as rows. (Was "How teams approach it", renamed 2026-12-09: the source is abstracts, not what teams in general do.) At rest each row shows the approach
   name, its one-sentence summary in full (never clipped), and
   "5 talks · NYC, BOS · Anthropic, Google Cloud +2". A visible chevron and
   the whole row toggle it; several rows can be open. Open, it shows the
   detail with citations and the verified quotes, each labelled with its
   talk. Counts are unique talks.
   "Was this answer useful?" comes right after them, while the answer is fresh.
5. **Ask a follow-up**: the other two lenses' next questions as clickable
   suggestions (each labelled with its lens; clicking switches lens), then an
   ask box that keeps the lens and scope. It comes before the sources so a
   reader finds it without scrolling past them.
6. **Supporting talks & evidence**: only talks the answer cites; the others the
   search found sit folded under "Also related". Talk rows with stable anchors that
   citations link to, most-cited first. Four are shown, then "Show all 8
   talks"; following a citation to a hidden row expands the list.
7. **Explore further** in the rail, two sections only: "Blind spot worth
   exploring" (the question as a working link, one short line of why) and
   "Explore related themes" (theme chips: "3 of 15 talks"; at most four with
   2+ of the answer's talks, the rest under "+n more"; "new to you" only
   after the reader has opened a theme). The map chips are counted at
   retrieval, so the rail fills as soon as the talks are found; the blind
   spot shimmers until the answer lands. On mobile this is one collapsed
   section after the talks. (Revised 2026-12-09: "Related patterns" was
   dropped as the weakest section, and "A different perspective" moved next
   to the follow-up box, where a reader looks for a next question.)
8. **Meta line**: latency, and the reminder that summaries come from
   abstracts, which describe what a talk promises.

Evidence kinds are shown, not hidden: a claim citing one talk is a speaker's
claim; an approach citing several is a pattern across talks; the follow-up
suggestions and blind spot are the Atlas's own synthesis and say so.
(A "How they fit together" note was removed 2026-12-09: it nearly always said
"teams combine them". Dependencies between approaches go in the takeaway.)

### Asking from the header
On answer and theme pages the header has a small ask box. It starts empty
("Ask another question…"): the current question is already the page heading,
and a squeezed copy of it was mostly cut off. It is a textarea: on focus it
takes the whole header row on wide screens (the lens and buttons return
on blur) and grows to four lines as the question does; Enter asks, Shift+Enter
adds a line. At rest the lens label is hidden beside it so the header stays
one row; at 1200px and below the box has its own full-width row.

### While it thinks
Retrieval returns in under half a second and synthesis takes 6–7. The page
must never sit on a spinner alone: show the evidence talks as soon as they
are known, labelled "Reading these 12 talks", with placeholder rows where the
approaches will land. The placeholders are card-shaped like the approach
cards, with a faint accent shimmer staggered top to bottom and a pulsing
left edge; with reduced motion they stay still. Stage text stays one line
and quiet.

The synthesis streams (`llm.stream`, `ask._Partial`), so the page fills top
to bottom in reading order: the takeaway replaces the progress list about
1.5–2.5s after asking, then each approach card arrives about a second apart
(fading in, one shimmer kept at the end, "N so far, more arriving…"); the
blind spot and follow-ups come with the finished answer. Streamed cards use
the same `approachRow()` as the final render, and quotes are already
verbatim-checked. The finished answer then re-renders the page once, keeping
the scroll position and any card the reader opened.

## The theme page

Order: crumb (area), theme name and tagline, size and conference mix, the
lens panel ("Architect lens"), the overview,
"What the talks describe" (approach cards), "Talks in this theme" (most
representative first). Rail: "Related themes" (the three nearest, as cards
with taglines), "Also in <area>" (the rest of the area as compact name chips,
since they are less related), "Who's presenting" (speakers' companies).

Citations in theme text are chips, like the answer page. Their numbers follow
the order the talks were shown to the model when the theme was labelled, which
is not the "most representative first" order; the server sends it as
`cite_order`. "New to you" appears only after the reader has opened some other
theme.

## Do

- Use the serif for the question, the takeaway and titles; the sans for
  everything scanned or operated, including the rail.
- Use cards for approaches and rail items and keep one level of container;
  long uniform lists (talks) stay as hairline rows.
- Show *who* (company) next to every approach; leaders scan by company.
- Resolve every citation to a talk the reader can see and open.
- Keep conference colors to provenance: badges, dots, mix bars, chip tints.
- Put the shortest useful version first and let the reader expand.
- Show a list of talks or speakers as rows (badge, name, company, day and time),
  grouped by conference, never as a paragraph of links. Rows are drawn from the
  program data; the model only decides what is listed.
- When the question is which talks mention a word, each row says why it is there: the
  word marked in the title, a short quote from the abstract, or the topic tag.
  Strongest mentions first.
- Make every talk title in an answer open its abstract, including in the plain
  text of count and schedule answers.
- Keep counts honest and visible ("3 talks", "12 abstracts").
- Test every change in both themes and at 375px.

## Don't

- Don't nest cards: no bordered card inside a bordered section or tile.
- Don't tint more than the key moments: the takeaway panel and the blind
  spot, plus the header band of each front page area. Other section
  backgrounds stay plain.
- Don't use a conference color for anything but conference identity.
- Don't show bare `[3]` references, model ids or internal scores to readers.
- Don't clip a summary with an ellipsis; shorten it at the source instead.
- Don't show a control that doesn't work yet.
- Don't add shadows except to the dialog and the selected segment.
- Don't bold body text for emphasis inside model output; the model's prose is
  shown as written, with citations resolved.
- Don't add a second filled button style; secondary actions are outlined or
  text links.
- Don't hide the fact that summaries come from abstracts, not recordings.
