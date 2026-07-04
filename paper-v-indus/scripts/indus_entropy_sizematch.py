#!/usr/bin/env python3
"""
indus_entropy_sizematch.py
==========================
KARP MDP -- Indus Size-Matched Entropy Audit Battery (Paper V)
Author: Adrian Sharman / SoulDriver Research
Methodology: Glass Box. Stdlib only. Runs read-only on indus.db.

PURPOSE
  Retroactive application of the Size-Matching Rule (methodology node
  kg_mr5wodo5_564af7b8) to every H2 comparison in Paper V. Conditional
  bigram entropy H2 is downward-biased at small samples; raw deltas
  between groups differing >2x in bigram count are inadmissible.

  For every comparison: the LARGER group is bootstrap-subsampled
  (structure-preserving, whole inscriptions) down to the smaller group's
  bigram count, 500 iterations. Report corrected delta, sigma, one-sided p.

TARGETS
  EA1  IF60  Monsters (len>10) vs Dockets (len 3-5)
  EA2  IF55  Long (len>=7) vs Dockets (len 3-5)
  EA3  IF66  Hub vs Periphery (replication of 2026-07-04 audit revision)
  EA4  IF66  4-gram fidelity vs Hub-Internal Subsample Null
  EA5  WF5   Steatite vs Clay (H2, size-matched)
  EA6  IF73  Each peripheral site vs size-matched Hub (individual H2s)

USAGE
  python indus_entropy_sizematch.py [path\\to\\indus.db]
  Output: console + indus_entropy_sizematch_report.txt
"""

import sqlite3, sys, os, math, random
from collections import defaultdict, Counter

CONFIG = {
    "report_path": "indus_entropy_sizematch_report.txt",
    "seed": 42,
    "iterations": 500,
    "ngram_null_iterations": 300,
    "hub_sites": ["Mohenjo-daro", "Harappa"],
    "peripheral_sites": ["Lothal", "Kalibangan", "Chanhujo-daro",
                          "Nausharo", "Banawali", "Allahdino", "Alamgirpur"],
    "min_site_inscriptions": 10,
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

def build_corpus(con):
    seqs = defaultdict(list)
    for sid, idx, gid in con.execute(
            "SELECT seal_id, idx, glyph_id FROM glyph_sequence"):
        seqs[sid].append((idx, gid))
    inscriptions = {sid: [g for _, g in sorted(v)] for sid, v in seqs.items()}
    meta = {}
    for sid, site, mat in con.execute(
            "SELECT seal_id, site_name, material FROM seal"):
        meta[sid] = {"site": (site or "Unknown").strip() or "Unknown",
                     "material": norm_material(mat)}
    for sid in inscriptions:
        if sid not in meta:
            meta[sid] = {"site": "Unknown", "material": "Other/Unknown"}
    out(f"[corpus] {len(inscriptions):,} inscribed objects, "
        f"{sum(len(s) for s in inscriptions.values()):,} tokens")
    return inscriptions, meta

# -------------------------------------------------------------------------
# Core statistics
# -------------------------------------------------------------------------

def bigrams_of(group):
    b = []
    for s in group:
        b.extend(zip(s, s[1:]))
    return b

def h2_from_bigrams(bigrams):
    big = Counter(bigrams)
    uni = Counter(a for a, _ in bigrams)
    n = len(bigrams)
    if n == 0:
        return 0.0
    h = 0.0
    for (a, b), c in big.items():
        h -= (c / n) * math.log2(c / uni[a])
    return h

def subsample_to_bigrams(group, target_bigrams, rng):
    """Structure-preserving: draw whole inscriptions until bigram budget met."""
    pool = group[:]
    rng.shuffle(pool)
    samp, nb = [], 0
    for s in pool:
        if nb >= target_bigrams:
            break
        samp.append(s)
        nb += max(0, len(s) - 1)
    return samp

def size_matched_compare(label, big_group, big_name, small_group, small_name,
                         iterations, rng):
    """Bootstrap the larger group down to the smaller group's bigram count."""
    bb = bigrams_of(big_group)
    sb = bigrams_of(small_group)
    if len(sb) > len(bb):  # swap so 'big' really is bigger
        big_group, small_group = small_group, big_group
        big_name, small_name = small_name, big_name
        bb, sb = sb, bb
    raw_big, raw_small = h2_from_bigrams(bb), h2_from_bigrams(sb)
    hs = []
    for _ in range(iterations):
        samp = subsample_to_bigrams(big_group, len(sb), rng)
        hs.append(h2_from_bigrams(bigrams_of(samp)))
    m = sum(hs) / len(hs)
    sd = (sum((x - m) ** 2 for x in hs) / len(hs)) ** 0.5
    delta_raw = raw_small - raw_big
    delta_matched = raw_small - m
    sigma = delta_matched / sd if sd > 0 else float("inf")
    p_low = sum(1 for x in hs if x <= raw_small) / len(hs)
    p_high = sum(1 for x in hs if x >= raw_small) / len(hs)
    p_one = min(p_low, p_high)
    hr("-")
    out(f"[{label}] {small_name} vs {big_name}")
    out(f"  {big_name:>28}: {len(big_group):>5} insc / {len(bb):>6} bigrams / "
        f"raw H2 = {raw_big:.3f}")
    out(f"  {small_name:>28}: {len(small_group):>5} insc / {len(sb):>6} bigrams / "
        f"raw H2 = {raw_small:.3f}")
    out(f"  Raw delta ({small_name} - {big_name}): {delta_raw:+.3f} bits  "
        f"<-- INADMISSIBLE if bigram counts differ >2x")
    out(f"  {big_name} size-matched to {len(sb)} bigrams "
        f"({iterations} iters): H2 = {m:.3f} +/- {sd:.3f}")
    out(f"  SIZE-MATCHED delta: {delta_matched:+.3f} bits = {sigma:+.1f} sigma, "
        f"one-sided p = {p_one:.3f}")
    if abs(sigma) >= 3:
        verdict = "SURVIVES size-matching (>=3 sigma)."
    elif abs(sigma) >= 2:
        verdict = "WEAK -- survives at 2-3 sigma only."
    else:
        verdict = "DOES NOT SURVIVE -- raw delta was a sample-size artefact."
    out(f"  VERDICT: {verdict}")
    inflation = (abs(delta_raw) / abs(delta_matched)) if delta_matched != 0 else float("inf")
    out(f"  Raw-delta inflation factor: {inflation:.1f}x")
    return {"raw_delta": delta_raw, "matched_delta": delta_matched,
            "sigma": sigma, "p": p_one, "matched_mean": m, "matched_sd": sd}

# -------------------------------------------------------------------------
# EA4: hub-internal subsample null for 4-gram fidelity
# -------------------------------------------------------------------------

def fourgrams(group):
    s4 = set()
    for s in group:
        for i in range(len(s) - 3):
            s4.add(tuple(s[i:i + 4]))
    return s4

def ea4_fourgram_null(hub, peri, iterations, rng):
    hr("-")
    out("[EA4] IF66 leg 2 -- 4-gram fidelity vs Hub-Internal Subsample Null")
    h4, p4 = fourgrams(hub), fourgrams(peri)
    shared = h4 & p4
    peri_ov = len(shared) / len(p4) * 100 if p4 else 0.0
    out(f"  Hub 4-grams: {len(h4)} | Peripheral 4-grams: {len(p4)} | "
        f"Shared: {len(shared)} -> peripheral overlap {peri_ov:.1f}%")
    overlaps = []
    for _ in range(iterations):
        pool = hub[:]
        rng.shuffle(pool)
        samp, rest = pool[:len(peri)], pool[len(peri):]
        s4, r4 = fourgrams(samp), fourgrams(rest)
        if s4:
            overlaps.append(len(s4 & r4) / len(s4) * 100)
    m = sum(overlaps) / len(overlaps)
    sd = (sum((x - m) ** 2 for x in overlaps) / len(overlaps)) ** 0.5
    sigma = (m - peri_ov) / sd if sd > 0 else float("inf")
    out(f"  NULL: random hub subsample of {len(peri)} inscriptions vs "
        f"rest-of-hub ({iterations} iters): overlap {m:.1f}% +/- {sd:.1f}%")
    out(f"  Peripheral overlap sits {sigma:.1f} sigma BELOW the null.")
    if sigma >= 3:
        out("  VERDICT: TEMPLATE DIVERGENCE is real (>=3 sigma). "
            "Periphery runs a distinct template inventory.")
    else:
        out("  VERDICT: divergence NOT established at 3 sigma.")
    return peri_ov, m, sd, sigma

# -------------------------------------------------------------------------

def main():
    path = resolve_data_path(sys.argv[1] if len(sys.argv) > 1 else None)
    rng = random.Random(CONFIG["seed"])
    hr("#")
    out("KARP MDP :: SIZE-MATCHED ENTROPY AUDIT BATTERY :: Glass Box (EA1-EA6)")
    out("Applies methodology node kg_mr5wodo5_564af7b8 retroactively to Paper V")
    hr("#")
    con = load(path)
    inscriptions, meta = build_corpus(con)
    it = CONFIG["iterations"]

    all_seqs = list(inscriptions.values())
    monsters = [s for s in all_seqs if len(s) > 10]
    dockets = [s for s in all_seqs if 3 <= len(s) <= 5]
    long7 = [s for s in all_seqs if len(s) >= 7]

    hubs = set(CONFIG["hub_sites"])
    peris = set(CONFIG["peripheral_sites"])
    hub = [s for sid, s in inscriptions.items()
           if meta[sid]["site"] in hubs]
    peri = [s for sid, s in inscriptions.items()
            if meta[sid]["site"] in peris]

    steatite = [s for sid, s in inscriptions.items()
                if meta[sid]["material"] == "Steatite"]
    clay = [s for sid, s in inscriptions.items()
            if meta[sid]["material"] == "Clay"]

    results = {}
    results["EA1_IF60"] = size_matched_compare(
        "EA1 / IF60", dockets, "Dockets (3-5)", monsters, "Monsters (>10)",
        it, rng)
    results["EA2_IF55"] = size_matched_compare(
        "EA2 / IF55", dockets, "Dockets (3-5)", long7, "Long (>=7)",
        it, rng)
    results["EA3_IF66"] = size_matched_compare(
        "EA3 / IF66", hub, "Hub (Mdaro+Harappa)", peri, "Peripheral",
        it, rng)
    ea4 = ea4_fourgram_null(hub, peri, CONFIG["ngram_null_iterations"], rng)
    results["EA5_WF5"] = size_matched_compare(
        "EA5 / WF5", steatite, "Steatite", clay, "Clay", it, rng)

    hr("-")
    out("[EA6] Individual peripheral sites vs size-matched Hub")
    out(f"  (raw per-site H2 values from IF66/IF73 are uninterpretable "
        f"without this correction)")
    for site in CONFIG["peripheral_sites"]:
        grp = [s for sid, s in inscriptions.items()
               if meta[sid]["site"] == site]
        if len(grp) < CONFIG["min_site_inscriptions"]:
            out(f"  {site:>16}: n={len(grp)} -- below threshold, skipped")
            continue
        gb = bigrams_of(grp)
        raw = h2_from_bigrams(gb)
        hs = []
        for _ in range(it):
            samp = subsample_to_bigrams(hub, len(gb), rng)
            hs.append(h2_from_bigrams(bigrams_of(samp)))
        m = sum(hs) / len(hs)
        sd = (sum((x - m) ** 2 for x in hs) / len(hs)) ** 0.5
        sigma = (raw - m) / sd if sd > 0 else float("inf")
        flag = "SURVIVES" if abs(sigma) >= 3 else (
            "weak" if abs(sigma) >= 2 else "artefact-range")
        out(f"  {site:>16}: n={len(grp):>3} insc / {len(gb):>4} bigrams | "
            f"raw H2 {raw:.3f} vs matched-hub {m:.3f}+/-{sd:.3f} | "
            f"{sigma:+.1f} sigma [{flag}]")

    hr("#")
    out("RUN COMPLETE -- Size-Matched Entropy Audit EA1-EA6.")
    out("RULE: only size-matched deltas from this report are admissible in")
    out("Paper V. Raw H2 deltas between unequal groups must be replaced.")
    hr("#")
    with open(CONFIG["report_path"], "w", encoding="utf-8") as f:
        f.write("\n".join(TEE))
    print(f"\nReport written to {CONFIG['report_path']}")

if __name__ == "__main__":
    main()
