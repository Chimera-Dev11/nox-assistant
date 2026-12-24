# Working on Nox

- Write the smallest change that fully works. Reuse what's here before adding anything (the "ponytail" rules).
- `nox.py` is huge, so don't read it whole. Use the file map first: `pip install graphifyy`, `graphify update . --no-cluster` (4 seconds, no AI), then `graphify query "what calls Guard.judge" --budget 600` or `graphify explain "Reader"`. It gives the line numbers to read.
- Update the map after changing code. `graphify-out/` stays out of git.
- Before pushing, `python3 -m pytest -q` has to pass. A new version needs a `## x.y.z` part in CHANGELOG.md.
