# UI spec: Cori with a 10% reuse profile

Written before any page code. Every number on the page comes from `claims.json`; the page loads them from `public/data.json`, which `build/project_data.py` writes from validated results only.

## Audience and job

Readers: Ada Gavrilovska's group and other memory-systems researchers who know tiered memory and want to see in a minute what was measured. The page has one job: show whether Cori's period tuner still lands near the best period when its reuse histogram comes from only the first 10% of a trace, and let the reader check that case by case.

## Direction

- Product: a study page about choosing the data-migration period for a two-tier memory, for systems researchers.
- Character: exact, patient, mechanical.
- World: a memory controller's request counter. A period is a length measured in requests along the trace, so the page is drawn like a ruler laid along a request stream: graphite on cool grey paper, with the dulled gold of a memory module's edge contacts as the one colour.
- Moments: (1) the candidate combs of one case, (2) the paired-difference dot strip of the primary endpoint.
- Signature: the candidate comb. Each arm's candidate periods (DR, 2 DR, 3 DR and so on, one per distinct period count, as in the protocol) are drawn as ticks on a log request axis, the chosen period is a filled dot and the reference best is a notch through both combs. It appears in the first-screen case and in the case bench, nowhere else.

## Type pairing

- Seravek for headings and text (humanist sans that ships with macOS; fallbacks Gill Sans Nova, Ubuntu, Calibri, sans-serif). Weights 400 and 500 only.
- PT Mono for periods, request counts and figures, with tabular figures (fallbacks ui-monospace, Menlo, monospace).
- Sizes on a 1.25 scale: 14 meta, 16 body, 20 section labels, 25 section headings, 32 and 40 for the title (desktop), 32 on phones. Line height 1.55 for text, 1.15 for headings. Sentence case everywhere, no uppercase labels, no italic.

## Palette with contrast

Light: page #f4f5f3, raised #fbfbfa, ink #1d2024 (14.95:1 on page), secondary #454a51 (8.17:1), muted #5c6168 (5.71:1), accent #a98060 for marks and fills (3.23:1, marks only), accent ink #6f5032 for accent text and the key marks (6.69:1), axis lines #7b8086, tie band #ebede9.

Dark: page #16181b, raised #1d2024, ink #e7e8e6 (14.47:1), secondary #bcc0c4, muted #a2a7ad, accent #c2a07f (7.31:1), accent ink #d2b393, axis lines #777d84.

Every text and line pair is declared in `palette.json` and checked with `python3 -m prt contrast`. The full-trace arm is graphite, the prefix arm is the accent; scheduler is shown by shape (filled for predictive, ring for reactive), never by a second hue.

## Spacing

4px grid: 4, 8, 12, 16, 24, 32, 48, 64. Cards pad 24 (16 on phones), page edges 24 to 32, 48 between sections, 8 below a heading. Radius 8 on controls, 12 on cards, nested radius inner = outer minus padding.

## Layout archetype

Request-counter sheet. First screen: a split with the question, the finding with its denominator, the control result and one action on the left, and one saved case (cpd_10000 with the predictive scheduler, the unit that carries most of the mean) drawn as its two candidate combs on the right. Then the paper half beside our half, with the dot strip under our half. Then one full-width case bench: case list, evidence sheet with the combs and a value table, compare picker, step-through and export. Then closed disclosures for methods and limits, reproduction detail, evidence and validation, sources and licenses. Below 64rem everything stacks in reading order.

## Signature visualisation

The candidate comb, drawn in SVG from `data.json`: log axis from 1,000 requests to half the trace, structural tick labels at powers of ten, one row per arm, one tick per candidate, the chosen candidate filled, the dominant reuse labelled at the first tick and a dashed notch at the reference best. A text table beside it carries every value, so nothing is only in the picture.

## Control states

- Case list: buttons with `aria-pressed`. Rest: raised surface and hairline. Hover: surface step. Selected: accent ink bar 4px on the start edge and medium weight. Focus: 3px ink outline, offset 2px.
- Compare picker: a native select, 44px tall.
- Buttons: primary (Export) filled with accent ink and light text; secondary (Step through, Pause, Reset) outlined. Disabled Pause while nothing plays.
- Arrow keys move the case selection inside the list.

## Motion

No entrance animation and no looping motion. Colour and border changes take 120ms with one ease-out curve. The step-through is user-started, 12 steps, 1.2 s each, pausable, and pauses when the tab is hidden. With reduced motion the step-through control is hidden and the full table is the static path.

## Copy tone

Plain and specific. Each number carries its denominator (units, traces). Headings name the setting their claims belong to. Labels and buttons have no trailing period. Signed values in figures carry a plus or a hyphen-minus sign; sentences say "minus".

## References used and the decision each informed

1. The Cori paper's Equation 2 and Fig. 5a, through the reading notes: candidates are multiples of the dominant reuse, so the signature is a comb on a request axis rather than a bar of trial counts.
2. Unslop by Damir Sokolovsky (signs.md and the nine passes): one accent used rarely, scheduler by shape not hue, no uppercase tracked labels, weights 400 and 500.
3. Cleveland and McGill's dot plot: the primary endpoint is 12 dots on one common scale with the tie margin as a band, not 12 bars.
4. The /ui skill's spacing and type scale: the 4px steps and the 1.25 size ratio.
