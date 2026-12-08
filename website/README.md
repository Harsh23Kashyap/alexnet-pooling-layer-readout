# Layer readout site

Static site for the layer-wise Caltech-101 readout study of Zeiler and Fergus, Table 7, with the 6x6 grid against 1x1 pool extension.

- `npm ci && npm run build` writes `dist/` (index.html, 404.html, data.json). `build/project_data.py` projects `public/data.json` from claims.json and the validated results, and stops if a validation did not pass or an input hash changed.
- `npm run check` compares `dist/data.json` field by field with a fresh projection.
- `python3 website/tools/check_export.py <file>` (from the package folder) accepts an exported layer comparison only if it matches that projection.
- Design notes: UI-SPEC.md; design review: UNSLOP_REVIEW.md.
