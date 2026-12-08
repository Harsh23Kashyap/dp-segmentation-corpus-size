# UI spec

## Audience and job

A reader who knows computational linguistics, possibly the paper's first author, opens the page once. In under a minute they should see the question, the paper's undersegmentation gap, our measured gap at two training sizes on the same scored utterances, and how far to trust it. The second job: pick one seed, look at both of its runs side by side and take away a checked record of what they saw.

## Direction

- Product: a one-off study page for a reimplementation of the unigram Dirichlet process word segmenter and one sealed training-size comparison.
- Character: exact, unhurried, a little bookish.
- World: phonemic transcripts of speech to infants, read with a ruler and a pencil in the margin. Boundaries are tick marks on a line of sound.
- Moment: the gap ruler, the one measured chart. Everything else stays quiet.
- Signature: the tick. A boundary is a short vertical tick; the gap ruler ends in ticks, the section rules carry one small tick at the left, and the seed buttons show a tick when chosen.

## Type pairing

Optima for headings (humanist sans, weight 500, sentence case), Palatino for running text (line height 1.6, measure capped at 68ch), Menlo for figures in the inspector and chart labels, with tabular numerals. All three ship with macOS; fallbacks are Candara or Segoe UI, Book Antiqua or Georgia, and ui-monospace.

## Palette and contrast

One neutral ramp tinted toward the slate accent (#233e42, claimed in the design registry at CIEDE2000 15 or more from its window). Light: paper #f3f5f4, raised #e6ebea, ink #1d2627, muted #475457, rule #7d898b. Dark: #141b1c, raised #1f2a2b, ink #e3eae9, muted #a9b6b5, accent #9cc6ca. Two data series only: the large-corpus run in the accent (filled tick), the small-corpus control in grey #6f7c7e (open tick), so they differ in lightness and shape, not only hue. Every pair is in palette.json and passes `prt contrast` (text 4.5:1, marks 3:1).

## Spacing

4px grid: 8, 12, 16, 24, 32, 48, 64. Section gap 48, heading margin 48 above and 8 below, card padding 24, inspector rows 8 apart.

## Layout archetype

Transcript-margin split. First screen: left column (wide) carries the question, the paper's gap, our two gaps with denominators and the action; the right margin column holds the gap ruler for the five seeds. Below: the paper and our reproduction, our study, the seed inspector (one application view), then disclosures for checks, methods and limits, unrun work, and sources and licenses. Under 52rem everything stacks in one column.

## Signature visualisation

Gap ruler, an inline SVG drawn from data.json: one row per seed, x axis BP minus BR in points from 0 to 40, an open grey tick at the control's gap and a filled slate tick at the large-corpus gap, joined by a thin span; a dashed vertical tick at the paper's 30.2. The row of the chosen seed is outlined. A text table with the same numbers sits under it for screen readers and enlarged text.

## Control states

Seed buttons are a radio group (aria-pressed buttons, 44px minimum): idle (hairline), hover (raised surface, pointer devices only), focus (3px accent outline), chosen (accent fill with a tick). Export button: idle, focus, and a status line after download. Play: idle, playing (label becomes Pause), paused, done. Loading shows aria-busy text; failure shows an explanation and Retry.

## Motion

Only the user-started seed playback: five steps 900 ms apart, then it stops. It pauses when the tab is hidden. Under reduced motion the Play button is hidden and nothing moves.

## Copy tone

Plain declarative sentences, numbers with denominators, sentence-case headings that name their own setting (which training size, which slice). No exclamation marks, no hype, no em or en dashes.

## References used

1. Goldwater, Griffiths and Johnson (2009), Table 1 and the boundary precision and recall definitions: decided that the page leads with BP minus BR rather than token F.
2. Unslop by Damir Sokolovsky (CC BY 4.0), signs list and direction method: one bright element, quiet chrome, sentence-case labels, no glow.
3. Edward Tufte's range-frame and dot-dash plots: decided the ruler draws only the span between the two ticks, no filled bars.
4. Interlinear glossing in linguistics field notebooks: decided on tick marks as the recurring mark and the margin column for the chart.
