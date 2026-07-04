#!/usr/bin/env python3
"""
indus_oligarchy.py
==================
KARP MDP — Indus Oligarchy Battery (Wonder Session 2, Paper V)
Author: Adrian Sharman / SoulDriver Research
Methodology: Glass Box. Stdlib only. Runs read-only on indus.db.

TARGETS
  IF55  Entropy Kill-Shot — Conditional entropy H2 (bigram predictability)
        for the full corpus. Compare to known-language H2 benchmarks.
        Is the Indus script "too formulaic to be speech"?
  IF56  Merchant Duplicates — Group IF47 duplicate masters by site.
        Are there site-specific "administrative clusters" (corporate houses)?
  IF57  Standard Units — Cross-site sign sequences appearing at the most
        sites regardless of material. The "universal constants" of the
        administrative system.
  IF58  Batch Ratios — Mathematical ratios between copper batch sizes.
        Is there a consistent denominator (e.g., 2:1, 3:1)?

NOTE: Ghost Departments (Gemini's IF55) already completed as IF53 in
      the Batch & Monster Battery. Results: G711 26.0x, G777 13.0x,
      G472 10.8x (all exclusive to icon-less objects).

USAGE
  python indus_oligarchy.py [path\\to\\indus.db]
  Output: console + indus_oligarchy_report.txt
"""

import sqlite3
import sys
import os
import math
from collections import defaultdict, Counter

CONFIG = {
    "report_path": "indus_oligarchy_report.txt",
    "stroke_signs": {f"G{i}" for i in range(1, 11)},
}

TEE = []


def out(line=""):
    print(line)
    TEE.append(str(line))


def hr(char="=", width=78):
    out(char * width)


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
             + ", ".join(map(str, candidates)))


def load(path):
    src = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    con = sqlite3.connect(":memory:")
    src.backup(con)
    src.close()
    out(f"[load] SQLite database opened read-only and copied to memory "
        f"— {os.path.getsize(path):,} bytes")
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
        seqs[sid].append((idx, f"G{gid}"))
    inscriptions = {sid: [g for _, g in sorted(v)] for sid, v in seqs.items()}
    icon_map = {}
    for sid, animal in con.execute(
            "SELECT seal_id, animal FROM iconography"):
        icon_map[sid] = (animal or "None").strip() or "None"
    meta = {}
    for sid, site, mat in con.execute(
            "SELECT seal_id, site_name, material FROM seal"):
        meta[sid] = {
            "site": (site or "Unknown").strip() or "Unknown",
            "material": norm_material(mat),
            "animal": icon_map.get(sid, "NO_ICON"),
            "has_icon": sid in icon_map,
        }
    for sid in list(inscriptions):
        if sid not in meta:
            meta[sid] = {
                "site": "Unknown",
                "material": "Other/Unknown",
                "animal": icon_map.get(sid, "NO_ICON"),
                "has_icon": sid in icon_map,
            }
    out(f"[corpus] {len(meta):,} objects, {len(inscriptions):,} inscribed, "
        f"{sum(len(s) for s in inscriptions.values()):,} tokens")
    return inscriptions, meta


def if55(inscriptions, meta):
    hr()
    out("IF55 :: ENTROPY KILL-SHOT — CONDITIONAL ENTROPY H2")
    hr()
    out("Question: How predictable is the next sign given the current sign?")
    out("Low H2 = formulaic/administrative. High H2 = flexible/linguistic.")
    out("Compare to known-language benchmarks.\n")
    unigram_counts = Counter()
    bigram_counts = Counter()
    for sid, seq in inscriptions.items():
        for g in seq:
            unigram_counts[g] += 1
        for i in range(len(seq) - 1):
            bigram_counts[(seq[i], seq[i + 1])] += 1
    total_unigrams = sum(unigram_counts.values())
    total_bigrams = sum(bigram_counts.values())
    vocab_size = len(unigram_counts)
    out(f"Vocabulary size: {vocab_size} unique signs")
    out(f"Total unigram tokens: {total_unigrams:,}")
    out(f"Total bigram tokens: {total_bigrams:,}")
    out(f"Unique bigrams attested: {len(bigram_counts):,}")
    out(f"Maximum possible bigrams: {vocab_size**2:,}")
    out(f"Bigram coverage: {len(bigram_counts) / (vocab_size**2) * 100:.2f}%")
    h1 = 0.0
    for g, c in unigram_counts.items():
        p = c / total_unigrams
        h1 -= p * math.log2(p)
    first_counts = Counter()
    for (a, b), c in bigram_counts.items():
        first_counts[a] += c
    h2 = 0.0
    for (a, b), c in bigram_counts.items():
        p_joint = c / total_bigrams
        p_cond = c / first_counts[a]
        h2 -= p_joint * math.log2(p_cond)
    h_max = math.log2(vocab_size) if vocab_size > 0 else 0
    redundancy = 1.0 - (h2 / h_max) if h_max > 0 else 0
    out(f"\n[RESULTS]")
    out(f"  H1 (unigram entropy):      {h1:.3f} bits")
    out(f"  H2 (conditional entropy):  {h2:.3f} bits")
    out(f"  H_max (log2 vocab):        {h_max:.3f} bits")
    out(f"  H2/H1 ratio:               {h2/h1:.3f}")
    out(f"  Redundancy (1 - H2/Hmax):  {redundancy:.3f}")
    out(f"\n[BENCHMARKS] Known-system conditional entropies (bits):")
    out(f"  English text:           ~3.0-3.5 (H2)")
    out(f"  Sumerian cuneiform:     ~3.5-4.5 (administrative)")
    out(f"  DNA (4-letter):         ~1.9 (highly constrained)")
    out(f"  Random (equiprobable):  {h_max:.1f} (for {vocab_size} symbols)")
    out(f"  Indus corpus:           {h2:.3f}")
    if h2 < 3.0:
        out(f"\n  ==> Indus H2 ({h2:.3f}) is BELOW natural-language range.")
        out(f"  The script is more constrained/formulaic than speech.")
        verdict = "BELOW_LANGUAGE"
    elif h2 < 4.5:
        out(f"\n  ==> Indus H2 ({h2:.3f}) falls in the administrative-text "
            f"range (Sumerian cuneiform-like).")
        verdict = "ADMIN_RANGE"
    else:
        out(f"\n  ==> Indus H2 ({h2:.3f}) is in the natural-language range.")
        verdict = "LANGUAGE_RANGE"
    out(f"\n[GLASS BOX] Top 15 most predictable bigrams (P(y|x) closest to 1):")
    out(f"  {'Bigram':>20}  {'P(y|x)':>8}  {'Count':>6}  {'x_total':>8}")
    predictable = []
    for (a, b), c in bigram_counts.items():
        p = c / first_counts[a]
        if first_counts[a] >= 5:
            predictable.append((a, b, p, c, first_counts[a]))
    predictable.sort(key=lambda x: -x[2])
    for a, b, p, c, xt in predictable[:15]:
        out(f"  {a + '->' + b:>20}  {p:>8.3f}  {c:>6}  {xt:>8}")
    out(f"\n[LENGTH STRATIFICATION]")
    for min_l, max_l, label in [(2, 3, "short (2-3)"),
                                 (4, 6, "medium (4-6)"),
                                 (7, 99, "long (7+)")]:
        sub_uni = Counter()
        sub_bi = Counter()
        n_insc = 0
        for sid, seq in inscriptions.items():
            if min_l <= len(seq) <= max_l:
                n_insc += 1
                for g in seq:
                    sub_uni[g] += 1
                for i in range(len(seq) - 1):
                    sub_bi[(seq[i], seq[i + 1])] += 1
        if not sub_bi:
            continue
        sub_first = Counter()
        for (a, b), c in sub_bi.items():
            sub_first[a] += c
        sub_total_bi = sum(sub_bi.values())
        sub_h2 = 0.0
        for (a, b), c in sub_bi.items():
            p_joint = c / sub_total_bi
            p_cond = c / sub_first[a]
            sub_h2 -= p_joint * math.log2(p_cond)
        out(f"  {label:>16}: H2={sub_h2:.3f} bits "
            f"(n={n_insc} inscriptions, {sub_total_bi} bigrams)")
    out(f"\nVERDICT: {verdict}")
    return h1, h2, h_max, verdict


def if56(inscriptions, meta):
    hr()
    out("IF56 :: MERCHANT DUPLICATES — ADMINISTRATIVE CLUSTERS BY SITE")
    hr()
    out("Question: Do IF47 duplicate masters cluster at specific sites,")
    out("suggesting 'corporate houses' or administrative offices?\n")
    groups = defaultdict(list)
    for sid, seq in inscriptions.items():
        m = meta.get(sid)
        if not m or m["animal"] in ("NO_ICON",) or len(seq) < 2:
            continue
        groups[(tuple(seq), m["animal"])].append(sid)
    dups = {k: v for k, v in groups.items() if len(v) >= 2}
    total_masters = len(dups)
    total_objects = sum(len(v) for v in dups.values())
    out(f"Duplicate masters (IF47): {total_masters}")
    out(f"Total duplicate objects: {total_objects}")
    site_profiles = Counter()
    single_site_masters = defaultdict(list)
    multi_site_masters = []
    for (seq, animal), sids in dups.items():
        sites = Counter(meta[sid]["site"] for sid in sids if sid in meta)
        if len(sites) == 1:
            site = list(sites.keys())[0]
            site_profiles["single-site"] += 1
            single_site_masters[site].append((seq, animal, sids, len(sids)))
        else:
            site_profiles["multi-site"] += 1
            multi_site_masters.append((seq, animal, sids, sites))
    out(f"\nSingle-site masters: {site_profiles['single-site']}")
    out(f"Multi-site masters:  {site_profiles['multi-site']}")
    out(f"\n[SITE CLUSTERS] Duplicate masters per site (single-site only):")
    site_totals = {}
    for site in sorted(single_site_masters.keys(),
                       key=lambda s: -len(single_site_masters[s])):
        masters = single_site_masters[site]
        n_obj = sum(m[3] for m in masters)
        site_totals[site] = (len(masters), n_obj)
        out(f"  {site:>16}: {len(masters)} masters, {n_obj} objects")
    out(f"\n[MATERIAL PROFILE] Material of duplicate objects by top site:")
    for site in list(single_site_masters.keys())[:3]:
        mat_count = Counter()
        for seq, animal, sids, n in single_site_masters[site]:
            for sid in sids:
                if sid in meta:
                    mat_count[meta[sid]["material"]] += 1
        out(f"  {site}: {dict(mat_count.most_common())}")
    out(f"\n[ANIMAL PROFILE] Animal of duplicate objects by top site:")
    for site in list(single_site_masters.keys())[:3]:
        animal_count = Counter()
        for seq, animal, sids, n in single_site_masters[site]:
            animal_count[animal] += n
        out(f"  {site}: {dict(animal_count.most_common())}")
    out(f"\n[GLASS BOX] Largest single-site duplicate batches:")
    all_batches = []
    for site, masters in single_site_masters.items():
        for seq, animal, sids, n in masters:
            all_batches.append((site, seq, animal, n, sids))
    all_batches.sort(key=lambda x: -x[3])
    for site, seq, animal, n, sids in all_batches[:15]:
        mats = Counter(meta[sid]["material"] for sid in sids if sid in meta)
        mat_str = "/".join(f"{m}x{c}" for m, c in mats.most_common())
        out(f"  x{n:>2} | {site:>14} | {animal:>14} | {mat_str:>20} "
            f"| {'->'.join(seq)}")
    if multi_site_masters:
        out(f"\n[CROSS-SITE] Multi-site duplicate masters:")
        for seq, animal, sids, sites in sorted(multi_site_masters,
                                                key=lambda x: -len(x[2])):
            site_str = ", ".join(f"{s}x{c}" for s, c in sites.most_common())
            out(f"  x{len(sids):>2} | {animal:>14} | {site_str} "
                f"| {'->'.join(seq)}")
    if site_totals:
        top_site = max(site_totals.items(), key=lambda x: x[1][1])
        total_single = sum(v[1] for v in site_totals.values())
        out(f"\n[CONCENTRATION]")
        out(f"  Top site: {top_site[0]} with {top_site[1][1]} objects "
            f"({top_site[1][1]/total_single*100:.1f}% of single-site "
            f"duplicate objects)")
    out(f"\nSUMMARY: Duplicate production clusters identified by site.")
    return single_site_masters, multi_site_masters


def if57(inscriptions, meta):
    hr()
    out("IF57 :: STANDARD UNITS — UNIVERSAL CONSTANTS ACROSS SITES")
    hr()
    out("Question: Which sign sequences appear at the most sites,")
    out("regardless of material? These are the 'imperial standard forms'")
    out("— the administrative constants of the civilisation.\n")
    bigram_sites = defaultdict(lambda: defaultdict(int))
    trigram_sites = defaultdict(lambda: defaultdict(int))
    for sid, seq in inscriptions.items():
        site = meta.get(sid, {}).get("site", "Unknown")
        for i in range(len(seq) - 1):
            bg = (seq[i], seq[i + 1])
            bigram_sites[bg][site] += 1
        for i in range(len(seq) - 2):
            tg = (seq[i], seq[i + 1], seq[i + 2])
            trigram_sites[tg][site] += 1
    bigram_spread = [(bg, len(sites), sum(sites.values()), sites)
                     for bg, sites in bigram_sites.items()]
    trigram_spread = [(tg, len(sites), sum(sites.values()), sites)
                      for tg, sites in trigram_sites.items()]
    bigram_spread.sort(key=lambda x: (-x[1], -x[2]))
    trigram_spread.sort(key=lambda x: (-x[1], -x[2]))
    out(f"[BIGRAMS] Top 20 by site spread:")
    out(f"  {'Bigram':>20}  {'Sites':>5}  {'Total':>6}  Site distribution")
    for bg, n_sites, total, sites in bigram_spread[:20]:
        bg_str = "->".join(bg)
        site_str = ", ".join(f"{s}:{c}" for s, c in
                             sorted(sites.items(), key=lambda x: -x[1])[:5])
        out(f"  {bg_str:>20}  {n_sites:>5}  {total:>6}  {site_str}")
    out(f"\n[TRIGRAMS] Top 20 by site spread:")
    out(f"  {'Trigram':>30}  {'Sites':>5}  {'Total':>6}  Site distribution")
    for tg, n_sites, total, sites in trigram_spread[:20]:
        tg_str = "->".join(tg)
        site_str = ", ".join(f"{s}:{c}" for s, c in
                             sorted(sites.items(), key=lambda x: -x[1])[:5])
        out(f"  {tg_str:>30}  {n_sites:>5}  {total:>6}  {site_str}")
    out(f"\n[MATERIAL INDEPENDENCE] Top 10 trigrams — material spread:")
    for tg, n_sites, total, sites in trigram_spread[:10]:
        tg_str = "->".join(tg)
        mat_count = Counter()
        for sid, seq in inscriptions.items():
            for i in range(len(seq) - 2):
                if (seq[i], seq[i + 1], seq[i + 2]) == tg:
                    mat_count[meta.get(sid, {}).get("material", "Unknown")] += 1
                    break
        mat_str = ", ".join(f"{m}:{c}" for m, c in mat_count.most_common())
        out(f"  {tg_str:>30}  sites={n_sites}  materials: {mat_str}")
    out(f"\n[UNIVERSAL CONSTANTS] Trigrams at 4+ sites:")
    universal = [(tg, n, t, s) for tg, n, t, s in trigram_spread if n >= 4]
    out(f"  Count: {len(universal)}")
    for tg, n_sites, total, sites in universal:
        out(f"    {'->'.join(tg):>30}  {n_sites} sites, {total} occurrences")
    return bigram_spread, trigram_spread


def if58(inscriptions, meta):
    hr()
    out("IF58 :: BATCH RATIOS — MATHEMATICAL STRUCTURE IN COPPER PRODUCTION")
    hr()
    out("Question: Is there a consistent mathematical ratio between copper")
    out("batch sizes? E.g., if batches come in 12, 10, 7, 4 — is there a")
    out("common denominator or scaling factor?\n")
    groups = defaultdict(list)
    for sid, seq in inscriptions.items():
        m = meta.get(sid)
        if not m or m["material"] != "Copper":
            continue
        groups[(m["animal"], tuple(seq))].append(sid)
    batches = {k: v for k, v in groups.items() if len(v) >= 2}
    out(f"Copper duplicate batches: {len(batches)}")
    sizes = sorted([len(v) for v in batches.values()], reverse=True)
    out(f"Batch sizes (descending): {sizes}")
    out(f"Size distribution: {dict(Counter(sizes).most_common())}")
    if not sizes:
        out("No batches to analyse.")
        return
    out(f"Total batch objects: {sum(sizes)}")
    out(f"Mean batch size: {sum(sizes)/len(sizes):.2f}")
    out(f"Median batch size: {sorted(sizes)[len(sizes)//2]}")
    out(f"\n[PAIRWISE RATIOS] All distinct batch sizes and their ratios:")
    unique_sizes = sorted(set(sizes), reverse=True)
    out(f"  Unique sizes: {unique_sizes}")
    ratios = []
    for i, s1 in enumerate(unique_sizes):
        for j, s2 in enumerate(unique_sizes):
            if i < j and s2 > 0:
                r = s1 / s2
                ratios.append((s1, s2, r))
                out(f"  {s1}:{s2} = {r:.2f}")
    out(f"\n[COMMON DENOMINATOR TEST]")
    from math import gcd
    from functools import reduce
    if len(unique_sizes) >= 2:
        overall_gcd = reduce(gcd, unique_sizes)
        out(f"  GCD of all batch sizes: {overall_gcd}")
        normalised = [s // overall_gcd for s in unique_sizes]
        out(f"  Normalised sizes (div {overall_gcd}): {normalised}")
    else:
        out(f"  Only one unique batch size — no ratio to compute.")
    out(f"\n[GLASS BOX] All copper duplicate batches, sorted by size:")
    batch_details = []
    for (animal, seq), sids in batches.items():
        sites = Counter(meta[sid]["site"] for sid in sids if sid in meta)
        batch_details.append((len(sids), animal, seq, sites))
    batch_details.sort(key=lambda x: -x[0])
    for n, animal, seq, sites in batch_details:
        site_str = ", ".join(f"{s}x{c}" for s, c in sites.most_common())
        out(f"  x{n:>2} | {animal:>16} | {site_str:>25} "
            f"| {'->'.join(seq)}")
    out(f"\n[ANIMAL AGGREGATION] Total copper batch objects per animal:")
    animal_totals = Counter()
    animal_batches = Counter()
    for (animal, seq), sids in batches.items():
        animal_totals[animal] += len(sids)
        animal_batches[animal] += 1
    for animal, total in animal_totals.most_common():
        out(f"  {animal:>16}: {total} objects across "
            f"{animal_batches[animal]} batches")
    if len(animal_totals) >= 2:
        out(f"\n[CROSS-ANIMAL RATIOS] Total batch objects by animal:")
        animals = animal_totals.most_common()
        for i, (a1, t1) in enumerate(animals):
            for j, (a2, t2) in enumerate(animals):
                if i < j and t2 > 0:
                    out(f"  {a1}({t1}) : {a2}({t2}) = {t1/t2:.2f}")
    out(f"\nSUMMARY: Batch ratio analysis complete.")
    return batch_details


def main():
    path = resolve_data_path(sys.argv[1] if len(sys.argv) > 1 else None)
    hr("#")
    out("KARP MDP :: INDUS OLIGARCHY BATTERY :: Glass Box (IF55-IF58)")
    hr("#")
    con = load(path)
    inscriptions, meta = build_corpus(con)
    if55(inscriptions, meta)
    if56(inscriptions, meta)
    if57(inscriptions, meta)
    if58(inscriptions, meta)
    hr("#")
    out("RUN COMPLETE — Oligarchy targets IF55-IF58.")
    out("NOTE: Ghost Departments (Gemini IF55) already resolved as IF53.")
    hr("#")
    with open(CONFIG["report_path"], "w", encoding="utf-8") as f:
        f.write("\n".join(TEE))
    print(f"\nReport written to {CONFIG['report_path']}")


if __name__ == "__main__":
    main()
