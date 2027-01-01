# The floor: what is measured before a page or screen is called done

From impeccable 4.13.22 (github.com/pbakaus/impeccable, 9675a0585, Apache 2.0, `../LICENSE-IMPECCABLE.txt`), rewritten
shorter. Its program stayed outside: it downloads a compiled engine and runs it around every edit. The check of `ar-IQ`
(Node 22, 2027-01-01) and the line on Arabic letter-spacing are ours.
The three lines on changing numbers, nested corners and `transition` are from `make-interfaces-feel-better` of
[affaan-m/ECC](https://github.com/affaan-m/ECC) (229a81a, MIT, `../LICENSE-ECC.txt`), as is the one on dialogs, dragging
and asking twice (`accessibility`).

## How bold, by the kind of surface

| The visitor | Surfaces | So |
|---|---|---|
| decides | landing page, pricing, portfolio | commit fully; the first screen says the offer and holds the working action |
| does a task | app, dashboard, settings, table | familiar controls, one family is often right, fixed rem sizes 1.125–1.2 apart, motion 150–250 ms; the look gives type, colour, density and one signature move, never the layout or controls |
| reads | docs, article, guide | a calm column; the frame carries the look |

Refining keeps the existing identity and everything outside the request; a redesign replaces it. Factual text is changed
and claims are added only after asking.

## Numbers

- **Contrast:** body and placeholder text 4.5:1 or more; large text, icons, control edges and the focus ring 3:1 or more.
  Compute it. Secondary text on a coloured ground is a shade of that ground or of the text, not grey.
- **Text:** body 16px or more (an input under 16px makes iPhone Safari zoom on focus); lines of 65–75 characters; the
  largest heading 6rem or less; letter-spacing not under -0.04em; light text on dark gets a little more line height, and a
  heavier weight when thin. `text-wrap: balance` on headings, `pretty` on body.
- **Touch:** targets 44×44px; under 24×24 fails WCAG unless an exception applies (enough spacing, a link
  inside a sentence).
- **Motion:** 100–150 ms for an answer to a tap, 150–300 a change of state, 300–500 a panel or view, 500–800 the one
  entrance; leaving is faster than arriving; `cubic-bezier(0.16, 1, 0.3, 1)`; no bounce by habit. Content is visible
  before any script runs. `prefers-reduced-motion` drops the travel and keeps fades and colour. On hover move a child:
  an element that moves itself slides from under the pointer and flickers.
- **Choice:** four options or fewer at one decision; one main action, one or two beside it.
- **Numbers that change** (score, timer, price): `font-variant-numeric: tabular-nums`, or they jump as digits change.
- **A rounded box in a rounded box,** close together: outer radius = inner radius + the padding between them.
- **Transitions** name their properties; `transition: all` also moves what nobody meant to.

## More signs of a page nobody designed

Rewrite these unless the brief asks for them: the page built of equal icon–heading–text cards, cards inside cards,
gradient text, blur or glass as decoration, a coloured stripe down one side of a rounded box, emoji or Unicode signs as
icons, a modal for what could stand in the page.

## States and hard data

- Each control: default, hover, visible focus, active, disabled, loading, error. Each list: first use, nothing found,
  failed, not allowed — each says what to do next. A skeleton, not a spinner in the middle of content.
- Try: a name of 100 letters, emoji, no data, 1,000 items, offline, the send button pressed ten times, zoom 200%,
  320px wide, a drag cut off by a scroll (`pointercancel`).
- A flex or grid child that overflows needs `min-width: 0`. A menu cut off by `overflow: hidden` goes in `<dialog>`, a
  popover or `position: fixed`.
- A dialog takes the focus, keeps Tab inside, closes on Esc and gives the focus back to what opened it (`showModal()`
  does most of it). What is done by dragging can also be done by taps. Nothing typed once in a task is asked again.

## Arabic, right to left

- `dir="rtl"` on `<html>`: `lang` alone does not turn the page.
- Logical properties: `margin-inline-start`, `inset-inline-end`, `text-align: start`. Centring by `left: 50%` with
  `translateX(-50%)` stays as it is; changing `left` there breaks it.
- Arrows and chevrons point with the reading: look at the render.
- Iraqi formats: `Intl` with `ar-IQ` gives ١٬٢٣٤ and «كانون الثاني»; plain `ar` gave 1,234 and «يناير».
- No letter-spacing on Arabic: it is joined writing.
- Persian and Kurdish: keep U+200C. Their ی and ک differ from Arabic ي and ك: store as typed, treat as equal in search.

## Checking a finished page

1. Look at it at phone and desktop width, and use it: screenshots and the real path.
2. Blur your eyes at the picture: the main thing, the second and the groups are still in that order.
3. Fix in this order: a blocked task or lost data, missing states, order and phone layout, then looks and motion.
4. Asked for a report: accessibility, speed, theme, phone sizes, consistency; each finding with its place, its harm, its
   fix and whether it blocks (P0), is serious (P1), minor (P2) or polish (P3).
