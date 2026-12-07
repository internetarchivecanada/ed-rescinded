#!/usr/bin/env python3
"""Download each rescinded document as saved in the Wayback Machine (raw replay, id_) into data/files/."""
import csv, os, sys, urllib.request, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
rows = list(csv.DictReader(open(ROOT / "data/ed-118-rescinded-guidance-wayback.csv")))
(ROOT / "data/files").mkdir(exist_ok=True)
def ext(ct): return {"application/pdf": "pdf", "text/html": "html"}.get(ct, "docx")
def get(r):
    out = ROOT / "data/files" / f"{int(r['doc']):03d}-{r['capture_timestamp']}.{ext(r['content_type'])}"
    if out.exists() and out.stat().st_size: return
    u = f"https://web.archive.org/web/{r['capture_timestamp']}id_/{r['url']}"
    for k in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "wayback-labs-ed-rescinded"}), timeout=120) as f:
                out.write_bytes(f.read()); return
        except Exception as e:
            time.sleep(5 * (k + 1))
    print("FAILED", r["doc"], u, file=sys.stderr)
with ThreadPoolExecutor(4) as ex: list(ex.map(get, rows))
