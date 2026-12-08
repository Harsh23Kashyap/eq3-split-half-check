# UI spec: marked scorecard for split-half agreement

## Audience and job

Readers who know evaluation or measurement and want to know, in under a minute, whether the paper's reliability coefficient (Eq. 3) predicts the ranking agreement one actually sees. Their job on the page: read the question and the result, see the 4 held-out benchmarks on one chart, then pick a benchmark, inspect its numbers, compare it with another and download a check record.

## Direction

- Product: an independent check of one reliability formula from an agent-leaderboard paper, with the numbers to inspect.
- Character: exact, sober, a little dry.
- World: a graded score sheet. Printed rows, a reference column, and a grader's pencil marking where the prediction and the observation part.
- Moments: the split-half dumbbell chart, one row per benchmark.
- Signature: the grader's mark, a terracotta tick joining each predicted dot to its observed square. It appears only in the chart and on the selected row of the application.

## Type pairing

Superclarendon (system on macOS; fallback Rockwell, Georgia, serif) for the page title and section headings at weight 400 to 500. Charter (fallback Iowan Old Style, Georgia, serif) for body text. Menlo (fallback ui-monospace) for every figure, with tabular numerals. Body 1.0625rem, line height 1.55; scale 0.875, 1, 1.25, 1.6, 2.2 rem.

## Palette and contrast

Light: page #f8f6f1, raised #ffffff, ink #1f1d1a (15.57 on page), secondary #4f4a43 (8.13), muted #625c54 (6.12), accent ink for text #8f4c3c (5.95), accent marks #a5604f (4.43, used as a ui mark and never for body text), prediction marks #3d4a5c (8.34), axis lines #8a8378 (3.47, ui). Dark: page #1a1917, raised #24221f, ink #ede9e2 (14.52), secondary #c4bdb1 (9.42), muted #a9a195 (6.88), accent #e09a86 (7.64), prediction #a9b8cc (8.71), axis #8c857a (4.81). Every declared pair is in palette.json. Hairlines are the ink at 10% opacity.

## Spacing

4px grid. Page edge 24 on phone, 32 on desktop; sections 48 apart; inside a section 12 to 16. Cards 20 padding. Max text measure 68ch.

## Layout archetype

Marked-scorecard split. First screen: left column holds the question, the result with its denominator, the control and one action; right column holds the dumbbell chart. Below: the paper half, then our half (reproduction, extension, application), then disclosures for methods and limits, evidence, sources and licenses. Columns stack under 60rem and at enlarged text.

## Signature visualisation

Split-half dumbbell, drawn in SVG from data.json. One row per held-out benchmark on a shared x axis of agreement from -0.6 to 1.0. Hollow slate circle: the Eq. 3 prediction P. Filled terracotta square with a thin whisker: observed agreement R and its 95% interval. The terracotta tick joins P to R, so its length is d. A dashed line marks 0. Labels in Menlo. The chart has a text table equivalent in the disclosure below it.

## Control states

Benchmark chooser: radio buttons styled as rows; default, hover (surface step), focus (3px outline in ink), checked (accent tick on the left and accent ink label). Compare chooser: a select. Buttons: ink outline, 44px tall; pressed scale 0.98; disabled not used. Play button: label switches Play, Pause, Replay; state text in #playstate.

## Motion

One user-started walk through the 4 chart rows (900 ms a step, 4 steps, then stops). Pauses on a hidden tab. Under reduced motion the Play button is hidden and the chart is static. No load animation.

## Copy tone

Plain statements with denominators. Headings name their setting (paper, development slice, held-out benchmarks, application). No exclamation marks, no hype, sentence case, labels without trailing periods.

## References and the decision each informed

1. The paper's Table 16, one row per benchmark: the chart and the application use benchmark rows in the same order the results file uses.
2. W. S. Cleveland, The Elements of Graphing Data, dot plots: dots on a shared axis instead of bars, because P and R are on the same scale and the gap is the message.
3. Unslop signs by Damir Sokolovsky (CC BY 4.0): quiet neutral chrome, one accent, no gradients or glows, sentence-case labels.
4. Printed exam score sheets: the grader's pencil mark as the single accent, which gave the terracotta and the tick signature.
