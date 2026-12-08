# UI spec: layer ladder under two pooling grids

## Audience and job

A reader who knows convnets (a vision researcher, a lab member) and wants, in one screen, the question, what Zeiler and Fergus reported in Table 7, what we measured when the spatial grid shrank from 6x6 to 1x1, and a way to inspect one layer's numbers and export them. Job: check the claim layer by layer without opening a results file.

## Visual direction from the research object

The object is a stack of layers, each read out by a linear SVM after pooling its feature map onto a grid. Two things carry the page: the pooling grid itself (36 cells versus 1 cell, drawn as plain CSS squares) and the layer ladder (one rung per layer, accuracy on a shared horizontal axis). No network diagram, no glowing neurons, no imagery of filters we did not render.

## Type pairing

- Headings: Optima (macOS system), fallback Candara, then sans-serif; weight 500.
- Text: Iowan Old Style, fallback Palatino, Georgia, serif; 1.0625rem, line height 1.55.
- Figures and labels: Menlo, fallback ui-monospace; tabular figures.

## Palette with contrast

Warm grey paper ramp with one muted violet ink accent (#6d4c9f), used for the 6x6 series and focus rings only. The 1x1 series is a dark neutral; the paper's values are hollow rings in the muted text colour. Dark scheme flips the ramp and lightens the accent to #b8a2e0. Every pair is listed in palette.json and checked by `prt contrast` (text 4.5, ui 3.0).

## Spacing

4px base; steps 4, 8, 12, 16, 24, 32, 48. Section gap 48, inside-group gap 12. Content column max 72rem; reading measure 38rem.

## Layout archetype

Pooling-grid split. First screen: left column holds the question, the paper's Table 7 finding, our primary result with its denominator, the control, one saved example layer and one action (open the layer inspector). Right column holds the two grid tiles (6x6 and 1x1) with their conv5 accuracies. Below: the ladder chart, the inspector, then disclosures.

## Signature visualisation

Paired layer ladder: rows conv1 to conv5 plus fc6 and fc7, axis 0 to 100 percent, three marks per row (paper ring, 6x6 filled accent dot, 1x1 filled neutral square), a hairline joining 6x6 and 1x1 to show the pooling drop. One chart only; values come from data.json.

## Control states

Buttons and selects at 44px minimum height, 2px accent outline on focus with 2px offset, hover is a surface step, pressed is aria-pressed with a filled background. Disabled is not used. Loading uses aria-busy on the status line; an error shows a sentence and a Retry button.

## Motion

One finite, user-started walk down the ladder (7 steps, 700 ms each) that highlights a row and fills the inspector; pause button, stops on hidden tab, ends on fc7. Under reduced motion the play button is hidden and the full ladder shows at once.

## Copy tone

Plain, specific, numbers with denominators, no hype. Headings name the setting they cover ("Paper, Table 7", "Our extension: 6x6 grid against 1x1 pool").

## References and the decision each informed

1. Zeiler and Fergus 2014, Table 7: the layer list and the paper column of the ladder.
2. Unslop signs list (Damir Sokolovsky, CC BY 4.0): no gradient, one accent, sentence-case labels, weights 400 and 500.
3. Cleveland dot plots: dots on a shared axis instead of bars, so the gap between grids reads as a length.
4. Printed lab contact sheets: the grid tiles as plain squares with hairlines, the page as paper rather than a dark dashboard.
