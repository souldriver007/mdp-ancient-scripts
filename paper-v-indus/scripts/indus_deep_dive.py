#!/usr/bin/env python3
"""
indus_deep_dive.py
==================
KARP MDP — Indus Deep Dive (Wonder Session 2, Paper V)
Author: Adrian Sharman / SoulDriver Research
Methodology: Glass Box — every finding prints its raw supporting data.
Zero third-party dependencies — Python 3.8+ stdlib only.

TARGETS
  1. Co-Signatures        — objects bearing 2+ animal icons (Partnership Graph).
                            NOTE: the OKR/ICIT schema has no impression-level
                            relation; explicit composites (e.g. 'Gavi+Bult')
                            plus ICIT categorical codes (Mult, Comp, CompBull,
                            Scene, T-A-T) are the proxies.
  2. Material Metrology   — stroke-sign (G1-G10) usage on Steatite vs Faience
                            vs Copper, with a 1,000-shuffle permutation test.
  3. Allograph Deep-Dive  — glyph_similarity pairs: does the variant mark
                            shift the Primary Site or Primary Animal?
  4. The Monsters         — inscriptions with length > 10, deconstructed
                            against animal-locked bigrams from the short corpus.

USAGE
  python indus_deep_dive.py [path\\to\\indus.db]
  Default search order: data\\indus.db, Karp_Indus_Graph\\data\\indus.db, indus.db
  Output: console (Glass Box) + indus_deep_dive_report.txt
"""

import sqlite3
import sys
import os
import math
import random
import re
from collections import defaultdict, Counter

CONFIG = {
    "report_path": "indus_deep_dive_report.txt",
    "mc_iterations": 1000,
    "mc_seed": 42,
    "stroke_glyph_ids": set(range(1, 11)),      # G1..G10
    "monster_min_len": 11,                      # 'length > 10'
    "short_max_len": 10,                        # short corpus for lock training
    "lock_min_ratio": 3.0,                      # bigram->animal lock threshold
    "lock_min_count": 3,
}

TEE = []


def out(line=""):
    print(line)
    TEE.append(str(line))


def hr(char="=", width=78):
    out(char * width)


# ---------------------------------------------------------------------------
# LOAD
# ---------------------------------------------------------------------------
DEFAULT_DATA_PATHS = [
    os.path.join("data", "indus.db"),
    os.path.join("Karp_Indus_Graph", "data", "indus.db"),
    "indus.db",
]


def resolve_data_path(cli_arg):
    candidates = [cli_arg] if cli_arg else DEFAULT_DATA_PATHS
    for p in candidates:
        if p and os.path.exists(p):
            return p
    sys.exit("FATAL: indus.db not found. Tried: "
             + ", ".join(str(c) for c in candidates))


def load(path):
    src = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    con = sqlite3.connect(":memory:")
    src.backup(con)
    src.close()
    out(f"[load] {path} opened read-only, copied to memory "
        f"({os.path.getsize(path):,} bytes)")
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
    """inscriptions {sid:[G..]}, meta {sid:{site,material,animal,raw,otype}}."""
    seqs = defaultdict(list)
    for sid, idx, gid in con.execute(
            "SELECT seal_id, idx, glyph_id FROM glyph_sequence"):
        seqs[sid].append((idx, f"G{gid}"))
    inscriptions = {sid: [g for _, g in sorted(v)] for sid, v in seqs.items()}

    otype = {}
    for sid, q in con.execute(
            "SELECT f.seal_id, ft.quality FROM iconography_feature f "
            "JOIN feature ft ON ft.quality_id = f.quality_id"):
        otype[sid] = q

    meta = {}
    # Base: seal table (site/material) LEFT JOIN iconography (animal)
    for sid, site, mat, animal, raw in con.execute(
            "SELECT s.seal_id, s.site_name, s.material, i.animal, i.raw_animal "
            "FROM seal s LEFT JOIN iconography i ON i.seal_id = s.seal_id"):
        meta[sid] = {
            "site": (site or "Unknown").strip() or "Unknown",
            "material": norm_material(mat),
            "animal": (animal or "None").strip() or "None",
            "raw_animal": (raw or "").strip(),
            "otype": otype.get(sid, "?"),
        }
    # Orphans: objects in iconography and/or glyph_sequence with no seal row
    # (real feature of the OKR/ICIT export — 297 iconography orphans,
    # 514 inscribed orphans). Keep them with Unknown site/material.
    for sid, animal, raw in con.execute(
            "SELECT seal_id, animal, raw_animal FROM iconography "
            "WHERE seal_id NOT IN (SELECT seal_id FROM seal)"):
        meta[sid] = {
            "site": "Unknown", "material": "Other/Unknown",
            "animal": (animal or "None").strip() or "None",
            "raw_animal": (raw or "").strip(),
            "otype": otype.get(sid, "?"),
        }
    for sid in list(inscriptions):
        if sid not in meta:
            meta[sid] = {"site": "Unknown", "material": "Other/Unknown",
                         "animal": "None", "raw_animal": "",
                         "otype": otype.get(sid, "?")}
    out(f"[corpus] {len(meta):,} objects, {len(inscriptions):,} inscribed, "
        f"{sum(len(s) for s in inscriptions.values()):,} sign tokens "
        f"(incl. orphans without seal-table rows)")
    return inscriptions, meta


def glyph_num(g):
    m = re.search(r"(\d+)", g)
    return int(m.group(1)) if m else -1


# ---------------------------------------------------------------------------
# TARGET 1 — CO-SIGNATURES (PARTNERSHIP GRAPH)
# ---------------------------------------------------------------------------
def target1(con, inscriptions, meta):
    hr()
    out("TARGET 1 :: CO-SIGNATURES — THE PARTNERSHIP GRAPH")
    hr()
    out("Schema note (Glass Box): OKR/ICIT stores ONE iconography row per\n"
        "object — no impression-level 'seal X stamped object Y' relation.\n"
        "Two proxies used:\n"
        "  (a) explicit composite raw_animal values (separators + / & ,)\n"
        "  (b) ICIT categorical codes: Mult (multiple animals), Comp\n"
        "      (composite creature), CompBull, Scene, T-A-T.\n")

    sep = re.compile(r"[+/&,]")
    explicit, categorical = [], []
    cat_codes = ("Mult", "Comp", "CompBull", "Scene", "T-A-T")
    for sid, m in sorted(meta.items()):
        raw = m["raw_animal"]
        if not raw:
            continue
        if sep.search(raw):
            parts = [p.strip() for p in sep.split(raw) if p.strip()]
            if len(parts) >= 2:
                explicit.append((sid, parts, m))
                continue
        base = raw.split(":")[0]
        if base in cat_codes:
            categorical.append((sid, base, m))

    out(f"(a) Explicit multi-animal objects (named partners): {len(explicit)}")
    edges = Counter()
    for sid, parts, m in explicit:
        for i in range(len(parts)):
            for j in range(i + 1, len(parts)):
                edges[tuple(sorted((parts[i], parts[j])))] += 1
        seq = "->".join(inscriptions.get(sid, [])) or "(uninscribed)"
        out(f"  {sid:>5} | {'+'.join(parts):<18} | {m['site']:<14} | "
            f"{m['material']:<10} | {m['otype']:<8} | {seq}")
    if edges:
        out("  PARTNERSHIP EDGES (animal pair : co-occurrences):")
        for (a, b), c in edges.most_common():
            out(f"    {a} <-> {b} : {c}")

    out(f"\n(b) Categorical multi-animal / composite objects: "
        f"{len(categorical)}")
    by_code = Counter(c for _, c, _ in categorical)
    for code, n in by_code.most_common():
        out(f"  {code:<10}: {n}")

    out(f"\n[GLASS BOX] All categorical objects "
        f"(seal_id | code | site | material | object type | inscription):")
    for sid, code, m in categorical:
        seq = "->".join(inscriptions.get(sid, [])) or "(uninscribed)"
        out(f"  {sid:>5} | {code:<9} | {m['site']:<14} | {m['material']:<10} "
            f"| {m['otype']:<8} | {seq}")

    # Sign enrichment: do multi-animal objects carry a distinctive vocabulary?
    multi_ids = {sid for sid, _, _ in explicit} | \
                {sid for sid, c, _ in categorical if c == "Mult"}
    multi_signs = Counter()
    base_signs = Counter()
    for sid, seq in inscriptions.items():
        (multi_signs if sid in multi_ids else base_signs).update(seq)
    mt, bt = sum(multi_signs.values()), sum(base_signs.values())
    out(f"\nVOCABULARY TEST — signs enriched on multi-animal objects "
        f"({mt} tokens) vs rest of corpus ({bt} tokens), min 3 occurrences:")
    rows = []
    for g, c in multi_signs.items():
        if c < 3:
            continue
        exp = bt and (base_signs[g] / bt) * mt
        ratio = c / exp if exp else float("inf")
        rows.append((ratio, g, c, base_signs[g]))
    for ratio, g, c, bc in sorted(rows, reverse=True)[:15]:
        out(f"  {g:<7} multi={c:<4} corpus={bc:<5} enrichment={ratio:5.1f}x")
    if not rows:
        out("  (no signs reach the 3-occurrence threshold)")
    return explicit, categorical


# ---------------------------------------------------------------------------
# TARGET 2 — MATERIAL METROLOGY (STROKES BY MATERIAL)
# ---------------------------------------------------------------------------
def target2(inscriptions, meta):
    hr()
    out("TARGET 2 :: MATERIAL METROLOGY — STROKE NUMERALS BY MATERIAL")
    hr()
    strokes = CONFIG["stroke_glyph_ids"]
    mats = ("Steatite", "Faience", "Copper")
    rng = random.Random(CONFIG["mc_seed"])

    per_mat_tokens = {m: 0 for m in mats}
    per_mat_strokes = {m: Counter() for m in mats}
    seal_rows = []                        # (material, n_tokens, n_strokes)
    for sid, seq in inscriptions.items():
        m = meta[sid]["material"]
        if m not in mats:
            continue
        n_str = sum(1 for g in seq if glyph_num(g) in strokes)
        per_mat_tokens[m] += len(seq)
        for g in seq:
            if glyph_num(g) in strokes:
                per_mat_strokes[m][g] += 1
        seal_rows.append((m, len(seq), n_str))

    out(f"\n{'MATERIAL':<10}{'OBJECTS':>8}{'TOKENS':>8}{'STROKES':>9}"
        f"{'STROKE %':>10}")
    obs_rate = {}
    for m in mats:
        n_obj = sum(1 for r in seal_rows if r[0] == m)
        tot = per_mat_tokens[m]
        st = sum(per_mat_strokes[m].values())
        obs_rate[m] = st / tot if tot else 0.0
        out(f"{m:<10}{n_obj:>8}{tot:>8}{st:>9}{100*obs_rate[m]:>9.2f}%")

    # Permutation test: shuffle material labels across objects
    out(f"\nPermutation test (N={CONFIG['mc_iterations']}, "
        f"seed={CONFIG['mc_seed']}): shuffle material labels across objects,\n"
        f"recompute pairwise |stroke-rate difference|.")
    labels = [r[0] for r in seal_rows]
    counts = [(r[1], r[2]) for r in seal_rows]

    def rates(lbls):
        tok = Counter()
        st = Counter()
        for l, (t, s) in zip(lbls, counts):
            tok[l] += t
            st[l] += s
        return {m: (st[m] / tok[m] if tok[m] else 0.0) for m in mats}

    pairs = [("Steatite", "Faience"), ("Steatite", "Copper"),
             ("Faience", "Copper")]
    obs_diff = {p: abs(obs_rate[p[0]] - obs_rate[p[1]]) for p in pairs}
    ge = {p: 0 for p in pairs}
    for _ in range(CONFIG["mc_iterations"]):
        rng.shuffle(labels)
        r = rates(labels)
        for p in pairs:
            if abs(r[p[0]] - r[p[1]]) >= obs_diff[p]:
                ge[p] += 1
    for p in pairs:
        pv = (ge[p] + 1) / (CONFIG["mc_iterations"] + 1)
        out(f"  {p[0]} vs {p[1]}: |diff|={100*obs_diff[p]:.2f}pp  "
            f"p={pv:.4f} ({'SIGNIFICANT' if pv < 0.05 else 'ns'})")

    out(f"\n[GLASS BOX] Which numerals — stroke-sign distribution "
        f"(share of that material's stroke tokens):")
    all_strokes = sorted({g for m in mats for g in per_mat_strokes[m]},
                         key=glyph_num)
    header = f"{'SIGN':<7}" + "".join(f"{m:>12}" for m in mats)
    out(header)
    for g in all_strokes:
        row = f"{g:<7}"
        for m in mats:
            tot = sum(per_mat_strokes[m].values())
            c = per_mat_strokes[m][g]
            row += f"{c:>5} ({100*c/tot:4.1f}%)" if tot else f"{'-':>12}"
        out(row)
    return obs_rate


# ---------------------------------------------------------------------------
# TARGET 3 — ALLOGRAPH DEEP-DIVE
# ---------------------------------------------------------------------------
def target3(con, inscriptions, meta):
    hr()
    out("TARGET 3 :: ALLOGRAPH DEEP-DIVE — DO VARIANT MARKS CHANGE MEANING?")
    hr()
    out("Source: glyph_similarity table (visually similar sign pairs,\n"
        "typically base sign vs tick/dot-modified variants).\n")

    # usage profile per glyph
    usage_site = defaultdict(Counter)
    usage_animal = defaultdict(Counter)
    usage_n = Counter()
    for sid, seq in inscriptions.items():
        m = meta[sid]
        for g in seq:
            usage_site[g][m["site"]] += 1
            usage_animal[g][m["animal"]] += 1
            usage_n[g] += 1

    pairs = list(con.execute(
        "SELECT glyph_id_1, glyph_id_2 FROM glyph_similarity"))
    out(f"Similar-sign pairs in table: {len(pairs)}")

    def primary(counter):
        if not counter:
            return ("-", 0, 0)
        top, c = counter.most_common(1)[0]
        return (top, c, sum(counter.values()))

    shift_site, shift_animal, attested = 0, 0, 0
    out(f"\n[GLASS BOX] Pair table (sign: N | primary site | primary animal):")
    for g1, g2 in pairs:
        a, b = f"G{g1}", f"G{g2}"
        if usage_n[a] == 0 or usage_n[b] == 0:
            continue
        attested += 1
        ps_a, ps_b = primary(usage_site[a]), primary(usage_site[b])
        pa_a, pa_b = primary(usage_animal[a]), primary(usage_animal[b])
        site_flip = ps_a[0] != ps_b[0]
        animal_flip = pa_a[0] != pa_b[0]
        shift_site += site_flip
        shift_animal += animal_flip
        flags = []
        if site_flip:
            flags.append("SITE-SHIFT")
        if animal_flip:
            flags.append("ANIMAL-SHIFT")
        flag_s = " <== " + ",".join(flags) if flags else ""
        out(f"  {a:<6} N={usage_n[a]:<4} {ps_a[0]:<14} {pa_a[0]:<12} | "
            f"{b:<6} N={usage_n[b]:<4} {ps_b[0]:<14} {pa_b[0]:<12}{flag_s}")

    out(f"\nSUMMARY: {attested} pairs attested in inscriptions; "
        f"{shift_site} shift Primary Site ({100*shift_site/max(1,attested):.0f}%), "
        f"{shift_animal} shift Primary Animal "
        f"({100*shift_animal/max(1,attested):.0f}%).")
    out("Interpretation guard: low-N signs flip easily by chance — treat\n"
        "flips with N<5 on either side as anecdotal, not evidential.")
    return attested, shift_site, shift_animal


# ---------------------------------------------------------------------------
# TARGET 4 — THE MONSTERS (LENGTH > 10)
# ---------------------------------------------------------------------------
def target4(inscriptions, meta):
    hr()
    out("TARGET 4 :: THE MONSTERS — LONG INSCRIPTIONS AS COMPOSITE RECORDS")
    hr()
    L = CONFIG["monster_min_len"]
    S = CONFIG["short_max_len"]

    # 1. Train animal-locked bigrams on the SHORT corpus only
    animal_tokens = Counter()
    bigram_animal = defaultdict(Counter)
    bigram_total = Counter()
    for sid, seq in inscriptions.items():
        if len(seq) > S:
            continue
        a = meta[sid]["animal"]
        animal_tokens[a] += 1
        for i in range(len(seq) - 1):
            bg = (seq[i], seq[i + 1])
            bigram_animal[bg][a] += 1
            bigram_total[bg] += 1

    total_objs = sum(animal_tokens.values())
    locks = {}
    for bg, animals in bigram_animal.items():
        top, c = animals.most_common(1)[0]
        if top in ("None", "Unknown") or c < CONFIG["lock_min_count"]:
            continue
        expected = bigram_total[bg] * animal_tokens[top] / total_objs
        ratio = c / expected if expected else 0
        if ratio >= CONFIG["lock_min_ratio"]:
            locks[bg] = (top, c, ratio)
    out(f"Lock training corpus: inscriptions with length <= {S}. "
        f"Animal-locked bigrams found: {len(locks)} "
        f"(count >= {CONFIG['lock_min_count']}, "
        f"enrichment >= {CONFIG['lock_min_ratio']}x).")

    # 2. Deconstruct the monsters
    monsters = {sid: seq for sid, seq in inscriptions.items() if len(seq) >= L}
    out(f"Monster inscriptions (length > {L-1}): {len(monsters)}\n")

    composite = 0
    out("[GLASS BOX] Monster deconstruction:")
    for sid, seq in sorted(monsters.items(), key=lambda kv: -len(kv[1])):
        m = meta[sid]
        hits = defaultdict(list)
        for i in range(len(seq) - 1):
            bg = (seq[i], seq[i + 1])
            if bg in locks:
                hits[locks[bg][0]].append(f"{bg[0]}-{bg[1]}@{i}")
        n_depts = len(hits)
        composite += (n_depts >= 2)
        tag = (f"COMPOSITE ({n_depts} departments)" if n_depts >= 2
               else f"single-domain ({n_depts})" if n_depts == 1
               else "no locked bigrams")
        out(f"\n  seal {sid} | len={len(seq)} | {m['site']} | {m['material']} "
            f"| icon={m['animal']} | {m['otype']}  ==> {tag}")
        out(f"    {'->'.join(seq)}")
        for animal, bgs in sorted(hits.items(), key=lambda kv: -len(kv[1])):
            out(f"    locked to {animal:<12}: {', '.join(bgs)}")

    out(f"\nSUMMARY: {composite}/{len(monsters)} monsters contain bigrams "
        f"locked to 2+ different animals — candidate multi-department\n"
        f"composite records (cf. IF34 modular inscriptions, khipu F26 "
        f"summation ledgers).")
    return monsters, locks, composite


# ---------------------------------------------------------------------------
# MAIN
# ---------------------------------------------------------------------------
def main():
    path = resolve_data_path(sys.argv[1] if len(sys.argv) > 1 else None)
    hr("#")
    out("KARP MDP :: INDUS DEEP DIVE :: Glass Box run")
    out(f"Source: {path}   MC iterations: {CONFIG['mc_iterations']}   "
        f"seed: {CONFIG['mc_seed']}")
    hr("#")

    con = load(path)
    inscriptions, meta = build_corpus(con)

    target1(con, inscriptions, meta)
    target2(inscriptions, meta)
    target3(con, inscriptions, meta)
    target4(inscriptions, meta)

    hr("#")
    out("RUN COMPLETE — Wonder Session 2 deep-dive targets T1-T4.")
    hr("#")

    with open(CONFIG["report_path"], "w", encoding="utf-8") as f:
        f.write("\n".join(TEE))
    print(f"\nReport written to {CONFIG['report_path']}")


if __name__ == "__main__":
    main()
