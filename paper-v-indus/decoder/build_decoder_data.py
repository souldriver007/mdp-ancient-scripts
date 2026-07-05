#!/usr/bin/env python3
"""
build_decoder_data.py -- generates decoder_data.js for the Indus Decoder web app
=================================================================================
Author: Adrian Sharman / SoulDriver Research
Glass Box: stdlib only, deterministic, read-only on indus.db.

Derives the exact MDP Paper V v3 grammar (per-sign H/T/M classes + bound
compounds) from the full corpus and exports every inscribed object with
metadata as a single JS file the static app loads (file:// friendly).

USAGE (from the decoder/ folder):
    python build_decoder_data.py
Looks for the database at ../data/indus.db, data/indus.db, or indus.db.
Output: decoder_data.js
"""

import sqlite3, os, sys, json
from collections import defaultdict, Counter

for p in (os.path.join("..", "data", "indus.db"), os.path.join("data", "indus.db"), "indus.db"):
    if os.path.exists(p):
        DB = p; break
else:
    sys.exit("FATAL: indus.db not found (looked in ../data, data, .)")

src = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
con = sqlite3.connect(":memory:"); src.backup(con); src.close()

seqs = defaultdict(list)
for sid, idx, gid in con.execute("SELECT seal_id, idx, glyph_id FROM glyph_sequence"):
    seqs[sid].append((idx, gid))
ins = {sid: [g for _, g in sorted(v)] for sid, v in seqs.items()}

meta = {}
for sid, s, m, c in con.execute("SELECT seal_id, site_name, material, cisi FROM seal"):
    mm = (m or "").strip().lower()
    for key in ("steatite","faience","copper","clay","terracotta","ivory","silver","gold","agate","bone","shell"):
        if key in mm: mm = key.capitalize(); break
    else: mm = "Other"
    meta[sid] = {"s": (s or "Unknown").strip() or "Unknown", "m": mm, "c": (c or "").strip()}
icon = dict(con.execute("SELECT seal_id, animal FROM iconography"))

# ---- EXACT v3 grammar derivation (full corpus) ----
first, last, total = Counter(), Counter(), Counter()
for s in ins.values():
    for i, g in enumerate(s):
        total[g] += 1
        if i == 0: first[g] += 1
        if i == len(s) - 1: last[g] += 1
cl = {}
for g, n in total.items():
    if n < 5: cl[g] = "M"
    elif first[g] / n >= 0.5: cl[g] = "H"
    elif last[g] / n >= 0.5: cl[g] = "T"
    else: cl[g] = "M"
for _ in range(2):
    nxt, prv = defaultdict(Counter), defaultdict(Counter)
    for s in ins.values():
        for a, b in zip(s, s[1:]):
            nxt[a][cl.get(b, "M")] += 1; prv[b][cl.get(a, "M")] += 1
    ch = 0
    for g in list(cl):
        if cl[g] != "M" or total[g] < 5: continue
        na, pa = sum(nxt[g].values()), sum(prv[g].values())
        if na >= 5 and nxt[g].get("H", 0) / na >= 0.7: cl[g] = "H"; ch += 1
        elif pa >= 5 and prv[g].get("T", 0) / pa >= 0.6: cl[g] = "H"; ch += 1
    if not ch: break
succ = defaultdict(Counter)
for s in ins.values():
    for a, b in zip(s, s[1:]): succ[a][b] += 1
det = {a: next(iter(c)) for a, c in succ.items() if sum(c.values()) >= 10 and len(c) == 1}

# duplicate formula census
formulas = defaultdict(list)
for sid, s in ins.items():
    formulas[tuple(s)].append(sid)

seals = []
for sid, s in sorted(ins.items()):
    f = formulas[tuple(s)]
    sites = sorted(set(meta[x]["s"] for x in f if x in meta))
    md = meta.get(sid, {"s": "Unknown", "m": "Other", "c": ""})
    seals.append({"i": sid, "q": s, "s": md["s"], "m": md["m"], "c": md["c"],
                  "a": icon.get(sid) or "", "d": len(f),
                  "x": sites if len(f) > 1 else []})

data = {"CL": {str(k): v for k, v in cl.items()},
        "DET": {str(k): v for k, v in det.items()},
        "SEALS": seals}
js = "const INDUS_DATA = " + json.dumps(data, separators=(",", ":")) + ";\n"
with open("decoder_data.js", "w", encoding="utf-8") as f:
    f.write(js)

# sanity: exact checker pass-rate
STROKES = set(range(1, 11))
def viol(s):
    L = len(s); cs = [cl.get(g, "M") for g in s]; v = []
    for i in range(L - 1):
        if cs[i] == "M" and cs[i + 1] == "H": v.append("R1")
        if cs[i] == "T" and cs[i + 1] == "M": v.append("R2")
    for i, g in enumerate(s):
        if g in det and ((i < L - 1 and s[i + 1] != det[g]) or i == L - 1): v.append("R3")
    if s and s[0] in STROKES: v.append("R4")
    return v
elig = [s for s in ins.values() if len(s) >= 3]
p = sum(1 for s in elig if not viol(s))
print(f"decoder_data.js written: {os.path.getsize('decoder_data.js'):,} bytes | "
      f"{len(seals):,} objects | grammar H={sum(1 for c in cl.values() if c=='H')} "
      f"T={sum(1 for c in cl.values() if c=='T')} det={len(det)} | "
      f"in-sample pass (len>=3): {p/len(elig)*100:.1f}%")
