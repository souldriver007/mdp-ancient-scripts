#!/usr/bin/env python3
"""
indus_audit.py
==============
KARP MDP — Indus Audit Battery (Wonder Session 2, Paper V)
Author: Adrian Sharman / SoulDriver Research
Methodology: Glass Box. Stdlib only. Runs read-only on indus.db.

TARGETS
  IF59  Audit vs Metrology — does the G711 ghost-department chain ever
        take stroke-sign modifiers? If Stroke-Zero, it's a State Audit
        formula, not a commodity record.
  IF60  Monster vs Docket Entropy — H1/H2 for short dockets (len 3-5)
        vs monsters (len >10). Are monsters more linguistic or deeper code?
  IF61  Penny Inventory — all copper objects with length=1. Is G777 the
        only single-sign copper token or is there a site-specific change
        system?
  IF62  Departmental Staffing — Bureaucratic Weight per animal department
        (Total Objects / Unique Formulas). Which office has the most clerks?
  IF63  Technical Hub Profile — Sign Diversity Ratio (Unique Signs / Total
        Tokens) for Chanhujo-daro vs Harappa vs Mohenjo-daro. Is Chanhujo-
        daro's longer inscriptions a richer vocabulary?

USAGE
  python indus_audit.py [path\to\indus.db]
  Output: console + indus_audit_report.txt
"""

import sqlite3
import sys
import os
import math
from collections import defaultdict, Counter

CONFIG = {
    "report_path": "indus_audit_report.txt",
    "stroke_signs": {f"G{i}" for i in range(1, 11)},
    "ghost_chain": ["G700", "G33", "G711", "G335", "G575", "G413"],
    "major_sites": ["Mohenjo-daro", "Harappa", "Chanhujo-daro"],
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


def if59(inscriptions, meta):
    hr()
    out("IF59 :: AUDIT VS METROLOGY — THE G711 CHAIN STROKE TEST")
    hr()
    out("Question: Do any signs in the ghost-department chain")
    out("G700->G33->G711->G335->G575->G413 ever take a stroke-sign")
    out("modifier (G1-G10) in ANY context across the whole corpus?")
    out("If Stroke-Zero across the board, this is a State Audit formula,")
    out("not a commodity record.\n")
    strokes = CONFIG["stroke_signs"]
    out(f"Chain signs under test: {CONFIG['ghost_chain']}")
    out(f"Stroke signs: G1-G10\n")
    results = {}
    for target in CONFIG["ghost_chain"]:
        adjacent_strokes = []
        total_occurrences = 0
        context_examples = []
        for sid, seq in inscriptions.items():
            for i, g in enumerate(seq):
                if g != target:
                    continue
                total_occurrences += 1
                if i > 0 and seq[i - 1] in strokes:
                    adjacent_strokes.append((sid, seq[i - 1], "before", i))
                if i < len(seq) - 1 and seq[i + 1] in strokes:
                    adjacent_strokes.append((sid, seq[i + 1], "after", i))
                if len(context_examples) < 3:
                    m = meta.get(sid, {})
                    context_examples.append(
                        (sid, m.get("site", "?"), m.get("material", "?"),
                         "->".join(seq)))
        stroke_rate = (len(adjacent_strokes) / total_occurrences * 100
                       if total_occurrences > 0 else 0)
        results[target] = {"total": total_occurrences,
                           "stroke_adjacent": len(adjacent_strokes),
                           "rate": stroke_rate}
        tag = "STROKE-ZERO" if len(adjacent_strokes) == 0 else "HAS STROKES"
        out(f"  {target}: {total_occurrences} corpus occurrences, "
            f"{len(adjacent_strokes)} with adjacent stroke => "
            f"{stroke_rate:.1f}% stroke rate  [{tag}]")
        if adjacent_strokes:
            for sid, stroke, pos, idx in adjacent_strokes[:5]:
                m = meta.get(sid, {})
                out(f"    stroke {stroke} {pos} {target} at pos {idx} "
                    f"| seal {sid} | {m.get('site', '?')} "
                    f"| {'->'.join(inscriptions[sid])}")
        if context_examples and len(adjacent_strokes) == 0:
            out(f"    Sample contexts (stroke-free):")
            for sid, site, mat, seq_str in context_examples:
                out(f"      seal {sid} | {site} | {mat} | {seq_str}")
    all_zero = all(r["stroke_adjacent"] == 0 for r in results.values())
    total_occ = sum(r["total"] for r in results.values())
    total_strokes = sum(r["stroke_adjacent"] for r in results.values())
    out(f"\n[AGGREGATE]")
    out(f"  Total chain-sign occurrences across corpus: {total_occ}")
    out(f"  Total with adjacent stroke modifier: {total_strokes}")
    overall_rate = total_strokes / total_occ * 100 if total_occ > 0 else 0
    out(f"  Overall stroke adjacency rate: {overall_rate:.1f}%")
    if all_zero:
        out(f"\nVERDICT: ALL SIX CHAIN SIGNS ARE STROKE-ZERO across {total_occ} "
            f"corpus occurrences. The G711 chain is a STATE AUDIT instrument.")
    else:
        out(f"\nVERDICT: {total_strokes}/{total_occ} chain-sign occurrences "
            f"have adjacent strokes. The chain is NOT fully stroke-zero.")
    return results, all_zero


def if60(inscriptions, meta):
    hr()
    out("IF60 :: MONSTER VS DOCKET ENTROPY — LINGUISTIC PIVOT TEST")
    hr()
    out("Question: Do 'monster' inscriptions (len >10) show higher entropy")
    out("(more linguistic flexibility) or lower entropy (deeper code)?")
    out("Compare to short dockets (len 3-5).\n")
    groups = {
        "Dockets (3-5)": [(sid, seq) for sid, seq in inscriptions.items()
                          if 3 <= len(seq) <= 5],
        "Monsters (>10)": [(sid, seq) for sid, seq in inscriptions.items()
                           if len(seq) > 10],
    }
    groups["Full corpus"] = list(inscriptions.items())
    for label, items in groups.items():
        out(f"\n--- {label} ---")
        if not items:
            out(f"  No inscriptions in this group.")
            continue
        unigrams = Counter()
        bigrams = Counter()
        n_insc = len(items)
        n_tokens = 0
        for sid, seq in items:
            for g in seq:
                unigrams[g] += 1
                n_tokens += 1
            for i in range(len(seq) - 1):
                bigrams[(seq[i], seq[i + 1])] += 1
        vocab = len(unigrams)
        total_bi = sum(bigrams.values())
        h1 = 0.0
        for c in unigrams.values():
            p = c / n_tokens
            h1 -= p * math.log2(p)
        first_counts = Counter()
        for (a, b), c in bigrams.items():
            first_counts[a] += c
        h2 = 0.0
        if total_bi > 0:
            for (a, b), c in bigrams.items():
                p_joint = c / total_bi
                p_cond = c / first_counts[a]
                h2 -= p_joint * math.log2(p_cond)
        h_max = math.log2(vocab) if vocab > 0 else 0
        out(f"  Inscriptions: {n_insc}")
        out(f"  Tokens: {n_tokens:,}  |  Vocab: {vocab}  "
            f"|  Bigrams: {total_bi:,}  |  Unique bigrams: {len(bigrams)}")
        out(f"  H1 = {h1:.3f} bits  |  H2 = {h2:.3f} bits  "
            f"|  H_max = {h_max:.3f} bits")
        out(f"  H2/H1 = {h2/h1:.3f}" if h1 > 0 else "  H2/H1 = N/A")
        out(f"  Redundancy = {1 - h2/h_max:.3f}" if h_max > 0
            else "  Redundancy = N/A")
    out(f"\n[BENCHMARKS]")
    out(f"  English prose H2:     ~3.0-3.5 bits")
    out(f"  Admin cuneiform H2:   ~3.5-4.5 bits")
    out(f"  Pure formula H2:      <2.5 bits")
    def compute_h2(items):
        bigrams = Counter()
        for sid, seq in items:
            for i in range(len(seq) - 1):
                bigrams[(seq[i], seq[i + 1])] += 1
        first_counts = Counter()
        for (a, b), c in bigrams.items():
            first_counts[a] += c
        total = sum(bigrams.values())
        if total == 0:
            return 0
        h2 = 0.0
        for (a, b), c in bigrams.items():
            p_joint = c / total
            p_cond = c / first_counts[a]
            h2 -= p_joint * math.log2(p_cond)
        return h2
    h2_docket = compute_h2(groups["Dockets (3-5)"])
    h2_monster = compute_h2(groups["Monsters (>10)"])
    out(f"\n[COMPARISON]")
    out(f"  Docket H2:  {h2_docket:.3f} bits")
    out(f"  Monster H2: {h2_monster:.3f} bits")
    delta = h2_monster - h2_docket
    out(f"  Delta:      {delta:+.3f} bits")
    if h2_monster < h2_docket:
        out(f"\n  Monsters are MORE formulaic than dockets (lower H2).")
        out(f"  VERDICT: Monsters are DEEPER CODE, not more linguistic.")
        verdict = "DEEPER_CODE"
    elif h2_monster > h2_docket + 0.5:
        out(f"\n  Monsters are LESS formulaic than dockets (higher H2).")
        out(f"  VERDICT: Monsters show MORE linguistic flexibility.")
        verdict = "MORE_LINGUISTIC"
    else:
        out(f"\n  Monsters and dockets have similar entropy.")
        out(f"  VERDICT: No significant entropy shift between document types.")
        verdict = "SIMILAR"
    return h2_docket, h2_monster, verdict


def if61(inscriptions, meta):
    hr()
    out("IF61 :: PENNY INVENTORY — SINGLE-SIGN COPPER TOKENS")
    hr()
    out("Question: Which signs appear as the SOLE sign on copper objects?")
    out("Is G777 the only 'currency unit' or is there a broader system?\n")
    copper_singles = []
    for sid, seq in inscriptions.items():
        m = meta.get(sid)
        if not m or m["material"] != "Copper":
            continue
        if len(seq) == 1:
            copper_singles.append((sid, seq[0], m))
    out(f"Copper objects with exactly 1 sign: {len(copper_singles)}")
    if not copper_singles:
        out("None found.")
        return
    sign_counts = Counter()
    sign_details = defaultdict(list)
    for sid, sign, m in copper_singles:
        sign_counts[sign] += 1
        sign_details[sign].append((sid, m))
    out(f"Distinct single signs on copper: {len(sign_counts)}")
    out(f"\n{'Sign':>8}  {'Count':>6}  Site distribution")
    out(f"{'----':>8}  {'-----':>6}  -----------------")
    for sign, count in sign_counts.most_common():
        sites = Counter(d[1]["site"] for d in sign_details[sign])
        site_str = ", ".join(f"{s}:{c}" for s, c in sites.most_common())
        animals = Counter(d[1]["animal"] for d in sign_details[sign])
        animal_str = ", ".join(f"{a}:{c}" for a, c in animals.most_common())
        out(f"{sign:>8}  {count:>6}  {site_str}")
        out(f"{'':>16}  icons: {animal_str}")
    out(f"\n[CROSS-MATERIAL CHECK] Do penny signs appear on other media?")
    penny_signs = set(sign_counts.keys())
    for sign in sorted(penny_signs):
        other_media = Counter()
        for sid, seq in inscriptions.items():
            if sign in seq:
                m = meta.get(sid)
                if m and m["material"] != "Copper":
                    other_media[m["material"]] += 1
        if other_media:
            out(f"  {sign}: also on {dict(other_media.most_common())}")
        else:
            out(f"  {sign}: COPPER-EXCLUSIVE")
    out(f"\nSUMMARY: {len(sign_counts)} distinct 'penny' signs found on "
        f"{len(copper_singles)} single-sign copper objects.")
    return sign_counts, sign_details


def if62(inscriptions, meta):
    hr()
    out("IF62 :: DEPARTMENTAL STAFFING — BUREAUCRATIC WEIGHT")
    hr()
    out("Question: Which animal department has the most duplicate")
    out("instruments per unique formula? Higher ratio = more clerks per task")
    out("= heavier bureaucratic machinery.\n")
    out("Bureaucratic Weight = Total Objects / Unique Formulas\n")
    dept_objects = Counter()
    dept_formulas = defaultdict(set)
    for sid, seq in inscriptions.items():
        m = meta.get(sid)
        if not m or not m["has_icon"]:
            continue
        animal = m["animal"]
        dept_objects[animal] += 1
        dept_formulas[animal].add(tuple(seq))
    dept_weight = []
    for animal in dept_objects:
        total = dept_objects[animal]
        unique = len(dept_formulas[animal])
        weight = total / unique if unique > 0 else 0
        dept_weight.append((animal, total, unique, weight))
    dept_weight.sort(key=lambda x: -x[3])
    out(f"{'Department':>20}  {'Objects':>8}  {'Unique':>8}  "
        f"{'Weight':>8}  Interpretation")
    out(f"{'----------':>20}  {'-------':>8}  {'------':>8}  "
        f"{'------':>8}  --------------")
    for animal, total, unique, weight in dept_weight:
        if total < 5:
            interp = "(too small)"
        elif weight >= 3.0:
            interp = "HEAVY — mass production"
        elif weight >= 2.0:
            interp = "moderate duplication"
        elif weight >= 1.5:
            interp = "some duplication"
        else:
            interp = "mostly unique"
        out(f"{animal:>20}  {total:>8}  {unique:>8}  "
            f"{weight:>8.2f}  {interp}")
    out(f"\n[TOP 3 HEAVIEST DEPARTMENTS]")
    for animal, total, unique, weight in dept_weight[:3]:
        if total < 5:
            continue
        mat_count = Counter()
        site_count = Counter()
        for sid, seq in inscriptions.items():
            m = meta.get(sid)
            if m and m["animal"] == animal:
                mat_count[m["material"]] += 1
                site_count[m["site"]] += 1
        out(f"\n  {animal} (weight {weight:.2f}):")
        out(f"    Materials: {dict(mat_count.most_common(5))}")
        out(f"    Sites: {dict(site_count.most_common(5))}")
    total_all = sum(t for _, t, _, _ in dept_weight)
    unique_all = sum(u for _, _, u, _ in dept_weight)
    avg_weight = total_all / unique_all if unique_all > 0 else 0
    out(f"\n[CORPUS AVERAGE]")
    out(f"  Total icon-bearing objects: {total_all}")
    out(f"  Total unique formulas: {unique_all}")
    out(f"  Average bureaucratic weight: {avg_weight:.2f}")
    return dept_weight


def if63(inscriptions, meta):
    hr()
    out("IF63 :: TECHNICAL HUB PROFILE — SIGN DIVERSITY RATIO")
    hr()
    out("Question: Does Chanhujo-daro's longer inscription length (IF54)")
    out("reflect a richer vocabulary, or just longer templates?")
    out("Sign Diversity = Unique Signs / Total Tokens")
    out("Higher = richer vocabulary. Lower = more repetition.\n")
    sites = CONFIG["major_sites"]
    for site in sites:
        site_signs = Counter()
        site_tokens = 0
        site_inscriptions = 0
        lengths = []
        for sid, seq in inscriptions.items():
            m = meta.get(sid)
            if not m or m["site"] != site:
                continue
            site_inscriptions += 1
            lengths.append(len(seq))
            for g in seq:
                site_signs[g] += 1
                site_tokens += 1
        if site_tokens == 0:
            out(f"  {site}: no data")
            continue
        vocab = len(site_signs)
        diversity = vocab / site_tokens
        avg_len = sum(lengths) / len(lengths)
        h_max = math.log2(vocab) if vocab > 0 else 0
        h1 = 0.0
        for c in site_signs.values():
            p = c / site_tokens
            h1 -= p * math.log2(p)
        out(f"  {site}:")
        out(f"    Inscriptions: {site_inscriptions}")
        out(f"    Tokens: {site_tokens:,}")
        out(f"    Unique signs: {vocab}")
        out(f"    Diversity ratio: {diversity:.4f}")
        out(f"    Mean inscription length: {avg_len:.2f}")
        out(f"    H1 (unigram entropy): {h1:.3f} bits")
        out(f"    H_max: {h_max:.3f} bits")
        out(f"    Normalised H1 (H1/Hmax): {h1/h_max:.3f}" if h_max > 0
            else "")
    out(f"\n[COMPARISON TABLE]")
    out(f"  {'Site':>16}  {'Tokens':>8}  {'Vocab':>6}  "
        f"{'Diversity':>10}  {'H1':>6}  {'AvgLen':>7}")
    out(f"  {'----':>16}  {'------':>8}  {'-----':>6}  "
        f"{'---------':>10}  {'--':>6}  {'------':>7}")
    rows = []
    for site in sites:
        signs = Counter()
        tokens = 0
        lengths = []
        for sid, seq in inscriptions.items():
            m = meta.get(sid)
            if not m or m["site"] != site:
                continue
            lengths.append(len(seq))
            for g in seq:
                signs[g] += 1
                tokens += 1
        if tokens == 0:
            continue
        vocab = len(signs)
        div = vocab / tokens
        avg = sum(lengths) / len(lengths)
        h1 = sum(-c/tokens * math.log2(c/tokens) for c in signs.values())
        rows.append((site, tokens, vocab, div, h1, avg))
        out(f"  {site:>16}  {tokens:>8}  {vocab:>6}  "
            f"{div:>10.4f}  {h1:>6.3f}  {avg:>7.2f}")
    if len(rows) >= 2:
        ch = next((r for r in rows if r[0] == "Chanhujo-daro"), None)
        md = next((r for r in rows if r[0] == "Mohenjo-daro"), None)
        ha = next((r for r in rows if r[0] == "Harappa"), None)
        if ch and md:
            out(f"\n[KEY COMPARISON]")
            out(f"  Chanhujo-daro diversity: {ch[3]:.4f}")
            out(f"  Mohenjo-daro diversity:  {md[3]:.4f}")
            if ha:
                out(f"  Harappa diversity:       {ha[3]:.4f}")
            if ch[3] > md[3]:
                out(f"\n  Chanhujo-daro has HIGHER diversity — its longer "
                    f"inscriptions use a proportionally richer vocabulary.")
                out(f"  VERDICT: Chanhujo-daro is a SPECIALIST/CRAFT site "
                    f"with technical vocabulary, not just longer templates.")
            else:
                out(f"\n  Chanhujo-daro has LOWER or EQUAL diversity — "
                    f"longer inscriptions use more repetition, not richer "
                    f"vocabulary.")
                out(f"  VERDICT: Chanhujo-daro uses longer TEMPLATES, "
                    f"not a richer sign system.")
    return rows


def main():
    path = resolve_data_path(sys.argv[1] if len(sys.argv) > 1 else None)
    hr("#")
    out("KARP MDP :: INDUS AUDIT BATTERY :: Glass Box (IF59-IF63)")
    hr("#")
    con = load(path)
    inscriptions, meta = build_corpus(con)
    if59(inscriptions, meta)
    if60(inscriptions, meta)
    if61(inscriptions, meta)
    if62(inscriptions, meta)
    if63(inscriptions, meta)
    hr("#")
    out("RUN COMPLETE — Audit Battery targets IF59-IF63.")
    hr("#")
    with open(CONFIG["report_path"], "w", encoding="utf-8") as f:
        f.write("\n".join(TEE))
    print(f"\nReport written to {CONFIG['report_path']}")


if __name__ == "__main__":
    main()
