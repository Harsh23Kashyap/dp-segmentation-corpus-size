# Unslop review

Method: the signs list and direction from Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e). Screens checked as images after the first passing QA run: desktop home at 1440 px, tablet at 200% text, phone at 250% text (3 screenshots opened).

## Direction

- Product: one study page for a reimplementation of the unigram word segmenter and a sealed training-size comparison.
- Character: exact, unhurried, a little bookish.
- World: phonemic transcripts marked up with a pencil and ruler.
- Moment: the gap ruler, the only colored element.
- Signature: the tick mark (ruler ends, section rules, chosen seed button).

## Audit, sign by sign

- Surfaces and color: no gradients, glows, glass or blobs. One slate accent on a neutral ramp tinted toward it; the accent appears on the large-corpus ticks, the primary buttons and the chosen seed. None found.
- Type: headings at weight 500 in sentence case, no tracked uppercase labels, no italic emphasis, figures in one monospace format with tabular numerals. None found.
- Icons: no emoji, no icons. None found.
- Spacing: 4px steps throughout. Found one: on stacked layouts the chart sat 48 px below the action button, wider than any other gap in the first screen. Fixed by removing the top margin under 52rem.
- Copy: no greetings, exclamation marks or hype; every change carries its reference (control gap beside large-corpus gap). Button labels have no trailing periods. None found.
- Components: one chart with two series and a dashed reference, muted grid, mono labels; no badges or pills. None found.
- Landing and hero: asymmetric split, headline is the study question, one primary action. None found.
- Visuals: the only visual is the measured chart. None found.
- Motion: only user-started seed playback, finite, hidden under reduced motion; press uses a small scale-down, no transition-all. None found.
- Template look: the page uses Optima and Palatino on a slate-tinted paper, not grey and Inter. None found.

## Enlarged text

Tablet at 200% and phone at 250% both read in one column with no clipped or squeezed text; QA reports no overflow and no narrow columns. Hyphenation breaks some long words at 250% on the phone; left as is, since it keeps lines from overflowing.

## Result

1 sign fixed (stacked chart spacing), QA rerun after the fix.
