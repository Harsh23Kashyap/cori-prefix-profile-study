# Unslop review: study-021 site

Review method: unslop by Damir Sokolovsky (CC BY 4.0), the nine passes and `references/signs.md`, applied to the built site. Screens read as images: `qa/screenshots/desktop-home.png` from QA run 1, and `qa/screenshots/phone-text-250.png` with `qa/screenshots/tablet-text-200.png` from QA run 2, tiled into one sheet (`qa/review/enlarged-text-review.png`). That is 3 image opens. The fixes below were checked by QA runs 3 to 6, not by a fourth look at a screenshot.

## Direction

- Product: a study page about choosing the data-migration period for a two-tier memory, for systems researchers.
- Character: exact, patient, mechanical.
- World: a memory controller's request counter, graphite on cool grey paper, with the dulled gold of a module's edge contacts.
- Moments: the candidate combs of one case, and the paired-difference dot strip.
- Signature: the candidate comb (each arm's candidate periods as ticks on a log request axis, the chosen one filled, the reference best as a dashed notch).

## Signs found and fixed

1. Label collisions in the comb. On the desktop screenshot the prefix row's "DR 2,043" label ran across the dashed reference-best notch. Fix: every SVG label now carries a 4px halo in the surface colour (`paint-order: stroke`), so a label stays legible where it crosses a line.
2. Identifiers broken by hyphenation. At 200% text a paragraph broke "pennant_leblanc" as "pennan-t_leblanc", and at 250% a case button split it mid-word. Fix: trace names render as mono identifiers with `hyphens: manual` and a break opportunity after the underscore only.
3. A squeezed value column. At 200% text the facts list under the evidence table gave the label column its full width, so "requests" and "separately implemented local validation" wrapped one word per line. Fix: two equal columns, one column on phones, and a shorter label ("Prefix minus full trace").
4. Mixed number formats in the case list. Negative differences carried a minus sign and positive ones none. Fix: every signed difference now shows a plus or a minus sign.
5. A heading split at a hyphen. The title broke as "page-" / "migration". Fix: reworded to "Can Cori pick its migration period from the first 10% of a trace?".
6. Too much copy for one screen at 250% text. Fix: the visible halves were cut to their claims; mechanism, cost and step-baseline detail moved into the "Extension design and checks" and "Methods and limits" disclosures. The phone page at 250% text went from 30,170 to 24,820 pixels tall, and the tablet page at 200% from 12,882 to 10,560.

## Signs checked and not present

No hue gradients, gradient text, glows, coloured shadows or blobs. No emoji or icon set, so no icon drift. No uppercase tracked labels, no italic emphasis, weights 400 and 500 only. No pills, badges or stat cards with decoration. No exclamation marks, hype words or greeting headline. No looping, bouncy or entrance motion; transitions are colour and border only, 120ms, one curve. One accent: the prefix arm's marks, the selected case bar and the two primary actions. Scheduler is shown by shape, not by a second hue.

## Template check

Swapping the product name would not make this page fit another study: the first screen is a comb of candidate migration periods on a request axis, and the copy is in requests, periods and dominant reuse.

## QA findings fixed along the way

- Run 1 (35 of 40): visually hidden status, heading and table captions were flagged as text squeezed into a 1px column; the step-through panel ignored `hidden` because `display: flex` won; layout shift of 0.19 (mobile) and 0.14 (desktop) from revealing the page only after data loaded. Fixes: no visually hidden text elements, `[hidden] { display: none !important }`, a static first screen with reserved chart heights.
- Run 2 (39 of 40): mobile Lighthouse performance 82, with 740ms of total blocking time from repeated forced layouts. Fix: one batched width read, and a chart is redrawn only when its own width changes. Run 3 scored 100 on both presets.
- Run 3 (39 of 40): a trace name inside the phone table header, hidden at 1px width, was flagged as squeezed. Fix: the phone layout drops that header; every cell carries its own label.
- Run 4: 40 of 40. Run 5, after the copy edits above: 40 of 40. Run 6, after signed values switched to an ASCII minus because the clean-slop scanner gates on U+2212: 40 of 40 (`qa/qa-report.json`).

## Not verified

- The phone 250% full-page screenshot is taller than Chrome's 16,384-pixel capture limit, so past that height the image repeats the top of the page. The lower part of the phone page was checked by the QA overflow and squeeze checks, not by eye.
- SVG labels keep their pixel size when text is enlarged. Every value they show is also in the HTML tables beside them.
- No screen-reader session and no usability test with people.
