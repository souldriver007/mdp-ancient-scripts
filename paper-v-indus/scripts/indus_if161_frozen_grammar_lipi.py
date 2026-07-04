#!/usr/bin/env python3
"""
indus_if161_frozen_grammar_lipi.py
===================================
KARP MDP -- IF161: Frozen-Grammar Expansion Validation (Paper V)
Author: Adrian Sharman / SoulDriver Research
Methodology: Glass Box. Stdlib only. Reads indus.db read-only + lipi CSV.

PURPOSE
  IF151 derived a 4-rule record grammar (H/T/M classes + R1-R4) from
  80/20 splits WITHIN indus.db and found it generalises to held-out
  indus.db inscriptions (78.8% vs 27.1% shuffled null, 17.8 sigma).
  The standing objection: indus.db is one curated sample -- could the
  grammar be overfit to it?

  IF161 answers this with a genuine OUT-OF-CORPUS test: derive the
  SAME grammar (unchanged rules, unchanged thresholds) from the FULL
  indus.db (all 2,029 seals), then freeze it and parse the ~3,100
  lipi inscriptions that share ICIT/Wells sign numbering but were
  NEVER in indus.db and never touched grammar derivation.

GRAMMAR (frozen, identical to indus_holdout_parse.py v3 -- IF151)
  R1  M->H forbidden (header may not follow content within a record)
  R2  T->M forbidden (content may not follow a closer)
  R3  deterministic compounds (train P=1.0, n>=10) must hold
  R4  numeral signs (G1-G10) may not be inscription-initial
  Classes derived from indus.db only (n>=5): H if first-position
  share >=0.5, T if last-position share >=0.5, else M, then two
  absorption passes (pre-header / record-opener promotion).

HOLDOUT DEFINITION
  A lipi row counts as "unseen by indus.db" if its cisi code is NOT
  among indus.db's 2,029 seal.cisi values (covers both genuinely new
  CISI codes and rows lipi left unlinked, cisi=='-').

TEXT-FIELD CLEANING
  lipi's `text` column encodes sign sequences inside +...+ / ]...+
  brackets, hyphen-delimited, zero-padded to 3 digits, e.g.
  "+740-017-495+" -> [740, 17, 495]. Damaged-sign markers "000" and
  uncertain dual-readings "NNN/NNN" (first candidate kept) are
  cleaned per the roadmap caveat.

USAGE
  python indus_if161_frozen_grammar_lipi.py [indus.db] [lipi_inscriptions.csv]
  Output: console + indus_if161_report.txt
"""

import sqlite3, sys, os, re, csv, random
from collections import defaultdict, Counter

CONFIG = {
    "report_path": "indus_if161_report.txt",
    "seed": 42,
    "min_len": 3,
    "class_threshold": 0.50,
    "class_min_n": 5,
    "det_min_n": 10,
    "absorb_next_H": 0.70,
    "absorb_prev_T": 0.60,
    "absorb_passes": 2,
    "numeral_ids": set(range(1, 11)),
    "n_bootstrap": 20,       # resamples of the frozen holdout, for a CI
}

TEE = []
def out(line=""): print(line); TEE.append(str(line))
def hr(char="=", width=78): out(char * width)

# -------------------------------------------------------------------------
# Loading indus.db (identical logic to indus_holdout_parse.py)
# -------------------------------------------------------------------------

def load_db(path):
    src = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    con = sqlite3.connect(":memory:"); src.backup(con); src.close()
    out(f"[load] indus.db opened read-only and copied to memory -- "
        f"{os.path.getsize(path):,} bytes")
    return con

def build_train_corpus(con):
    seqs = defaultdict(list)
    for sid, idx, gid in con.execute(
            "SELECT seal_id, idx, glyph_id FROM glyph_sequence"):
        seqs[sid].append((idx, gid))
    inscriptions = {sid: [g for _, g in sorted(v)] for sid, v in seqs.items()}
    cur = con.execute("SELECT DISTINCT cisi FROM seal")
    db_cisi = set(r[0] for r in cur.fetchall())
    out(f"[corpus] TRAIN (indus.db, full): {len(inscriptions):,} inscribed "
        f"objects, {sum(len(s) for s in inscriptions.values()):,} tokens, "
        f"{len(db_cisi):,} distinct CISI codes")
    return inscriptions, db_cisi

# -------------------------------------------------------------------------
# lipi CSV loading + text-field cleaning
# -------------------------------------------------------------------------

TOKEN_RE = re.compile(r"[+\]\[]")

def clean_text_field(text):
    """'+740-017-495-000+' -> [740, 17, 495]  (000 = damaged sign, dropped;
    'A/B' dual readings -> first candidate A kept)"""
    if not text:
        return []
    stripped = TOKEN_RE.sub("", text.strip())
    if not stripped:
        return []
    out_ids = []
    for tok in stripped.split("-"):
        tok = tok.strip()
        if not tok:
            continue
        if "/" in tok:
            tok = tok.split("/")[0]
        if tok == "000" or tok == "":
            continue  # damaged-sign marker
        try:
            out_ids.append(int(tok))
        except ValueError:
            continue  # non-numeric residue, skip
    return out_ids

def build_lipi_holdout(csv_path, db_cisi):
    with open(csv_path, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    total_rows = len(rows)
    holdout_seqs = []
    seen_new_cisi = 0
    for row in rows:
        cisi = row.get("cisi", "-")
        if cisi in db_cisi:
            continue  # already in indus.db -- not a genuine holdout
        seq = clean_text_field(row.get("text", ""))
        if len(seq) >= CONFIG["min_len"]:
            holdout_seqs.append(seq)
        seen_new_cisi += 1
    out(f"[corpus] lipi CSV total rows: {total_rows:,}")
    out(f"[corpus] rows with CISI absent from indus.db: {seen_new_cisi:,}")
    out(f"[corpus] HOLDOUT (new, len>={CONFIG['min_len']} after cleaning): "
        f"{len(holdout_seqs):,} inscriptions, "
        f"{sum(len(s) for s in holdout_seqs):,} tokens")
    return holdout_seqs

# -------------------------------------------------------------------------
# Grammar derivation -- IDENTICAL to indus_holdout_parse.py (IF151, frozen)
# -------------------------------------------------------------------------

def derive_grammar(train):
    first = Counter(); last = Counter(); total = Counter()
    for s in train:
        for i, g in enumerate(s):
            total[g] += 1
            if i == 0:
                first[g] += 1
            if i == len(s) - 1:
                last[g] += 1
    classes = {}
    th, mn = CONFIG["class_threshold"], CONFIG["class_min_n"]
    for g, n in total.items():
        if n < mn:
            classes[g] = "M"
        elif first[g] / n >= th:
            classes[g] = "H"
        elif last[g] / n >= th:
            classes[g] = "T"
        else:
            classes[g] = "M"
    for _ in range(CONFIG["absorb_passes"]):
        nxt = defaultdict(Counter); prv = defaultdict(Counter)
        for s in train:
            for a, b in zip(s, s[1:]):
                nxt[a][classes.get(b, "M")] += 1
                prv[b][classes.get(a, "M")] += 1
        changed = 0
        for g in list(classes):
            if classes[g] != "M" or total[g] < mn:
                continue
            n_all = sum(nxt[g].values()); p_all = sum(prv[g].values())
            if n_all >= 5 and nxt[g].get("H", 0) / n_all >= CONFIG["absorb_next_H"]:
                classes[g] = "H"; changed += 1
            elif p_all >= 5 and prv[g].get("T", 0) / p_all >= CONFIG["absorb_prev_T"]:
                classes[g] = "H"; changed += 1
        if not changed:
            break
    succ = defaultdict(Counter)
    for s in train:
        for a, b in zip(s, s[1:]):
            succ[a][b] += 1
    det = {}
    for a, c in succ.items():
        n = sum(c.values())
        if n >= CONFIG["det_min_n"] and len(c) == 1:
            det[a] = next(iter(c))
    return classes, det

def violations(seq, classes, det):
    v = []
    L = len(seq)
    cs = [classes.get(g, "M") for g in seq]
    for i in range(L - 1):
        if cs[i] == "M" and cs[i + 1] == "H":
            v.append("R1_header_after_content")
        if cs[i] == "T" and cs[i + 1] == "M":
            v.append("R2_content_after_closer")
    for i, g in enumerate(seq):
        if g in det and ((i < L - 1 and seq[i + 1] != det[g]) or i == L - 1):
            v.append("R3_broken_compound")
    if seq and seq[0] in CONFIG["numeral_ids"]:
        v.append("R4_numeral_initial")
    return v

def mean_sd(xs):
    m = sum(xs) / len(xs)
    sd = (sum((x - m) ** 2 for x in xs) / len(xs)) ** 0.5
    return m, sd

# -------------------------------------------------------------------------

def main():
    db_path = sys.argv[1] if len(sys.argv) > 1 else "indus.db"
    csv_path = sys.argv[2] if len(sys.argv) > 2 else "lipi_inscriptions.csv"
    if not os.path.exists(db_path):
        sys.exit(f"FATAL: {db_path} not found.")
    if not os.path.exists(csv_path):
        sys.exit(f"FATAL: {csv_path} not found.")

    rng = random.Random(CONFIG["seed"])
    hr("#")
    out("KARP MDP :: IF161 -- FROZEN-GRAMMAR OUT-OF-CORPUS VALIDATION")
    out("(grammar unchanged from IF151 / indus_holdout_parse.py v3)")
    hr("#")

    con = load_db(db_path)
    train_inscriptions, db_cisi = build_train_corpus(con)
    train = [s for s in train_inscriptions.values() if len(s) >= CONFIG["min_len"]]
    out(f"[filter] TRAIN: {len(train):,} indus.db inscriptions of length "
        f">= {CONFIG['min_len']}")

    classes, det = derive_grammar(train)
    n_head = sum(1 for c in classes.values() if c == "H")
    n_term = sum(1 for c in classes.values() if c == "T")
    hr("-")
    out("[GRAMMAR] derived once from the FULL indus.db (frozen thereafter):")
    out(f"  HEADER-class signs:   {n_head}")
    out(f"  TERMINAL-class signs: {n_term}")
    out(f"  Deterministic compounds (P=1.0, n>={CONFIG['det_min_n']}): {len(det)}")
    hr("-")

    holdout = build_lipi_holdout(csv_path, db_cisi)
    if not holdout:
        sys.exit("FATAL: no holdout inscriptions found -- check CISI overlap logic.")

    # Point estimate on the full frozen holdout
    real_fail = Counter()
    parsed = 0
    for s in holdout:
        v = violations(s, classes, det)
        if not v:
            parsed += 1
        else:
            for r in set(v):
                real_fail[r] += 1
    real_rate_point = parsed / len(holdout) * 100

    sh_parsed = 0
    for s in holdout:
        t = s[:]
        rng.shuffle(t)
        if not violations(t, classes, det):
            sh_parsed += 1
    sh_rate_point = sh_parsed / len(holdout) * 100

    # Bootstrap resampling of the (fixed) holdout set for a CI, since the
    # grammar itself is frozen (no re-derivation) -- this estimates
    # sampling variance of the parse-rate statistic, not grammar variance.
    real_rates, sh_rates = [], []
    for _ in range(CONFIG["n_bootstrap"]):
        sample = [holdout[rng.randrange(len(holdout))] for _ in range(len(holdout))]
        p = sum(1 for s in sample if not violations(s, classes, det))
        real_rates.append(p / len(sample) * 100)
        sp = 0
        for s in sample:
            t = s[:]; rng.shuffle(t)
            if not violations(t, classes, det):
                sp += 1
        sh_rates.append(sp / len(sample) * 100)

    rm, rsd = mean_sd(real_rates)
    sm, ssd = mean_sd(sh_rates)
    gap = rm - sm
    gap_sd = (rsd ** 2 + ssd ** 2) ** 0.5
    sigma = gap / gap_sd if gap_sd > 0 else float("inf")

    hr("-")
    out(f"[RESULT] point estimate, full frozen holdout (n={len(holdout):,}):")
    out(f"  REAL out-of-corpus parse rate:  {real_rate_point:.1f}%")
    out(f"  SHUFFLED-null parse rate:       {sh_rate_point:.1f}%")
    out(f"  GAP (point):                    {real_rate_point - sh_rate_point:+.1f} points")
    hr("-")
    out(f"[RESULT] bootstrap ({CONFIG['n_bootstrap']} resamples of the frozen holdout):")
    out(f"  REAL:     {rm:.1f}% +/- {rsd:.1f}%")
    out(f"  SHUFFLED: {sm:.1f}% +/- {ssd:.1f}%")
    out(f"  LOCK METRIC (gap):  {gap:+.1f} points = {sigma:.1f} sigma")
    hr("-")
    out("[RULE-LEVEL FAILURES] (point-estimate holdout parse)")
    for r, c in real_fail.most_common():
        out(f"  {r:>26}: {c:>5} inscriptions ({c / len(holdout) * 100:.1f}%)")
    hr("-")
    out("[COMPARISON TO IF151 in-corpus result]")
    out("  IF151 (within indus.db, 20 splits): 78.8% +/- 1.9% real vs "
        "27.1% +/- 2.2% shuffled, gap +51.6 = 17.8 sigma")
    out(f"  IF161 (out-of-corpus, lipi holdout): {rm:.1f}% +/- {rsd:.1f}% real vs "
        f"{sm:.1f}% +/- {ssd:.1f}% shuffled, gap {gap:+.1f} = {sigma:.1f} sigma")
    hr("-")
    if sigma >= 5 and gap >= 15 and abs(real_rate_point - 78.8) <= 15:
        out("VERDICT: OVERFITTING OBJECTION DEAD. A grammar derived entirely")
        out("from indus.db parses genuinely unseen, independently-compiled")
        out("(lipi/yajnadevam) inscriptions at a rate consistent with IF151's")
        out("in-corpus figure, far beyond the shuffled-order null.")
    elif sigma >= 3:
        out("VERDICT: Grammar generalises out-of-corpus (>=3 sigma) but the")
        out("magnitude differs from IF151 -- report both figures, discuss gap.")
    else:
        out("VERDICT: Grammar does NOT clear the out-of-corpus bar -- the")
        out("IF151 result may be more corpus-specific than the in-corpus")
        out("splits suggested. Report as an open caveat, not a resolved lock.")
    out("")
    out("HONESTY NOTE: lipi is yajnadevam's independent editorial product --")
    out("same ICIT/Wells lineage as indus.db but a different compiler's hand.")
    out("Treat this as semi-independent replication, not a wholly unrelated")
    out("corpus.")
    hr("#")
    with open(CONFIG["report_path"], "w", encoding="utf-8") as f:
        f.write("\n".join(TEE))
    print(f"\nReport written to {CONFIG['report_path']}")

if __name__ == "__main__":
    main()
