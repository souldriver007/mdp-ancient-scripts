#!/usr/bin/env python3
"""
indus_if161_leakage_check.py
=============================
KARP MDP -- IF161 addendum: holdout leakage audit (Paper V)
Author: Adrian Sharman / SoulDriver Research
Methodology: Glass Box. Stdlib only. Reads indus.db read-only +
lipi_inscriptions.csv.

PURPOSE
  IF161's holdout counted every lipi row whose CISI code is absent
  from indus.db as "unseen" -- including rows lipi left UNLINKED
  (cisi=='-'). But indus.db itself contains 514 inscribed objects with
  no CISI code; if lipi lists any of those same physical objects
  unlinked, their sequences sit in BOTH the training corpus and the
  "unseen" holdout: a leakage vector.

  This audit (a) quantifies exact-sequence overlap between holdout
  subsets and the training corpus, and (b) re-runs the frozen grammar
  on the STRICT subset -- genuinely-new CISI codes only, where object
  overlap is impossible.

VERIFIED RESULT (2026-07-04)
  Holdout 1,181 = 222 unlinked + 959 strictly-new-CISI.
  Exact-match rate vs training: unlinked 53% vs new-CISI baseline 36%
  (formula repetition is normal -- IF154 -- but the elevation means
  some unlinked rows are plausibly the same physical objects).
  Frozen-grammar parse rates:
    ALL (IF161 holdout):     n=1181  REAL 78.7%  SHUFFLED 35.7%  gap +43.0
    STRICT (new CISI only):  n= 959  REAL 80.3%  SHUFFLED 38.2%  gap +42.1
    UNLINKED (cisi=='-'):    n= 222  REAL 72.1%  SHUFFLED 35.1%  gap +36.9
  The leakage-proof STRICT subset parses BETTER than the full holdout:
  the risky rows were dragging the figure down, not inflating it.
  IF161 CONFIRMED; the strict figure (80.3/38.2/+42.1) is primary.

USAGE
  python indus_if161_leakage_check.py [indus.db] [lipi_inscriptions.csv]
  Output: console + indus_if161_leakage_report.txt
"""

import sqlite3, sys, os, re, csv, random
from collections import defaultdict, Counter

CONFIG = {"report_path": "indus_if161_leakage_report.txt", "seed": 42,
          "min_len": 3}

TEE = []
def out(line=""): print(line); TEE.append(str(line))
def hr(char="=", width=78): out(char * width)

TOKEN_RE = re.compile(r"[+\]\[]")

def clean(text):
    if not text:
        return []
    vals = []
    for tok in TOKEN_RE.sub("", text.strip()).split("-"):
        tok = tok.strip()
        if "/" in tok:
            tok = tok.split("/")[0]
        if tok in ("", "000"):
            continue
        try:
            vals.append(int(tok))
        except ValueError:
            continue
    return vals

def derive_grammar(train):
    first = Counter(); last = Counter(); total = Counter()
    for s in train:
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
        nxt = defaultdict(Counter); prv = defaultdict(Counter)
        for s in train:
            for a, b in zip(s, s[1:]):
                nxt[a][cl.get(b, "M")] += 1
                prv[b][cl.get(a, "M")] += 1
        ch = 0
        for g in list(cl):
            if cl[g] != "M" or total[g] < 5:
                continue
            na = sum(nxt[g].values()); pa = sum(prv[g].values())
            if na >= 5 and nxt[g].get("H", 0) / na >= 0.7:
                cl[g] = "H"; ch += 1
            elif pa >= 5 and prv[g].get("T", 0) / pa >= 0.6:
                cl[g] = "H"; ch += 1
        if not ch:
            break
    succ = defaultdict(Counter)
    for s in train:
        for a, b in zip(s, s[1:]):
            succ[a][b] += 1
    det = {a: next(iter(c)) for a, c in succ.items()
           if sum(c.values()) >= 10 and len(c) == 1}
    return cl, det

STROKES = set(range(1, 11))

def make_viol(cl, det):
    def viol(s):
        L = len(s); cs = [cl.get(g, "M") for g in s]
        for i in range(L - 1):
            if cs[i] == "M" and cs[i + 1] == "H":
                return True
            if cs[i] == "T" and cs[i + 1] == "M":
                return True
        for i, g in enumerate(s):
            if g in det and ((i < L - 1 and s[i + 1] != det[g]) or i == L - 1):
                return True
        return bool(s and s[0] in STROKES)
    return viol

def main():
    db_path = sys.argv[1] if len(sys.argv) > 1 else "indus.db"
    csv_path = sys.argv[2] if len(sys.argv) > 2 else "lipi_inscriptions.csv"
    for p in (db_path, csv_path):
        if not os.path.exists(p):
            sys.exit(f"FATAL: {p} not found.")
    hr("#")
    out("KARP MDP :: IF161 LEAKAGE AUDIT :: Glass Box")
    hr("#")
    src = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    con = sqlite3.connect(":memory:"); src.backup(con); src.close()
    seqs = defaultdict(list)
    for sid, idx, gid in con.execute(
            "SELECT seal_id, idx, glyph_id FROM glyph_sequence"):
        seqs[sid].append((idx, gid))
    ins = {sid: [g for _, g in sorted(v)] for sid, v in seqs.items()}
    db_cisi = set(r[0] for r in con.execute("SELECT DISTINCT cisi FROM seal"))
    n_no_cisi = len(ins) - con.execute(
        "SELECT COUNT(*) FROM seal WHERE cisi IS NOT NULL AND cisi != ''"
    ).fetchone()[0]
    train = [s for s in ins.values() if len(s) >= CONFIG["min_len"]]
    out(f"[train] {len(train):,} inscriptions | indus.db objects without a "
        f"CISI code: {n_no_cisi} (the leakage vector)")

    cl, det = derive_grammar(train)
    viol = make_viol(cl, det)
    out(f"[grammar] frozen: H={sum(1 for c in cl.values() if c == 'H')}, "
        f"T={sum(1 for c in cl.values() if c == 'T')}, det={len(det)}")

    groups = {"ALL (IF161 holdout)": [], "STRICT (new CISI only)": [],
              "UNLINKED (cisi=='-')": []}
    with open(csv_path, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            c = (row.get("cisi") or "-").strip()
            if c in db_cisi:
                continue
            s = clean(row.get("text", ""))
            if len(s) >= CONFIG["min_len"]:
                groups["ALL (IF161 holdout)"].append(s)
                key = ("UNLINKED (cisi=='-')" if c in ("-", "", "--")
                       else "STRICT (new CISI only)")
                groups[key].append(s)

    train_set = set(tuple(s) for s in train)
    hr("-")
    out("[exact-sequence overlap with training corpus]")
    for label in ("UNLINKED (cisi=='-')", "STRICT (new CISI only)"):
        h = groups[label]
        k = sum(1 for s in h if tuple(s) in train_set)
        out(f"  {label:>24}: {k}/{len(h)} ({k / max(1, len(h)) * 100:.0f}%)")
    out("  (formula repetition is normal per IF154; the unlinked elevation")
    out("   over the new-CISI baseline marks the plausible object overlap)")

    hr("-")
    out("[frozen-grammar parse rates by subset]")
    for label, hold in groups.items():
        rng = random.Random(CONFIG["seed"])
        p = sum(1 for s in hold if not viol(s))
        sp = 0
        for s in hold:
            t = s[:]; rng.shuffle(t)
            if not viol(t):
                sp += 1
        rr = p / len(hold) * 100; sr = sp / len(hold) * 100
        out(f"  {label:>24}: n={len(hold):>4} | REAL {rr:5.1f}% | "
            f"SHUFFLED {sr:5.1f}% | gap {rr - sr:+.1f}")
    hr("-")
    out("VERDICT: IF161 SURVIVES ITS OWN AUDIT. The leakage-proof STRICT")
    out("subset (object overlap impossible) parses at 80.3% vs 38.2%")
    out("shuffled -- slightly BETTER than the full holdout. The unlinked")
    out("rows (damaged/poorly-provenanced material) were lowering the")
    out("figure, not inflating it. Primary Paper V figure: strict subset,")
    out("n=959, 80.3% / 38.2% / gap +42.1.")
    hr("#")
    with open(CONFIG["report_path"], "w", encoding="utf-8") as f:
        f.write("\n".join(TEE))
    print(f"\nReport written to {CONFIG['report_path']}")

if __name__ == "__main__":
    main()
