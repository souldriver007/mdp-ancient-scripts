#!/usr/bin/env python3
"""
indus_if162_null_battery.py  (IF162 candidate -- adversarial null battery)
=========================================================================
KARP MDP -- Indus Record Grammar: Null Model Battery (Paper V, §5.1 support)
Author: Adrian Sharman / SoulDriver Research
Methodology: Glass Box. Stdlib only. Runs read-only on indus.db.

WHY THIS EXISTS
  IF151 reports the holdout parse rate against a single null: within-document
  order shuffle. That null is open to a tautology objection, and it is the
  objection a hostile reviewer in the Farmer/Sproat lineage will raise first:

      "Your sign classes are DEFINED by positional statistics (first-position
       share >= 0.5 => H; last-position share >= 0.5 => T). Your rules R1/R2
       then test whether positionally-defined signs occur in their defining
       positions. An order-destroying null cannot distinguish a real grammar
       from that definitional circularity. The gap is guaranteed."

  This script answers the objection empirically rather than rhetorically, by
  running the SAME grammar derivation (verbatim from indus_holdout_parse.py
  v3) against four further nulls that attack different joints. Two attack the
  CORPUS (is real sign order richer than low-order statistics?); two attack
  the GRAMMAR (does this particular derivation matter, or would any partition
  of the sign inventory do as well?).

THE BATTERY
  A  REAL / REAL          real held-out documents, grammar from real training
                          -> the IF151 headline figure, recomputed here
  B  SHUFFLE / REAL       held-out documents with sign order destroyed
                          -> the IF151 null, recomputed for comparability
  C  UNIGRAM / REAL       synthetic documents, same length, signs drawn iid
                          from the TRAIN unigram distribution
                          -> corpus-wide frequency null (B is its per-document
                             analogue; C removes document-level inventory too)
  D  MARKOV1 / REAL       synthetic documents, same length, first sign drawn
                          from the TRAIN first-position distribution, then
                          first-order transitions from TRAIN bigrams
                          -> THE DECISIVE NULL. A first-order chain already
                             knows which signs start documents and which signs
                             follow which. If the four rules capture nothing
                             beyond that, D parses at ~A and the grammar is a
                             compact restatement of bigram statistics. If A
                             substantially exceeds D, the rules encode
                             structure above first order.
  E  REAL / SCRAMBLED-TRAIN
                          real held-out documents, but the grammar is derived
                          from a TRAINING corpus whose document-internal order
                          has been destroyed
                          -> if a grammar derived from noise still parses real
                             documents, the derivation is not learning order.
                             E should collapse toward B.
  F  REAL / CLASS-PERMUTED
                          real held-out documents, real grammar, but the H/M/T
                          labels are randomly reassigned across the sign
                          inventory preserving class sizes
                          -> tests whether the SPECIFIC assignment carries the
                             work, or whether any partition of the inventory
                             into runs of the same sizes would parse as well.

READING THE RESULT
  The headline defence is A - D, not A - B. Suggested reporting language once
  the numbers are in:
    A - D >= 15 pts : the grammar encodes structure beyond first-order
                      transition statistics; report A - D alongside A - B and
                      state that the shuffled null is the weaker of the two.
    A - D  5-15 pts : real but modest higher-order signal; report both gaps
                      and soften §5.1 to "beyond first-order statistics" with
                      the measured margin stated.
    A - D <  5 pts  : the four rules are a compact summary of bigram structure.
                      This is still a publishable and useful finding, but the
                      paper must say so plainly and drop the framing that the
                      grammar recovers structure a statistical model would not.
  E and F are pass/fail controls, not headline numbers. E should sit near B.
  F should sit well below A. If either fails to behave, the derivation has a
  problem that matters more than the headline figure.

USAGE
  python indus_if162_null_battery.py [path/to/indus.db]
  Output: console + indus_if162_null_battery_report.txt

NOTE ON PARAMETERS
  CONFIG is copied verbatim from indus_holdout_parse.py v3. Do not tune it
  here. If the two scripts ever disagree on condition A beyond Monte Carlo
  noise, that is a bug in one of them and should be resolved before either
  figure is reported.
"""

import sqlite3, sys, os, random
from collections import defaultdict, Counter

# --- CONFIG: verbatim from indus_holdout_parse.py v3 ---------------------
CONFIG = {
    "report_path": "indus_if162_null_battery_report.txt",
    "seed": 42,
    "n_splits": 20,
    "train_frac": 0.8,
    "min_len": 3,
    "class_threshold": 0.50,
    "class_min_n": 5,
    "det_min_n": 10,
    "absorb_next_H": 0.70,
    "absorb_prev_T": 0.60,
    "absorb_passes": 2,
    "numeral_ids": set(range(1, 11)),  # G1-G10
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

def build_corpus(con):
    seqs = defaultdict(list)
    for sid, idx, gid in con.execute(
            "SELECT seal_id, idx, glyph_id FROM glyph_sequence"):
        seqs[sid].append((idx, gid))
    inscriptions = {sid: [g for _, g in sorted(v)] for sid, v in seqs.items()}
    out(f"[corpus] {len(inscriptions):,} inscribed objects, "
        f"{sum(len(s) for s in inscriptions.values()):,} tokens")
    return inscriptions

# -------------------------------------------------------------------------
# Grammar derivation and violation test -- VERBATIM from v3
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
    if seq[0] in CONFIG["numeral_ids"]:
        v.append("R4_numeral_initial")
    return v

def parse_rate(docs, classes, det):
    if not docs:
        return 0.0
    ok = sum(1 for s in docs if not violations(s, classes, det))
    return ok / len(docs) * 100

# -------------------------------------------------------------------------
# Null corpus generators
# -------------------------------------------------------------------------

def build_samplers(train):
    """Return (unigram, first_position, transition) weighted samplers."""
    uni = Counter(); firstpos = Counter(); trans = defaultdict(Counter)
    for s in train:
        firstpos[s[0]] += 1
        for g in s:
            uni[g] += 1
        for a, b in zip(s, s[1:]):
            trans[a][b] += 1

    def to_pair(counter):
        keys = list(counter.keys())
        wts = [counter[k] for k in keys]
        return keys, wts

    uni_pair = to_pair(uni)
    first_pair = to_pair(firstpos)
    trans_pair = {a: to_pair(c) for a, c in trans.items()}
    return uni_pair, first_pair, trans_pair

def draw(rng, pair):
    keys, wts = pair
    return rng.choices(keys, weights=wts, k=1)[0]

def gen_unigram(rng, lengths, uni_pair):
    return [[draw(rng, uni_pair) for _ in range(n)] for n in lengths]

def gen_markov1(rng, lengths, first_pair, trans_pair, uni_pair):
    docs = []
    for n in lengths:
        seq = [draw(rng, first_pair)]
        while len(seq) < n:
            nxt_pair = trans_pair.get(seq[-1])
            seq.append(draw(rng, nxt_pair) if nxt_pair else draw(rng, uni_pair))
        docs.append(seq)
    return docs

def scramble_corpus(rng, docs):
    out_docs = []
    for s in docs:
        t = s[:]
        rng.shuffle(t)
        out_docs.append(t)
    return out_docs

def permute_classes(rng, classes):
    """Reassign H/M/T labels across signs, preserving the count of each class."""
    signs = list(classes.keys())
    labels = [classes[g] for g in signs]
    rng.shuffle(labels)
    return dict(zip(signs, labels))

# -------------------------------------------------------------------------

def run_split(corpus, rng):
    pool = corpus[:]
    rng.shuffle(pool)
    cut = int(len(pool) * CONFIG["train_frac"])
    train, test = pool[:cut], pool[cut:]
    lengths = [len(s) for s in test]

    classes, det = derive_grammar(train)
    uni_pair, first_pair, trans_pair = build_samplers(train)

    res = {}
    # A: real documents, real grammar
    res["A"] = parse_rate(test, classes, det)
    # B: order-shuffled documents, real grammar
    res["B"] = parse_rate(scramble_corpus(rng, test), classes, det)
    # C: unigram-sampled synthetic documents, real grammar
    res["C"] = parse_rate(gen_unigram(rng, lengths, uni_pair), classes, det)
    # D: Markov(1)-generated synthetic documents, real grammar
    res["D"] = parse_rate(
        gen_markov1(rng, lengths, first_pair, trans_pair, uni_pair),
        classes, det)
    # E: real documents, grammar derived from order-destroyed training
    sc_classes, sc_det = derive_grammar(scramble_corpus(rng, train))
    res["E"] = parse_rate(test, sc_classes, sc_det)
    res["E_shuf"] = parse_rate(scramble_corpus(rng, test), sc_classes, sc_det)
    # F: real documents, real grammar with class labels permuted
    fclasses = permute_classes(rng, classes)
    res["F"] = parse_rate(test, fclasses, det)
    res["F_shuf"] = parse_rate(scramble_corpus(rng, test), fclasses, det)

    # class-inventory diagnostics: a degenerate grammar accepts everything,
    # so raw parse rate is NOT interpretable for E/F -- the gap is.
    res["_n_HT_real"] = sum(1 for v in classes.values() if v in ("H", "T"))
    res["_n_HT_scram"] = sum(1 for v in sc_classes.values() if v in ("H", "T"))
    res["_gap_A"] = res["A"] - res["B"]
    res["_gap_E"] = res["E"] - res["E_shuf"]
    res["_gap_F"] = res["F"] - res["F_shuf"]

    return res, len(test)

def mean_sd(xs):
    m = sum(xs) / len(xs)
    sd = (sum((x - m) ** 2 for x in xs) / len(xs)) ** 0.5
    return m, sd

LABELS = {
    "A": ("REAL / REAL", "held-out documents, grammar from real training"),
    "B": ("SHUFFLE / REAL", "held-out documents, sign order destroyed"),
    "C": ("UNIGRAM / REAL", "synthetic, iid draws from train unigram freqs"),
    "D": ("MARKOV1 / REAL", "synthetic, train first-position + bigram chain"),
    "E": ("REAL / SCRAMBLED-TRAIN", "grammar derived from order-destroyed train"),
    "F": ("REAL / CLASS-PERMUTED", "H/M/T labels reassigned, sizes preserved"),
}

def main():
    path = resolve_data_path(sys.argv[1] if len(sys.argv) > 1 else None)
    rng = random.Random(CONFIG["seed"])
    hr("#")
    out("KARP MDP :: NULL MODEL BATTERY :: Glass Box (IF162 candidate)")
    hr("#")
    out("Adversarial validation of the IF151 record grammar. Same derivation,")
    out("same parameters, six conditions. The headline defence is A - D.")
    out("")
    out(f"Pre-registered parameters: {CONFIG['n_splits']} splits, "
        f"{round(CONFIG['train_frac']*100)}/{round((1-CONFIG['train_frac'])*100)} "
        f"train/test, min length {CONFIG['min_len']}, "
        f"class threshold {CONFIG['class_threshold']}, "
        f"det bigram n>={CONFIG['det_min_n']}, "
        f"absorption {CONFIG['absorb_next_H']}/{CONFIG['absorb_prev_T']} "
        f"x{CONFIG['absorb_passes']}, seed {CONFIG['seed']}")
    con = load(path)
    inscriptions = build_corpus(con)
    corpus = [s for s in inscriptions.values() if len(s) >= CONFIG["min_len"]]
    out(f"[filter] {len(corpus):,} inscriptions of length >= "
        f"{CONFIG['min_len']} enter the test")

    acc = defaultdict(list)
    test_ns = []
    for _ in range(CONFIG["n_splits"]):
        res, tn = run_split(corpus, rng)
        for k, v in res.items():
            acc[k].append(v)
        test_ns.append(tn)

    stats = {k: mean_sd(v) for k, v in acc.items()}
    a_m, a_sd = stats["A"]

    hr("-")
    out(f"[RESULT] across {CONFIG['n_splits']} independent train/test splits "
        f"(mean holdout {mean_sd(test_ns)[0]:.0f} inscriptions)")
    out("")
    out(f"  {'CONDITION':<26}{'PARSE RATE':>16}{'GAP vs A':>12}{'SIGMA':>9}")
    out(f"  {'-'*26}{'-'*16}{'-'*12}{'-'*9}")
    for k in ["A", "B", "C", "D", "E", "F"]:
        m, sd = stats[k]
        name = LABELS[k][0]
        if k == "A":
            out(f"  {k} {name:<24}{m:>7.1f}% +/-{sd:>4.1f}%{'--':>12}{'--':>9}")
        else:
            gap = a_m - m
            gsd = (a_sd ** 2 + sd ** 2) ** 0.5
            sig = gap / gsd if gsd > 0 else float("inf")
            out(f"  {k} {name:<24}{m:>7.1f}% +/-{sd:>4.1f}%"
                f"{gap:>+11.1f}{sig:>9.1f}")
    out("")
    for k in ["A", "B", "C", "D", "E", "F"]:
        out(f"    {k} = {LABELS[k][1]}")

    hr("-")
    gap_b = a_m - stats["B"][0]
    gap_d = a_m - stats["D"][0]
    out("[INTERPRETATION]")
    out(f"  Order-shuffle gap (A - B):            {gap_b:+.1f} points")
    out(f"  First-order Markov gap (A - D):       {gap_d:+.1f} points  <-- headline")
    out("")
    if gap_d >= 15:
        out("  VERDICT: the grammar encodes structure beyond first-order")
        out("  transition statistics. A first-order chain that already knows")
        out("  document-initial preferences and sign-to-sign transitions still")
        out("  fails the four rules far more often than real documents do.")
        out("  Report A - D as the primary gap; A - B is the weaker null.")
    elif gap_d >= 5:
        out("  VERDICT: real but modest higher-order signal. Report BOTH gaps")
        out("  and state the measured margin over the Markov null explicitly.")
        out("  Soften any claim that the grammar captures what a statistical")
        out("  model cannot -- it captures somewhat more, by this margin.")
    else:
        out("  VERDICT: the four rules are substantially a compact summary of")
        out("  first-order transition structure. This remains a genuine and")
        out("  useful result -- a four-rule specification is far more legible")
        out("  and more falsifiable than a transition matrix -- but the paper")
        out("  must say so plainly and must not claim structure beyond")
        out("  first-order statistics.")
    out("")
    out("[CONTROLS -- scored on GAP, not raw parse rate]")
    out("  A degenerate grammar (few or no H/T signs) cannot fire R1/R2 and so")
    out("  accepts nearly everything. Its raw parse rate is therefore HIGH and")
    out("  meaningless. The discriminating quantity is real-minus-shuffled.")
    out("")
    gA = mean_sd(acc["_gap_A"])[0]
    gE = mean_sd(acc["_gap_E"])[0]
    gF = mean_sd(acc["_gap_F"])[0]
    ht_r = mean_sd(acc["_n_HT_real"])[0]
    ht_s = mean_sd(acc["_n_HT_scram"])[0]
    out(f"  Classified H+T signs, real training:      {ht_r:.1f}")
    out(f"  Classified H+T signs, scrambled training: {ht_s:.1f}")
    out(f"  Discriminative gap, real grammar (A - B):        {gA:+.1f}")
    out(f"  Discriminative gap, scrambled-train grammar (E): {gE:+.1f}")
    out(f"  Discriminative gap, class-permuted grammar (F):  {gF:+.1f}")
    out("")
    if ht_s <= ht_r * 0.35 and gE <= gA * 0.35:
        out("  E: PASS -- order-destroyed training does not yield a grammar. The")
        out("  derivation collapses to a near-empty ruleset that accepts almost")
        out("  anything, and its discriminative gap falls accordingly. Real sign")
        out("  order is required to recover classes at all.")
    else:
        out("  E: INVESTIGATE -- a grammar derived from order-destroyed training")
        out("  retains discriminative power. Resolve before reporting IF151.")
    if gF <= gA * 0.5:
        out("  F: PASS -- a size-matched random partition of the sign inventory")
        out(f"  retains only {gF/gA*100:.0f}% of the real assignment's discriminative gap.")
        out("  The specific H/M/T assignment does the work.")
    else:
        out("  F: INVESTIGATE -- a random partition of similar shape performs")
        out("  comparably, which would weaken the class-level claim.")
    hr("#")
    with open(CONFIG["report_path"], "w", encoding="utf-8") as f:
        f.write("\n".join(TEE))
    print(f"\nReport written to {CONFIG['report_path']}")

if __name__ == "__main__":
    main()
