#!/usr/bin/env python3
"""fetch_lipi_corpus.py -- download the yajnadevam/lipi expansion corpus
   (ICIT-numbered, CISI-keyed, 5,680 inscriptions + findspot columns)
   Source: https://github.com/yajnadevam/lipi (no LICENSE file at root --
   verify attribution/permission with the author before publication use;
   underlying data derives from ICIT / Wells & Fuls, same provenance as
   indus.db). Files verified 2026-07-04:
     inscriptions.csv  1,204,354 bytes  sha256[:16]=8e0f21926143831b
     xlits.csv             9,619 bytes  sha256[:16]=b98a699a305c35b5
"""
import urllib.request, hashlib, os
BASE = "https://raw.githubusercontent.com/yajnadevam/lipi/main/src/assets/data/"
FILES = {"inscriptions.csv": "8e0f21926143831b", "xlits.csv": "b98a699a305c35b5"}
for name, want in FILES.items():
    out = "lipi_" + name
    urllib.request.urlretrieve(BASE + name, out)
    got = hashlib.sha256(open(out, "rb").read()).hexdigest()[:16]
    status = "OK" if got == want else f"HASH CHANGED (got {got}) -- upstream updated, review before use"
    print(f"{out}: {os.path.getsize(out):,} bytes -- {status}")
print("Done. Files land in the current directory.")
