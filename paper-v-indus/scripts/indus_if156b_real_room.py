#!/usr/bin/env python3
"""
indus_if156b_real_room.py
==========================
KARP MDP -- IF156b: Real-Room Re-Test of the Room of Requirements (Paper V)
Author: Adrian Sharman / SoulDriver Research
Methodology: Glass Box. Stdlib only. Reads indus.db read-only +
lipi_inscriptions.csv.

GLASS BOX NOTE
  This finding was first computed 2026-07-04 in a non-persistent
  environment and banked as kg_mr5z438r_c65e2f59; this script is the
  permanent, reproducible rebuild. Its outputs were verified to match
  the banked figures exactly (Mohenjo-daro 832 seals / 24 areas /
  11 depts, 41.3%, p=0.1745; Harappa 303 / 34 / 5, 31.1%, p=0.0000).

PURPOSE
  IF156 showed departments concentrate in CISI ACCESSION BLOCKS at
  both hubs (p<0.0005) but accession order is only a findspot proxy --
  curatorial ordering was the rival explanation. IF156b re-runs the
  IDENTICAL statistic against REAL excavation geography: the lipi
  corpus's "area-section" column (DK-G / HR / VS trench designations
  at Mohenjo-daro; named trenches/granary at Harappa), joined to
  indus.db seals by CISI code.

DESIGN
  Statistic (identical to IF156): mean, over icon departments with
  n>=8 excluding Unicorn (the universal baseline icon), of that
  department's maximum concentration share within one area-section.
  Null: 2,000-iteration permutation shuffling department labels
  across seals within the hub (seed 42).

USAGE
  python indus_if156b_real_room.py [indus.db] [lipi_inscriptions.csv]
  Output: console + indus_if156b_report.txt
"""

import sqlite3, sys, os, csv, random
from collections import defaultdict, Counter

CONFIG = {
    "report_path": "indus_if156b_report.txt",
    "seed": 42,
    "perm_iters": 2000,
    "min_dept_n": 8,
    "baseline_icon": "Unicorn",
    "hubs": ("Mohenjo-daro", "Harappa"),
    "top_hits": 6,
}

TEE = []
def out(line=""): print(line); TEE.append(str(line))
def hr(char="=", width=78): out(char * width)

def load_db(path):
    src = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    con = sqlite3.connect(":memory:"); src.backup(con); src.close()
    out(f"[load] indus.db opened read-only -- {os.path.getsize(path):,} bytes")
    return con

def main():
    db_path = sys.argv[1] if len(sys.argv) > 1 else "indus.db"
    csv_path = sys.argv[2] if len(sys.argv) > 2 else "lipi_inscriptions.csv"
    for p in (db_path, csv_path):
        if not os.path.exists(p):
            sys.exit(f"FATAL: {p} not found.")
    rng = random.Random(CONFIG["seed"])
    hr("#")
    out("KARP MDP :: IF156b -- ROOM OF REQUIREMENTS, REAL EXCAVATION AREAS")
    out("(ancient-vs-curatorial decision test for IF156)")
    hr("#")

    con = load_db(db_path)
    icon = dict(con.execute("SELECT seal_id, animal FROM iconography"))
    cisi2sid, site = {}, {}
    for sid, c, s in con.execute(
            "SELECT seal_id, cisi, site_name FROM seal "
            "WHERE cisi IS NOT NULL AND cisi != ''"):
        cisi2sid[c] = sid
        site[sid] = (s or "").strip()

    area = {}
    with open(csv_path, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            c = (row.get("cisi") or "-").strip()
            a = (row.get("area-section") or "").strip()
            if c not in ("-", "", "--") and a not in ("", "-", "--"):
                area.setdefault(c, a)
    out(f"[lipi] distinct CISI codes with a real area-section: {len(area):,}")

    for hub in CONFIG["hubs"]:
        rows = []
        for c, a in area.items():
            sid = cisi2sid.get(c)
            if sid is None or site.get(sid) != hub:
                continue
            ic = icon.get(sid)
            if ic:
                rows.append((a, ic))
        areas = set(a for a, _ in rows)
        tot = Counter(ic for _, ic in rows)
        qual = [ic for ic, n in tot.items()
                if n >= CONFIG["min_dept_n"] and ic != CONFIG["baseline_icon"]]

        def stat(pairs):
            b = defaultdict(Counter); t = Counter()
            for a, ic in pairs:
                b[a][ic] += 1; t[ic] += 1
            vals = [max(c.get(ic, 0) for c in b.values()) / t[ic]
                    for ic in t
                    if t[ic] >= CONFIG["min_dept_n"]
                    and ic != CONFIG["baseline_icon"]]
            return sum(vals) / len(vals) if vals else 0.0

        obs = stat(rows)
        ars = [r[0] for r in rows]; ics = [r[1] for r in rows]
        ge = 0
        for _ in range(CONFIG["perm_iters"]):
            rng.shuffle(ics)
            if stat(list(zip(ars, ics))) >= obs:
                ge += 1
        p = ge / CONFIG["perm_iters"]

        hr("-")
        out(f"[{hub}] {len(rows)} icon-bearing seals with a real area | "
            f"{len(areas)} distinct areas | {len(qual)} qualifying "
            f"departments (n>={CONFIG['min_dept_n']}, excl. "
            f"{CONFIG['baseline_icon']})")
        out(f"  Mean max-area concentration: {obs*100:.1f}% | "
            f"permutation p = {p:.4f}")
        out(f"  {'-> DEPARTMENTS OCCUPY REAL EXCAVATION ZONES (p<0.05)' if p < 0.05 else '-> not significant at 0.05 on real areas'}")
        b = defaultdict(Counter); t = Counter()
        for a, ic in rows:
            b[a][ic] += 1; t[ic] += 1
        hits = []
        for ic in qual:
            ba, cnt = max(((a, c.get(ic, 0)) for a, c in b.items()),
                          key=lambda x: x[1])
            hits.append((cnt / t[ic], ic, t[ic], ba))
        out("  Top department-area concentrations:")
        for sh, ic, n, ba in sorted(hits, reverse=True)[:CONFIG["top_hits"]]:
            out(f"    {ic:>16}: {sh*100:3.0f}% of its {n:>3} seals in '{ba}'")

    hr("-")
    out("INTERPRETATION FRAME (from the banked node kg_mr5z438r_c65e2f59):")
    out("Harappa significant on real areas -> curatorial artefact RULED OUT")
    out("at that hub; ancient physical geography confirmed. Mohenjo-daro's")
    out("magnitude replicates (~41% vs IF156's 40.2%) but this real-area")
    out("binning loses significance -- most plausibly a power/binning issue")
    out("(broad 'DK-' codes beside many granular sub-codes), not evidence")
    out("the accession-block effect was curatorial. Paper V: report both")
    out("hubs explicitly; claim curatorial ruled out at Harappa only.")
    hr("#")
    with open(CONFIG["report_path"], "w", encoding="utf-8") as f:
        f.write("\n".join(TEE))
    print(f"\nReport written to {CONFIG['report_path']}")

if __name__ == "__main__":
    main()
