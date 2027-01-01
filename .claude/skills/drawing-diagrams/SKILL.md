---
name: drawing-diagrams
description: Use when steps, who does what, a decision or the parts of a system should be seen instead of read - flowchart, lanes, tree, how a shop or site works, as a page or a picture. Not for charts of numbers, moving graphics (`making-motion-graphics`) or the look of a page (`frontend-design`). Arabic - مخطط، خريطة خطوات.
---

# Drawing diagrams · مخططات مرتبة

Own program, own words. What makes a drawing readable comes from
[diagram-design](https://github.com/cathrynlavery/diagram-design) (d11bed3, MIT) and
[Archify](https://github.com/tt-a1i/archify) (8eac8a2, MIT and Apache 2.0). Neither of them arranges a drawing from right
to left, so none of their code is here.

Boxes and lines are written as a list. The program finds the places, the size of each box and the way of each line, begins
at the right when the words are Arabic, and then measures the page in a real browser.

## The order of the work

1. **The question.** Which one does the drawing answer? It becomes the title. Would three lines of text answer it? Then
   write those.
2. **The facts first, in words,** from the code, the page or the person, with the names they use. A step nobody told you is
   asked for, or marked as open in the note. A drawing looks certain, so a guess in it is believed.
3. **The places.** `at` is `[row, column]`, counted from 0. The main way runs straight down; what goes wrong leaves it to
   the side. Who does what: one column for each, with `lanes`. Three columns are the most a phone can carry.
4. **Draw and measure:**
   `python3 .claude/skills/drawing-diagrams/scripts/draw.py SPEC.json OUT.html --png OUT.png`
   `fix` is wrong, `think` is probably too much. Lines that cross or bend often: change the places of two boxes.
   `--png-width 1100` gives the picture as a computer shows it.
5. **Look at the picture yourself.** The program sees what lies on what, not whether it is true or understood.
6. **Take away.** For each box and line: would the question still be answered without it? Then it goes.

Start from a copy of [assets/example.json](assets/example.json).

| In the list | What it does |
|---|---|
| `title`, `note` | the question above, one sentence below (what dashed means, what is open) |
| `boxes`: `say`, `more` | the name, 34 letters at most; a second, smaller line |
| `is` | `start`, `step` (if nothing is said), `ask` a question, `wait`, `store` where something is kept, `outside` somebody else's, `good` and `bad` ends |
| `key: true` | stands out. Two at most, or nothing does |
| `when` | a time or a number above the name |
| `lines`: `[from, to, words, kind]` | words up to 16 letters; kind `main`, `no`, `later` (dashed), or nothing |
| `phone` | other places for a narrow screen: `{"name": [row, column]}` |
| `dir`, `lang` | only when the words do not already say it |

## What holds

- Nine boxes, twelve lines. More is two drawings: the whole, and the part that matters.
- A question has at least two ways out, and each carries its answer. The «no» is often what the person needed to see: what
  happens when it is not in stock, when nobody answers the phone?
- Every way ends somewhere: a good end, a bad end, or a line back.
- A colour or a shape means one thing in the whole drawing.
- Two lines between the same two boxes: put the boxes below each other, there is more room for words.

Tried on 1,000 random drawings within these limits: 979 came out with nothing to fix, the others were named by the program
and need a box moved. Not in it: sequence, class and database diagrams.

**Handing over:** the picture into the chat, the page when it should be opened or shared. It needs nothing from the
internet, and follows light and dark. Tests: `cd scripts && python3 -m unittest test_draw`.
