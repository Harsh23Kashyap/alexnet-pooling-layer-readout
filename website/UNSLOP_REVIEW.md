# Unslop review

Reviewed against the unslop signs list (Damir Sokolovsky, CC BY 4.0, commit 620163e) using qa/screenshots/desktop-home.png and qa/screenshots/phone-text-250.png, after the first full QA run. 2 of 3 allowed screenshots opened.

## Signs checked and what was found

- Surfaces and color: one warm paper surface, one card step, hairlines at about 10% opacity. No gradients, glows, blobs or glass. The accent (#6d4c9f) appears on the 6x6 series, the lead number, the export button and focus rings only. Nothing found to fix.
- Type: headings at weight 500, sentence case labels, no wide tracking, figures in Menlo with tabular numerals, no italic emphasis. Nothing found to fix.
- Icons: none used. Legend keys are plain shapes that match the chart marks.
- Spacing: steps of 4px; the first QA run showed the 6x6 tile sized in rem overflowing the phone at 250% text and the rem page padding squeezing the heading. Fixed: tiles now size to their column with aspect-ratio, page padding is 16px.
- Copy: no greeting, no exclamation marks, no hype words; headings name their setting (paper Table 7, our 6x6 against 1x1 extension, the inspector). Every figure is looked up in claims.json display values at render time, and the render fails rather than show a number that is not there. Axis ticks (0 to 100 percent) are structural.
- Components: one chart, two series plus the paper rings, muted grid lines, mono labels, one highlight colour. No pills, badges or sparklines.
- Landing page: asymmetric split, one primary action (open the layer inspector), no social proof.
- Motion: one user-started, finite walk down the ladder (7 rows), pausable, stopped on a hidden tab, hidden under reduced motion. No hover scale, no load animations.

## Open items

- The phone 250% screenshot is about 21,000 px tall at that text size, so it was checked through the QA overflow and narrow-column checks plus a downscaled view, not read line by line.
- The right column of the desktop first screen has empty space below the tiles; left as is.
