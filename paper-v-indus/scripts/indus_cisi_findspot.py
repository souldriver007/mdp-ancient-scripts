#!/usr/bin/env python3
"""
indus_cisi_findspot.py
======================
KARP MDP -- Full CISI Findspot Clustering (Paper V, IF154)
Author: Adrian Sharman / SoulDriver Research
Methodology: Glass Box. Stdlib only. Runs read-only on indus.db.

PURPOSE
  Extends IF109's CISI-adjacency evidence to EVERY duplicate formula
  group, with IF147's homogeneity filter applied FIRST and a per-site
  random-draw null applied to every group (both missing from IF109).

  CISI catalogue numbers (e.g. M-1203) broadly track excavation
  accession order, so duplicate seals catalogued at nearby numbers were
  plausibly found together -- a physical production/archive batch. But
  "nearby" is meaningless without a null: for a site with ~1,000
  catalogued objects, ANY k random objects have some expected spacing.
  A group is a genuine physical batch only if its CISI numbers are
  significantly TIGHTER than random draws of the same size from the
  same site's full CISI number pool.

DESIGN
  1. Duplicate formula groups: identical full sign sequence, length >=
     MIN_LEN, group size >= 2.
  2. IF147 FILTER: a group is a batch CANDIDATE only if all its
     CISI-coded members share ONE site prefix and ONE material.
     Multi-site / multi-material groups are reported separately as
     "distributed formulas" (real, but not production batches).
  3. For each candidate with >= 2 CISI numbers: statistic = mean gap
     between sorted consecutive CISI numbers.
  4. NULL: NULL_ITERS random draws of the same k numbers from that
     site's full CISI pool; report observed mean gap vs null mean +/-
     sd, sigma, and one-sided p (fraction of draws as tight or tighter).
  5. Tight sub-clusters: maximal runs with consecutive gap <= GAP_MAX,
     reported per group (comparable to IF109's "~2.4 tight batches").
  6. Corpus summary: candidates significantly tighter than null at
     p < 0.05, plus a combined verdict.

USAGE
  python indus_cisi_findspot.py [path/to/indus.db]
  Output: console + indus_cisi_findspot_report.txt
"""

import sqlite3, sys, os, re, random
from collections import defaultdict, Counter

CONFIG = {
    "report_path": "indus_cisi_findspot_report.txt",
    "seed": 42,
    "min_len": 3,
    "null_iters": 1000,
    "gap_max": 10,          # consecutive CISI gap defining a tight run
    "max_group_print": 60,  # cap on per-group detail lines
}

TEE = []
def out(line=""): print(line); TEE.append(str(line))
def hr(char="=", width=78): out(char * width)

DEFAULT_DATA_PATHS = [os.path.join("data", "indus.db"),
                      os.path.join("Karp_Indus_Graph", "data", "indus.db"),
                      "indus.db"]

def resolve_data_path(cli_arg):
    candidates = [cli_arg] if cli_arg else DEFAULT_DATA_PATHS
    for p in candidates:
        if p and os.path.exists(p):
            return p
    sys.exit("FATAL: indus.db not found.")

def load(path):
    src = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    con = sqlite3.connect(":memory:"); src.backup(con); src.close()
    out(f"[load] SQLite database opened read-only and copied to memory -- "
        f"{os.path.getsize(path):,} bytes")
    return con

def norm_material(m):
    m = (m or "").strip().lower()
    for key in ("steatite", "faience", "copper", "clay", "terracotta",
                "ivory", "silver", "gold", "agate", "bone", "shell",
                "stoneware", "paste", "limestone"):
        if key in m:
            return key.capitalize()
    return "Other/Unknown"

CISI_RE = re.compile(r"^([A-Za-z]+)-(\d+)$")

def build(con):
    seqs = defaultdict(list)
    for sid, idx, gid in con.execute(
            "SELECT seal_id, idx, glyph_id FROM glyph_sequence"):
        seqs[sid].append((idx, gid))
    inscriptions = {sid: [g for _, g in sorted(v)] for sid, v in seqs.items()}
    cisi, mat = {}, {}
    pools = defaultdict(list)   # site prefix -> all CISI numbers at site
    for sid, c, m in con.execute(
            "SELECT seal_id, cisi, material FROM seal"):
        mat[sid] = norm_material(m)
        mm = CISI_RE.match((c or "").strip())
        if mm:
            pref, num = mm.group(1), int(mm.group(2))
            cisi[sid] = (pref, num)
            pools[pref].append(num)
    out(f"[corpus] {len(inscriptions):,} inscribed, "
        f"{len(cisi):,} CISI-coded, {len(pools)} site prefixes")
    return inscriptions, cisi, mat, pools

def mean_gap(nums):
    s = sorted(nums)
    gaps = [b - a for a, b in zip(s, s[1:])]
    return sum(gaps) / len(gaps)

def tight_runs(nums, gap_max):
    s = sorted(nums)
    runs, cur = [], [s[0]]
    for a, b in zip(s, s[1:]):
        if b - a <= gap_max:
            cur.append(b)
        else:
            runs.append(cur); cur = [b]
    runs.append(cur)
    return runs

def main():
    path = resolve_data_path(sys.argv[1] if len(sys.argv) > 1 else None)
    rng = random.Random(CONFIG["seed"])
    hr("#")
    out("KARP MDP :: FULL CISI FINDSPOT CLUSTERING :: Glass Box (IF154)")
    out("Extends IF109 with the IF147 homogeneity filter and a per-site "
        "random-draw null")
    hr("#")
    con = load(path)
    inscriptions, cisi, mat, pools = build(con)

    groups = defaultdict(list)
    for sid, s in inscriptions.items():
        if len(s) >= CONFIG["min_len"]:
            groups[tuple(s)].append(sid)
    dups = {f: sids for f, sids in groups.items() if len(sids) >= 2}
    out(f"[stage 1] duplicate formula groups (len>={CONFIG['min_len']}, "
        f"n>=2): {len(dups)}")

    candidates, distributed, undercoded = [], [], 0
    for f, sids in dups.items():
        coded = [(sid, cisi[sid], mat.get(sid, "?"))
                 for sid in sids if sid in cisi]
        if len(coded) < 2:
            undercoded += 1
            continue
        prefs = set(c[1][0] for c in coded)
        mats = set(c[2] for c in coded)
        if len(prefs) == 1 and len(mats) == 1:
            candidates.append((f, coded, next(iter(prefs)),
                               next(iter(mats))))
        else:
            distributed.append((f, sorted(prefs), sorted(mats), len(coded)))
    out(f"[stage 2 / IF147 filter] single-site+single-material batch "
        f"candidates: {len(candidates)}")
    out(f"           distributed formulas (multi-site/material, NOT "
        f"batches): {len(distributed)}")
    out(f"           groups with <2 CISI-coded members (untestable): "
        f"{undercoded}")

    hr("-")
    out("[stage 3] per-candidate adjacency vs per-site random-draw null")
    out(f"{'Formula':<38} {'k':>2} {'site':>4} {'obs gap':>8} "
        f"{'null gap':>14} {'p':>7}  verdict")
    sig, weak, total_runs = 0, 0, []
    printed = 0
    results = []
    for f, coded, pref, m in sorted(candidates,
                                    key=lambda x: -len(x[1])):
        nums = [c[1][1] for c in coded]
        pool = pools[pref]
        if len(set(nums)) < 2 or len(pool) <= len(nums):
            continue
        obs = mean_gap(nums)
        draws = []
        for _ in range(CONFIG["null_iters"]):
            draws.append(mean_gap(rng.sample(pool, len(nums))))
        nm = sum(draws) / len(draws)
        nsd = (sum((x - nm) ** 2 for x in draws) / len(draws)) ** 0.5
        p = sum(1 for x in draws if x <= obs) / len(draws)
        runs = tight_runs(nums, CONFIG["gap_max"])
        total_runs.append(len(runs))
        tag = ("BATCH (p<0.05)" if p < 0.05 else
               ("suggestive" if p < 0.15 else "not tighter than chance"))
        if p < 0.05: sig += 1
        elif p < 0.15: weak += 1
        results.append((f, len(nums), pref, m, obs, nm, nsd, p, runs))
        if printed < CONFIG["max_group_print"]:
            fs = "-".join(f"G{g}" for g in f)
            fs = fs if len(fs) <= 36 else fs[:33] + "..."
            out(f"{fs:<38} {len(nums):>2} {pref:>4} {obs:>8.1f} "
                f"{nm:>7.1f}±{nsd:<5.1f} {p:>7.3f}  {tag}")
            printed += 1

    hr("-")
    out("[SUMMARY]")
    tested = len(results)
    out(f"  Batch candidates tested: {tested}")
    out(f"  Significantly tighter than site null (p<0.05): {sig} "
        f"({sig / tested * 100:.0f}%)" if tested else "  none tested")
    out(f"  Suggestive (0.05<=p<0.15): {weak}")
    if total_runs:
        out(f"  Mean tight sub-clusters per candidate (gap<="
            f"{CONFIG['gap_max']}): "
            f"{sum(total_runs) / len(total_runs):.1f} "
            f"(IF109 reported ~2.4 without the homogeneity filter)")
    out(f"  Distributed formulas excluded by IF147 filter: "
        f"{len(distributed)} -- these are shared protocol vocabulary, "
        f"not workshop batches.")
    hr("-")
    if tested and sig / tested >= 0.3:
        out("VERDICT: PHYSICAL BATCH PRODUCTION CONFIRMED at the corpus")
        out("level. A substantial fraction of homogeneous duplicate groups")
        out("cluster in CISI accession space far beyond same-site chance --")
        out("archaeological (non-statistical) support for batch issuance of")
        out("identical documents.")
    elif tested and sig > 0:
        out("VERDICT: MIXED -- some genuine physical batches exist, but")
        out("most homogeneous duplicate groups are not accession-clustered.")
    else:
        out("VERDICT: NO batch clustering beyond chance -- IF109's")
        out("adjacency evidence does not survive the null; treat the")
        out("physical-batch model as unsupported.")
    hr("#")
    with open(CONFIG["report_path"], "w", encoding="utf-8") as f:
        f.write("\n".join(TEE))
    print(f"\nReport written to {CONFIG['report_path']}")

if __name__ == "__main__":
    main()
