# validate

- `validate_extension.py <run_dir> <receipt.json.gz> <out.json>`: recomputes every reported number from the raw run outputs without importing src/ or scripts/, checks the dataset and weight hashes against PROTOCOL.md, and runs 8 planted corruptions that must each be rejected. Needs the shared cache (`CACHE` constant).
- `compare_rerun.py <first_run> <rerun> <receipt> <out.json> <command>`: compares a rerun with the first run with the tolerances recorded in results/rerun.json (same branch, counts and seeds exact).
