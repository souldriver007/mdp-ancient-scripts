#!/usr/bin/env python3
"""
indus_batch_monster.py
======================
KARP MDP — Indus Batch & Monster Battery (Wonder Session 2, Paper V)
Author: Adrian Sharman / SoulDriver Research
Methodology: Glass Box. Stdlib only. Runs read-only on indus.db.

TARGETS
  IF51  The Mint — copper duplicate batches differing by a single numeral
        prefix, suffix, or swap. Is the Elephant G1-prefix unique or a
        general denomination pattern?
  IF52  Tab Key in Monsters — G740 inter-occurrence distance in inscriptions
        with length > 10. Is it periodic (e.g. every 3-4 signs)?
  IF53  Ghost Departments — signs enriched > 10x on objects with NO animal
        icon. What are the identifiers of the icon-less administrative class?
  IF54  Site-Material Matrix — Average Inscription Length for each cell of
        a Material × Site matrix (Steatite/Faience/Copper × Harappa/
        Mohenjo-daro/Lothal), extended with Clay and secondary sites.

USAGE
  python indus_batch_monster.py [path\\to\\indus.db]
  Output: console + indus_batch_monster_report.txt
"""

import sqlite3
import sys
import os
import re
from collections import defaultdict, Counter
import statistics

CONFIG = {
    "report_path": "indus_batch_monster_report.txt",
    "stroke_signs": {f"G{i}" for i in range(1, 11)},
    "ghost_min_count": 3,       # min icon-less occurrences for enrichment
    "ghost_min_ratio": 10.0,    # enrichment threshold
    "monster_min_len": 10,      # inscription length threshold for "monsters"
    "primary_sites": ["Mohenjo-daro", "Harappa", "Lothal"],
    "primary_materials": ["Steatite", "Faience", "Copper"],
    "extended_sites": ["Mohenjo-daro", "Harappa", "Lothal",
                        "Kalibangan", "Chanhujo-daro", "Nausharo"],
    "extended_materials": ["Steatite", "Faience", "Copper", "Clay"],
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
    sys.exit("FATAL: indus.db not found. Tried: " + ", ".join(map(str, candidates)))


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
    """Build inscription sequences and full metadata including icon-less objects."""
    seqs = defaultdict(list)
    for sid, idx, gid in con.execute(
            "SELECT seal_id, idx, glyph_id FROM glyph_sequence"):
        seqs[sid].append((idx, f"G{gid}"))
    inscriptions = {sid: [g for _, g in sorted(v)] for sid, v in seqs.items()}

    # Icon map: seal_id -> animal (only for objects WITH iconography)
    icon_map = {}
    raw_animal_map = {}
    for sid, animal, raw in con.execute(
            "SELECT seal_id, animal, raw_animal FROM iconography"):
        icon_map[sid] = (animal or "None").strip() or "None"
        raw_animal_map[sid] = (raw or "").strip()

    # Direction info
    direction = {}
    for sid, comp, d in con.execute(
            "SELECT seal_id, complete, direction FROM inscription"):
        direction[sid] = ((d or "?").strip() or "?",
                          (comp or "?").strip())

    # Object type from iconography_feature
    otype = {}
    for sid, q in con.execute(
            "SELECT f.seal_id, ft.quality FROM iconography_feature f "
            "JOIN feature ft ON ft.quality_id = f.quality_id"):
        otype[sid] = q

    # Build meta for ALL seals (including icon-less)
    meta = {}
    for sid, site, mat in con.execute(
            "SELECT seal_id, site_name, material FROM seal"):
        animal = icon_map.get(sid, "NO_ICON")
        meta[sid] = {
            "site": (site or "Unknown").strip() or "Unknown",
            "material": norm_material(mat),
            "animal": animal,
            "raw_animal": raw_animal_map.get(sid, ""),
            "has_icon": sid in icon_map,
            "otype": otype.get(sid, "?"),
            "direction": direction.get(sid, ("?", "?"))[0],
            "complete": direction.get(sid, ("?", "?"))[1],
        }

    # Fill meta for any inscribed seal not in the seal table
    for sid in list(inscriptions):
        if sid not in meta:
            animal = icon_map.get(sid, "NO_ICON")
            meta[sid] = {
                "site": "Unknown",
                "material": "Other/Unknown",
                "animal": animal,
                "raw_animal": raw_animal_map.get(sid, ""),
                "has_icon": sid in icon_map,
                "otype": otype.get(sid, "?"),
                "direction": direction.get(sid, ("?", "?"))[0],
                "complete": direction.get(sid, ("?", "?"))[1],
            }

    n_icon = sum(1 for m in meta.values() if m["has_icon"])
    n_noicon = sum(1 for m in meta.values() if not m["has_icon"])
    out(f"[corpus] {len(meta):,} objects ({n_icon} with icon, {n_noicon} "
        f"without), {len(inscriptions):,} inscribed, "
        f"{sum(len(s) for s in inscriptions.values()):,} tokens")
    return inscriptions, meta


# ===================================================================
# IF51 — THE MINT
# ===================================================================
def if51(inscriptions, meta):
    hr()
    out("IF51 :: THE MINT — COPPER DENOMINATION PATTERNS")
    hr()
    out("Question: Beyond the known Elephant G1-prefix pair, are there")
    out("other copper batches differing by a single numeral prefix, suffix,")
    out("or swap? Is denomination a general pattern or an isolated case?\n")

    strokes = CONFIG["stroke_signs"]

    # Group copper inscriptions by (animal, sequence)
    groups = defaultdict(list)
    for sid, seq in inscriptions.items():
        m = meta.get(sid)
        if not m or m["material"] != "Copper":
            continue
        groups[(m["animal"], tuple(seq))].append(sid)

    batches = {k: v for k, v in groups.items() if len(v) >= 2}
    singletons = {k: v for k, v in groups.items() if len(v) == 1}
    out(f"Copper inscribed objects: "
        f"{sum(len(v) for v in groups.values())}")
    out(f"Distinct copper formulas: {len(groups)}")
    out(f"Duplicate batches (>=2 copies): {len(batches)} "
        f"({sum(len(v) for v in batches.values())} objects)")
    out(f"Singleton formulas: {len(singletons)}")

    batch_keys = list(batches.keys())

    # --- Test 1: numeral PREFIX ---
    out("\n[TEST 1] Numeral PREFIX — batch A = stroke + batch B")
    prefix_pairs = []
    for i, (a1, s1) in enumerate(batch_keys):
        for j, (a2, s2) in enumerate(batch_keys):
            if i >= j or a1 != a2:
                continue
            if len(s1) == len(s2) + 1 and s1[0] in strokes and s1[1:] == s2:
                prefix_pairs.append((a1, s1[0], s2, batches[(a1, s1)],
                                     batches[(a2, s2)]))
            elif len(s2) == len(s1) + 1 and s2[0] in strokes and s2[1:] == s1:
                prefix_pairs.append((a2, s2[0], s1, batches[(a2, s2)],
                                     batches[(a1, s1)]))
    out(f"  Batch-vs-batch prefix pairs: {len(prefix_pairs)}")
    for animal, pfx, base, p_ids, b_ids in prefix_pairs:
        out(f"    {animal} | prefix={pfx} | base={'->'.join(base)} "
            f"| +prefix x{len(p_ids)} vs bare x{len(b_ids)}")

    # Also check singleton+batch prefix matches
    singleton_prefix = []
    for (a_s, seq_s), sids_s in singletons.items():
        for (a_b, seq_b), sids_b in batches.items():
            if a_s != a_b:
                continue
            if len(seq_s) == len(seq_b) + 1 and seq_s[0] in strokes \
                    and seq_s[1:] == seq_b:
                singleton_prefix.append(
                    (a_s, seq_s[0], seq_b, sids_s, sids_b, "singleton+prefix"))
            elif len(seq_b) == len(seq_s) + 1 and seq_b[0] in strokes \
                    and seq_b[1:] == seq_s:
                singleton_prefix.append(
                    (a_b, seq_b[0], seq_s, sids_b, sids_s, "batch+prefix"))
    out(f"  Singleton-vs-batch prefix matches: {len(singleton_prefix)}")
    for animal, pfx, base, ids1, ids2, typ in singleton_prefix:
        out(f"    {animal} | prefix={pfx} | base={'->'.join(base)} "
            f"| {typ} ({len(ids1)}+{len(ids2)})")

    # --- Test 2: numeral SUFFIX ---
    out("\n[TEST 2] Numeral SUFFIX — batch A = batch B + stroke")
    suffix_pairs = []
    for i, (a1, s1) in enumerate(batch_keys):
        for j, (a2, s2) in enumerate(batch_keys):
            if i >= j or a1 != a2:
                continue
            if len(s1) == len(s2) + 1 and s1[-1] in strokes \
                    and s1[:-1] == s2:
                suffix_pairs.append((a1, s1[-1], s2, batches[(a1, s1)],
                                     batches[(a2, s2)]))
            elif len(s2) == len(s1) + 1 and s2[-1] in strokes \
                    and s2[:-1] == s1:
                suffix_pairs.append((a2, s2[-1], s1, batches[(a2, s2)],
                                     batches[(a1, s1)]))
    out(f"  Batch-vs-batch suffix pairs: {len(suffix_pairs)}")
    for animal, sfx, base, s_ids, b_ids in suffix_pairs:
        out(f"    {animal} | suffix={sfx} | base={'->'.join(base)} "
            f"| +suffix x{len(s_ids)} vs bare x{len(b_ids)}")

    # --- Test 3: single-position numeral SWAP (same length) ---
    out("\n[TEST 3] Numeral SWAP — same length, one stroke-sign differs")
    swap_pairs = []
    for i, (a1, s1) in enumerate(batch_keys):
        for j, (a2, s2) in enumerate(batch_keys):
            if i >= j or a1 != a2:
                continue
            if len(s1) != len(s2) or len(s1) < 2:
                continue
            diffs = [(pos, s1[pos], s2[pos])
                     for pos in range(len(s1)) if s1[pos] != s2[pos]]
            if len(diffs) == 1:
                pos, g1, g2 = diffs[0]
                if g1 in strokes or g2 in strokes:
                    swap_pairs.append((a1, pos, g1, g2, s1, s2,
                                       batches[(a1, s1)],
                                       batches[(a2, s2)]))
    out(f"  Batch-vs-batch swap pairs: {len(swap_pairs)}")
    for animal, pos, g1, g2, s1, s2, ids1, ids2 in swap_pairs:
        out(f"    {animal} | pos={pos} | {g1}<->{g2} "
            f"| {'->'.join(s1)} x{len(ids1)} "
            f"vs {'->'.join(s2)} x{len(ids2)}")

    # --- Test 4: ANY single-sign prefix difference (stroke or not) ---
    out("\n[TEST 4] ANY single-sign prefix difference (broadened beyond strokes)")
    any_prefix = []
    for i, (a1, s1) in enumerate(batch_keys):
        for j, (a2, s2) in enumerate(batch_keys):
            if i >= j or a1 != a2:
                continue
            if len(s1) == len(s2) + 1 and s1[1:] == s2 \
                    and s1[0] not in strokes:
                any_prefix.append((a1, s1[0], s2, batches[(a1, s1)],
                                   batches[(a2, s2)]))
            elif len(s2) == len(s1) + 1 and s2[1:] == s1 \
                    and s2[0] not in strokes:
                any_prefix.append((a2, s2[0], s1, batches[(a2, s2)],
                                   batches[(a1, s1)]))
    out(f"  Non-stroke prefix pairs: {len(any_prefix)}")
    for animal, pfx, base, p_ids, b_ids in any_prefix:
        out(f"    {animal} | prefix={pfx} | base={'->'.join(base)} "
            f"| +prefix x{len(p_ids)} vs bare x{len(b_ids)}")

    # Summary
    total = len(prefix_pairs) + len(suffix_pairs) + len(swap_pairs) \
        + len(any_prefix) + len(singleton_prefix)
    out(f"\nSUMMARY: {total} denomination-pattern pair(s) found.")
    if len(prefix_pairs) == 1 and total == 1:
        out("VERDICT: The Elephant G1-prefix denomination is UNIQUE — no "
            "other copper batch shows the same numeral-prefix denomination "
            "pattern. If copper tablets are tokens, the Elephant batch is "
            "the only one struck in two denominations.")
    elif total > 1:
        out("VERDICT: Denomination patterns are a GENERAL feature of "
            "copper batch production — multiple batches show numeral "
            "variation on a fixed formula base.")
    else:
        out("VERDICT: NO denomination patterns found among copper "
            "duplicates. Each batch formula is invariant.")
    return total


# ===================================================================
# IF52 — TAB KEY IN MONSTERS
# ===================================================================
def if52(inscriptions, meta):
    hr()
    out("IF52 :: TAB KEY IN MONSTERS — G740 PERIODICITY IN LONG INSCRIPTIONS")
    hr()
    out("Question: In inscriptions with length > 10, is G740 periodic")
    out("(recurring at a fixed interval like a field delimiter)?\n")

    min_len = CONFIG["monster_min_len"]
    monsters = sorted(
        [(sid, seq) for sid, seq in inscriptions.items() if len(seq) > min_len],
        key=lambda x: -len(x[1]))
    out(f"Inscriptions with length > {min_len}: {len(monsters)}")

    all_gaps = []
    multi_g740 = 0
    single_g740 = 0
    no_g740 = 0
    header_g740 = 0  # G740 at position 0

    for sid, seq in monsters:
        m = meta.get(sid, {})
        positions = [i for i, g in enumerate(seq) if g == "G740"]

        if len(positions) >= 2:
            multi_g740 += 1
            gaps = [positions[j + 1] - positions[j]
                    for j in range(len(positions) - 1)]
            all_gaps.extend(gaps)
            out(f"  seal {sid} | len={len(seq)} | {m.get('site', '?')} "
                f"| {m.get('material', '?')} | G740 at {positions} "
                f"| gaps={gaps}")
            out(f"    {'->'.join(seq)}")
        elif len(positions) == 1:
            single_g740 += 1
            if positions[0] == 0:
                header_g740 += 1
            out(f"  seal {sid} | len={len(seq)} | {m.get('site', '?')} "
                f"| G740 at pos {positions[0]} "
                f"{'(HEADER)' if positions[0] == 0 else ''}")
        else:
            no_g740 += 1
            out(f"  seal {sid} | len={len(seq)} | {m.get('site', '?')} "
                f"| NO G740")

    out(f"\n[DISTRIBUTION]")
    out(f"  Multi-G740 monsters:  {multi_g740}")
    out(f"  Single-G740 monsters: {single_g740} "
        f"(of which {header_g740} at position 0 = header)")
    out(f"  No-G740 monsters:     {no_g740}")

    if all_gaps:
        out(f"\n[GAP ANALYSIS] All G740 inter-occurrence gaps: {all_gaps}")
        out(f"  Mean gap:   {statistics.mean(all_gaps):.2f}")
        out(f"  Median gap: {statistics.median(all_gaps):.1f}")
        if len(all_gaps) > 1:
            out(f"  Stdev:      {statistics.stdev(all_gaps):.2f}")
            cv = statistics.stdev(all_gaps) / statistics.mean(all_gaps)
            out(f"  CV (stdev/mean): {cv:.2f}")
            if cv < 0.15:
                out("  PERIODIC — low coefficient of variation suggests "
                    "regular spacing")
            elif cv < 0.30:
                out("  QUASI-PERIODIC — moderate regularity")
            else:
                out("  NOT PERIODIC — high variability")
        out(f"  Gap counts: {dict(Counter(all_gaps).most_common())}")
    else:
        out("\n  No multi-G740 monsters found — periodicity test "
            "INAPPLICABLE.")

    # Verdict
    out(f"\nSUMMARY: Only {multi_g740}/{len(monsters)} monsters contain "
        f"G740 more than once.")
    if multi_g740 <= 2:
        out("VERDICT: G740 does NOT function as a periodic field delimiter "
            "in long inscriptions. In monsters, G740 is overwhelmingly a "
            "single-use header (position 0) or absent entirely. The 'tab "
            "key' model is FALSIFIED for monsters — they are not multi-field "
            "ledgers delimited by G740.")
    return all_gaps


# ===================================================================
# IF53 — GHOST DEPARTMENTS
# ===================================================================
def if53(inscriptions, meta):
    hr()
    out("IF53 :: GHOST DEPARTMENTS — SIGNS ENRICHED ON ICON-LESS OBJECTS")
    hr()
    out("Question: Which signs are statistically enriched on objects that")
    out("bear NO animal icon? These may identify administrative categories")
    out("that operate outside the animal-department system.\n")

    min_count = CONFIG["ghost_min_count"]
    min_ratio = CONFIG["ghost_min_ratio"]

    inscribed_icon = [sid for sid in inscriptions
                      if meta.get(sid, {}).get("has_icon", False)]
    inscribed_noicon = [sid for sid in inscriptions
                        if not meta.get(sid, {}).get("has_icon", True)]

    out(f"Inscribed objects with icon:    {len(inscribed_icon)}")
    out(f"Inscribed objects without icon: {len(inscribed_noicon)}")

    # Count sign frequencies per class
    icon_signs = Counter()
    noicon_signs = Counter()
    icon_tokens = 0
    noicon_tokens = 0

    for sid in inscribed_icon:
        for g in inscriptions[sid]:
            icon_signs[g] += 1
            icon_tokens += 1
    for sid in inscribed_noicon:
        for g in inscriptions[sid]:
            noicon_signs[g] += 1
            noicon_tokens += 1

    out(f"Icon-bearing tokens: {icon_tokens}")
    out(f"Icon-less tokens:    {noicon_tokens}")

    # Enrichment analysis
    enriched = []
    for g in noicon_signs:
        c_no = noicon_signs[g]
        c_has = icon_signs.get(g, 0)
        if c_no < min_count:
            continue
        rate_no = c_no / noicon_tokens
        # Floor to avoid division by zero
        rate_has = c_has / icon_tokens if c_has > 0 else 1 / icon_tokens
        ratio = rate_no / rate_has
        if ratio >= min_ratio:
            # Determine if EXCLUSIVE to icon-less
            exclusive = (c_has == 0)
            enriched.append((g, ratio, c_no, c_has, exclusive))

    enriched.sort(key=lambda x: -x[1])

    out(f"\nSigns enriched >= {min_ratio}x on icon-less objects "
        f"(min {min_count} occurrences):")
    out(f"{'Sign':>8} {'Ratio':>8} {'NoIcon':>8} {'HasIcon':>8} "
        f"{'Exclusive':>10}")
    out(f"{'----':>8} {'-----':>8} {'------':>8} {'-------':>8} "
        f"{'---------':>10}")
    for g, ratio, c_no, c_has, excl in enriched:
        tag = "YES <<<" if excl else ""
        out(f"{g:>8} {ratio:>8.1f}x {c_no:>8} {c_has:>8} {tag:>10}")

    # Site and material profile of icon-less inscribed objects
    sites = Counter(meta[sid]["site"] for sid in inscribed_noicon
                    if sid in meta)
    mats = Counter(meta[sid]["material"] for sid in inscribed_noicon
                   if sid in meta)
    out(f"\n[PROFILE] Icon-less inscribed objects by site:")
    for s, c in sites.most_common():
        out(f"  {s}: {c}")
    out(f"\n[PROFILE] Icon-less inscribed objects by material:")
    for m, c in mats.most_common():
        out(f"  {m}: {c}")

    # Glass box: show the top ghost signs in context (what sequences
    # they appear in on icon-less objects)
    if enriched:
        out(f"\n[GLASS BOX] Context for top ghost-department signs:")
        for g, ratio, c_no, c_has, excl in enriched[:5]:
            out(f"\n  {g} ({ratio:.1f}x) — occurrences on icon-less objects:")
            shown = 0
            for sid in inscribed_noicon:
                seq = inscriptions[sid]
                if g in seq:
                    m = meta.get(sid, {})
                    out(f"    seal {sid} | {m.get('site', '?')} "
                        f"| {m.get('material', '?')} | "
                        f"{'->'.join(seq)}")
                    shown += 1
                    if shown >= 8:
                        remaining = c_no - shown
                        if remaining > 0:
                            out(f"    ... and {remaining} more")
                        break

    out(f"\nSUMMARY: {len(enriched)} ghost-department sign(s) found.")
    exclusive_count = sum(1 for _, _, _, _, e in enriched if e)
    out(f"  Of these, {exclusive_count} are EXCLUSIVE to icon-less objects "
        f"(zero occurrences on icon-bearing objects).")
    return enriched


# ===================================================================
# IF54 — SITE-MATERIAL MATRIX
# ===================================================================
def if54(inscriptions, meta):
    hr()
    out("IF54 :: SITE-MATERIAL MATRIX — AVERAGE INSCRIPTION LENGTH")
    hr()
    out("Question: Does inscription length vary systematically by site")
    out("and material? Are copper tablets shorter? Are Mohenjo-daro")
    out("documents longer? Is there a site × material interaction?\n")

    def mat_key(material):
        m = material.lower()
        for k in ("steatite", "faience", "copper", "clay"):
            if k in m:
                return k.capitalize()
        return None

    # Build matrix
    matrix = defaultdict(list)
    for sid, seq in inscriptions.items():
        m = meta.get(sid)
        if not m:
            continue
        site = m["site"]
        mk = mat_key(m["material"])
        if mk:
            matrix[(site, mk)].append(len(seq))

    # --- Primary 3x3 matrix ---
    p_sites = CONFIG["primary_sites"]
    p_mats = CONFIG["primary_materials"]

    out("PRIMARY MATRIX (3 × 3):")
    header = f"{'':>16}" + "".join(f"{m:>18}" for m in p_mats)
    out(header)
    out(" " * 16 + "-" * (18 * len(p_mats)))
    for s in p_sites:
        row = f"{s:>16}"
        for m in p_mats:
            lens = matrix.get((s, m), [])
            if lens:
                avg = sum(lens) / len(lens)
                row += f"{avg:>10.2f} (n={len(lens):>3})"
            else:
                row += f"{'---':>18}"
        out(row)

    # --- Extended matrix ---
    e_sites = CONFIG["extended_sites"]
    e_mats = CONFIG["extended_materials"]

    out(f"\nEXTENDED MATRIX ({len(e_sites)} × {len(e_mats)}):")
    header = f"{'':>16}" + "".join(f"{m:>18}" for m in e_mats)
    out(header)
    out(" " * 16 + "-" * (18 * len(e_mats)))
    for s in e_sites:
        row = f"{s:>16}"
        for m in e_mats:
            lens = matrix.get((s, m), [])
            if lens:
                avg = sum(lens) / len(lens)
                row += f"{avg:>10.2f} (n={len(lens):>3})"
            else:
                row += f"{'---':>18}"
        out(row)

    # --- Site-level and Material-level marginals ---
    out("\n[MARGINALS]")
    out("  By site (all materials):")
    for s in e_sites:
        all_lens = []
        for m in e_mats:
            all_lens.extend(matrix.get((s, m), []))
        if all_lens:
            out(f"    {s:>16}: mean={sum(all_lens)/len(all_lens):.2f}, "
                f"n={len(all_lens)}")

    out("  By material (all sites):")
    for m in e_mats:
        all_lens = []
        for s in e_sites:
            all_lens.extend(matrix.get((s, m), []))
        if all_lens:
            out(f"    {m:>16}: mean={sum(all_lens)/len(all_lens):.2f}, "
                f"n={len(all_lens)}")

    # --- Key comparisons ---
    out("\n[KEY COMPARISONS]")
    mdaro_st = matrix.get(("Mohenjo-daro", "Steatite"), [])
    harap_st = matrix.get(("Harappa", "Steatite"), [])
    if mdaro_st and harap_st:
        d = (sum(mdaro_st) / len(mdaro_st)) - (sum(harap_st) / len(harap_st))
        out(f"  Mohenjo-daro Steatite vs Harappa Steatite: "
            f"delta = {d:+.2f} signs")

    mdaro_cu = matrix.get(("Mohenjo-daro", "Copper"), [])
    harap_cu = matrix.get(("Harappa", "Copper"), [])
    if mdaro_cu and harap_cu:
        d = (sum(mdaro_cu) / len(mdaro_cu)) - \
            (sum(harap_cu) / len(harap_cu))
        out(f"  Mohenjo-daro Copper vs Harappa Copper: "
            f"delta = {d:+.2f} signs")
    elif mdaro_cu:
        out(f"  Mohenjo-daro Copper: mean={sum(mdaro_cu)/len(mdaro_cu):.2f}"
            f" (Harappa Copper n={len(harap_cu)} — too small for comparison)"
            if harap_cu else
            f"  Mohenjo-daro Copper: mean={sum(mdaro_cu)/len(mdaro_cu):.2f}"
            f" (Harappa Copper: no data)")

    # Steatite vs Copper at same site
    for site in ["Mohenjo-daro", "Harappa"]:
        st = matrix.get((site, "Steatite"), [])
        cu = matrix.get((site, "Copper"), [])
        if st and cu and len(cu) >= 3:
            d = (sum(st) / len(st)) - (sum(cu) / len(cu))
            out(f"  {site}: Steatite vs Copper delta = {d:+.2f} signs")

    out(f"\nSUMMARY: Matrix populated. See marginals and key comparisons "
        f"for the site × material interaction on document length.")
    return matrix


# ===================================================================
# MAIN
# ===================================================================
def main():
    path = resolve_data_path(sys.argv[1] if len(sys.argv) > 1 else None)
    hr("#")
    out("KARP MDP :: INDUS BATCH & MONSTER BATTERY :: Glass Box (IF51-IF54)")
    hr("#")
    con = load(path)
    inscriptions, meta = build_corpus(con)
    if51(inscriptions, meta)
    if52(inscriptions, meta)
    if53(inscriptions, meta)
    if54(inscriptions, meta)
    hr("#")
    out("RUN COMPLETE — Batch & Monster targets IF51-IF54.")
    hr("#")
    with open(CONFIG["report_path"], "w", encoding="utf-8") as f:
        f.write("\n".join(TEE))
    print(f"\nReport written to {CONFIG['report_path']}")


if __name__ == "__main__":
    main()
