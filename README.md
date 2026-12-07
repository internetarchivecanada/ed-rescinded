# Rescinded Education Guidance

A static explorer for the 118 guidance documents the U.S. Department of Education rescinded
(Federal Register notice 2026-24677, announced December 3, 2026). Each document is kept as the
Wayback Machine saved it, with full-text search.

Live: https://wayback-labs.sf.archive.org/ed-rescinded/

- `data/ed-118-rescinded-guidance-wayback.csv`, `data/docs.json`: the notice's 118 entries and their Wayback captures.
- `tools/fetch.py`: downloads each saved copy into `data/files/` (not committed).
- `tools/build.py`: writes `public/` (not committed). Needs PyMuPDF.
- `tools/make_cover.py`: the tile cover.
