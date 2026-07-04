#!/usr/bin/env python3
"""
indus_push90.py
===============
KARP MDP — Push to 90 Battery (Paper V)
Author: Adrian Sharman / SoulDriver Research
Glass Box. Stdlib only. Read-only on indus.db.

TARGETS
  IF75  Three Closers — G817/G820/G861 domain comparison (animal, material, site)
  IF76  Rhinoceros 11-gram deep profile
  IF77  G700 vs G740 header competition
  IF78  29-copy Unicorn Default analysis
  IF79  Completeness entropy filter
  IF80  Positional grammar (FIRST/LAST/MEDIAL-only signs)

USAGE
  python indus_push90.py [path\\to\\indus.db]
"""

import sqlite3, sys, os, math, re
from collections import defaultdict, Counter

CONFIG = {"report_path": "indus_push90_report.txt",
          "stroke_signs": {f"G{i}" for i in range(1, 11)}}
TEE = []
def out(line=""): print(line); TEE.append(str(line))
def hr(char="=", width=78): out(char * width)
DEFAULT_DATA_PATHS = [os.path.join("data","indus.db"),
                      os.path.join("Karp_Indus_Graph","data","indus.db"), "indus.db"]

def resolve_data_path(cli_arg):
    for p in ([cli_arg] if cli_arg else DEFAULT_DATA_PATHS):
        if p and os.path.exists(p): return p
    sys.exit("FATAL: indus.db not found.")

def load(path):
    src = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    con = sqlite3.connect(":memory:"); src.backup(con); src.close()
    out(f"[load] {os.path.getsize(path):,} bytes -> memory"); return con

def norm_material(m):
    m = (m or "").strip().lower()
    for k in ("steatite","faience","copper","clay","terracotta","ivory","silver",
              "gold","agate","bone","shell","stoneware","paste","limestone"):
        if k in m: return k.capitalize()
    return "Other/Unknown"

def build_corpus(con):
    seqs = defaultdict(list)
    for sid, idx, gid in con.execute("SELECT seal_id, idx, glyph_id FROM glyph_sequence"):
        seqs[sid].append((idx, f"G{gid}"))
    inscriptions = {sid: [g for _, g in sorted(v)] for sid, v in seqs.items()}
    icon_map = {}
    for sid, animal in con.execute("SELECT seal_id, animal FROM iconography"):
        icon_map[sid] = (animal or "None").strip() or "None"
    completeness = {}
    for sid, comp, d in con.execute("SELECT seal_id, complete, direction FROM inscription"):
        completeness[sid] = {"complete": (comp or "?").strip(), "direction": (d or "?").strip()}
    meta = {}
    for sid, site, mat in con.execute("SELECT seal_id, site_name, material FROM seal"):
        meta[sid] = {"site": (site or "Unknown").strip() or "Unknown",
                     "material": norm_material(mat),
                     "animal": icon_map.get(sid, "NO_ICON"),
                     "has_icon": sid in icon_map,
                     "complete": completeness.get(sid, {}).get("complete", "?")}
    for sid in list(inscriptions):
        if sid not in meta:
            meta[sid] = {"site":"Unknown","material":"Other/Unknown",
                         "animal":icon_map.get(sid,"NO_ICON"),"has_icon":sid in icon_map,
                         "complete":completeness.get(sid,{}).get("complete","?")}
    out(f"[corpus] {len(inscriptions):,} inscribed, {sum(len(s) for s in inscriptions.values()):,} tokens")
    return inscriptions, meta


def compute_h2(items):
    bigrams = Counter()
    for sid, seq in items:
        for i in range(len(seq)-1): bigrams[(seq[i],seq[i+1])] += 1
    first = Counter()
    for (a,b),c in bigrams.items(): first[a] += c
    total = sum(bigrams.values())
    if total == 0: return 0
    h2 = 0.0
    for (a,b),c in bigrams.items():
        h2 -= (c/total) * math.log2(c/first[a])
    return h2


# ===================================================================
# IF75 — THREE CLOSERS
# ===================================================================
def if75(inscriptions, meta):
    hr(); out("IF75 :: THREE CLOSERS — G817 vs G820 vs G861 DOMAIN COMPARISON"); hr()
    out("Question: Do the three terminal stamps serve different departments,\n"
        "materials, or document types?\n")

    closers = ["G817", "G820", "G861"]

    for closer in closers:
        out(f"\n--- {closer} ---")
        sids_with = [sid for sid, seq in inscriptions.items() if closer in seq]
        out(f"  Objects: {len(sids_with)}")

        # Animal distribution
        animals = Counter(meta[sid]["animal"] for sid in sids_with if sid in meta)
        top_animals = animals.most_common(8)
        out(f"  Animals: {dict(top_animals)}")

        # Material distribution
        mats = Counter(meta[sid]["material"] for sid in sids_with if sid in meta)
        out(f"  Materials: {dict(mats.most_common(6))}")

        # Site distribution
        sites = Counter(meta[sid]["site"] for sid in sids_with if sid in meta)
        out(f"  Sites: {dict(sites.most_common(5))}")

        # What sign typically precedes this closer?
        pre_signs = Counter()
        for sid, seq in inscriptions.items():
            for i, g in enumerate(seq):
                if g == closer and i > 0:
                    pre_signs[seq[i-1]] += 1
        out(f"  Top predecessors: {pre_signs.most_common(5)}")

        # Position analysis
        positions = []
        for sid, seq in inscriptions.items():
            for i, g in enumerate(seq):
                if g == closer:
                    positions.append(i / (len(seq)-1) if len(seq) > 1 else 0)
        if positions:
            last_pct = sum(1 for p in positions if p >= 0.9) / len(positions) * 100
            out(f"  Mean relative position: {sum(positions)/len(positions):.2f}")
            out(f"  In last position (>=0.9): {last_pct:.1f}%")

    # Differential analysis — which closer is enriched on which animal?
    out(f"\n[DIFFERENTIAL] Animal enrichment per closer:")
    all_animals = set()
    closer_animal = {}
    for closer in closers:
        closer_animal[closer] = Counter()
        for sid, seq in inscriptions.items():
            if closer in seq:
                a = meta.get(sid, {}).get("animal", "?")
                closer_animal[closer][a] += 1
                all_animals.add(a)

    # Show animals where one closer dominates
    out(f"\n  {'Animal':>16}  {'G817':>6}  {'G820':>6}  {'G861':>6}  Dominant")
    major_animals = [a for a in all_animals
                     if sum(closer_animal[c].get(a,0) for c in closers) >= 5]
    for animal in sorted(major_animals,
                         key=lambda a: -sum(closer_animal[c].get(a,0) for c in closers)):
        counts = [closer_animal[c].get(animal, 0) for c in closers]
        total = sum(counts)
        dominant = closers[counts.index(max(counts))]
        dom_pct = max(counts) / total * 100 if total else 0
        flag = f" <<<" if dom_pct > 60 else ""
        out(f"  {animal:>16}  {counts[0]:>6}  {counts[1]:>6}  {counts[2]:>6}  "
            f"{dominant} ({dom_pct:.0f}%){flag}")

    return closer_animal


# ===================================================================
# IF76 — RHINOCEROS 11-GRAM
# ===================================================================
def if76(inscriptions, meta):
    hr(); out("IF76 :: RHINOCEROS 11-GRAM — THE LONGEST DUPLICATE FORMULA"); hr()
    target = ("G740","G407","G590","G690","G436","G255","G920","G318","G220","G415","G803")
    target_str = "->".join(target)
    out(f"Formula: {target_str}\nLength: {len(target)} signs\n")

    hits = []
    for sid, seq in inscriptions.items():
        if tuple(seq) == target:
            hits.append(sid)

    out(f"Exact matches: {len(hits)}")

    if not hits:
        # Try subsequence match
        out("Trying subsequence match...")
        for sid, seq in inscriptions.items():
            if len(seq) >= len(target):
                for i in range(len(seq) - len(target) + 1):
                    if tuple(seq[i:i+len(target)]) == target:
                        hits.append(sid)
                        break

        out(f"Subsequence matches: {len(hits)}")

    if hits:
        out(f"\n[DETAILS] All copies:")
        sites = Counter(); mats = Counter(); animals = Counter()
        for sid in hits:
            m = meta.get(sid, {})
            sites[m.get("site","?")] += 1
            mats[m.get("material","?")] += 1
            animals[m.get("animal","?")] += 1
            out(f"  seal {sid:>5} | {m.get('site','?'):>14} | "
                f"{m.get('material','?'):>12} | {m.get('animal','?'):>14}")

        out(f"\n  Sites: {dict(sites.most_common())}")
        out(f"  Materials: {dict(mats.most_common())}")
        out(f"  Animals: {dict(animals.most_common())}")

        # Sign-by-sign functional analysis
        out(f"\n[SIGN-BY-SIGN ANALYSIS]")
        strokes = CONFIG["stroke_signs"]
        for i, sign in enumerate(target):
            is_stroke = sign in strokes
            out(f"  pos {i}: {sign} {'(STROKE)' if is_stroke else ''}")

    # Also find near-matches (edit distance 1)
    out(f"\n[NEAR MATCHES] Inscriptions differing by 1 sign from the 11-gram:")
    near = []
    for sid, seq in inscriptions.items():
        if len(seq) == len(target) and sid not in hits:
            diffs = sum(1 for a, b in zip(seq, target) if a != b)
            if diffs == 1:
                diff_pos = next(i for i, (a,b) in enumerate(zip(seq, target)) if a != b)
                near.append((sid, seq, diff_pos, seq[diff_pos]))
    for sid, seq, pos, diff_sign in near:
        m = meta.get(sid, {})
        out(f"  seal {sid} | pos {pos}: {target[pos]}->{diff_sign} | "
            f"{m.get('site','?')} | {m.get('animal','?')} | {'->'.join(seq)}")

    return hits


# ===================================================================
# IF77 — G700 VS G740 HEADER COMPETITION
# ===================================================================
def if77(inscriptions, meta):
    hr(); out("IF77 :: G700 VS G740 HEADER COMPETITION"); hr()
    out("Question: Do the audit header (G700) and commerce header (G740)\n"
        "ever co-occur? Which domains does each dominate?\n")

    g700_sids = set(sid for sid, seq in inscriptions.items() if "G700" in seq)
    g740_sids = set(sid for sid, seq in inscriptions.items() if "G740" in seq)
    both_sids = g700_sids & g740_sids
    g700_only = g700_sids - g740_sids
    g740_only = g740_sids - g700_sids

    out(f"G700 only: {len(g700_only)}")
    out(f"G740 only: {len(g740_only)}")
    out(f"BOTH: {len(both_sids)}")
    out(f"Neither: {len(inscriptions) - len(g700_sids | g740_sids)}")

    # Co-occurrence examples
    if both_sids:
        out(f"\n[CO-OCCURRENCE] Inscriptions with BOTH G700 and G740:")
        for sid in sorted(both_sids)[:10]:
            m = meta.get(sid, {})
            out(f"  seal {sid} | {m.get('site','?'):>14} | "
                f"{m.get('material','?'):>12} | {m.get('animal','?'):>14} | "
                f"{'->'.join(inscriptions[sid])}")

    # Domain comparison
    for label, sids in [("G700-only", g700_only), ("G740-only", g740_only),
                         ("BOTH", both_sids)]:
        if not sids: continue
        out(f"\n--- {label} ({len(sids)} objects) ---")
        animals = Counter(meta[sid]["animal"] for sid in sids if sid in meta)
        mats = Counter(meta[sid]["material"] for sid in sids if sid in meta)
        sites = Counter(meta[sid]["site"] for sid in sids if sid in meta)
        icon = Counter(meta[sid]["has_icon"] for sid in sids if sid in meta)
        out(f"  Has icon: {icon.get(True,0)}/{len(sids)} "
            f"({icon.get(True,0)/len(sids)*100:.1f}%)")
        out(f"  Animals: {dict(animals.most_common(5))}")
        out(f"  Materials: {dict(mats.most_common(5))}")
        out(f"  Sites: {dict(sites.most_common(5))}")

    # Position test: is G700 first-position like G740?
    out(f"\n[POSITIONAL TEST]")
    g700_first = sum(1 for sid in g700_sids
                     if inscriptions[sid][0] == "G700")
    g740_first = sum(1 for sid in g740_sids
                     if inscriptions[sid][0] == "G740")
    out(f"  G700 at position 0: {g700_first}/{len(g700_sids)} "
        f"({g700_first/len(g700_sids)*100:.1f}%)" if g700_sids else "")
    out(f"  G740 at position 0: {g740_first}/{len(g740_sids)} "
        f"({g740_first/len(g740_sids)*100:.1f}%)" if g740_sids else "")

    return g700_only, g740_only, both_sids


# ===================================================================
# IF78 — 29-COPY UNICORN DEFAULT
# ===================================================================
def if78(inscriptions, meta):
    hr(); out("IF78 :: 29-COPY UNICORN DEFAULT — THE INDUS STANDARD UNIT"); hr()
    target = ("G520", "G240", "G2", "G405", "G501")
    target_str = "->".join(target)
    out(f"Formula: {target_str}\n")

    hits = [sid for sid, seq in inscriptions.items() if tuple(seq) == target]
    out(f"Exact matches: {len(hits)}")

    if hits:
        sites = Counter(meta[sid]["site"] for sid in hits if sid in meta)
        mats = Counter(meta[sid]["material"] for sid in hits if sid in meta)
        animals = Counter(meta[sid]["animal"] for sid in hits if sid in meta)

        out(f"  Sites: {dict(sites.most_common())}")
        out(f"  Materials: {dict(mats.most_common())}")
        out(f"  Animals: {dict(animals.most_common())}")

        # Sign-by-sign
        strokes = CONFIG["stroke_signs"]
        out(f"\n[SIGN ANALYSIS]")
        out(f"  G520: header/opener")
        out(f"  G240: content field")
        out(f"  G2: numeral (stroke) — the settlement unit (IF74)")
        out(f"  G405: content field")
        out(f"  G501: terminal/closer?")

        # Is G501 a closer? Check its positional profile
        g501_positions = []
        g501_total = 0
        for sid, seq in inscriptions.items():
            for i, g in enumerate(seq):
                if g == "G501":
                    g501_total += 1
                    g501_positions.append(i / (len(seq)-1) if len(seq) > 1 else 0)
        last_pct = sum(1 for p in g501_positions if p >= 0.9) / len(g501_positions) * 100 if g501_positions else 0
        out(f"\n  G501 corpus occurrences: {g501_total}")
        out(f"  G501 in last position (>=0.9): {last_pct:.1f}%")

        # Is G520 a header? Check its positional profile
        g520_first = sum(1 for sid, seq in inscriptions.items()
                        if "G520" in seq and seq[0] == "G520")
        g520_total = sum(1 for sid, seq in inscriptions.items()
                        if "G520" in seq)
        out(f"  G520 at position 0: {g520_first}/{g520_total} "
            f"({g520_first/g520_total*100:.1f}%)" if g520_total else "")

    # Variants — formulas that share 4/5 signs with the default
    out(f"\n[VARIANTS] Formulas differing by 1 sign:")
    variants = []
    for sid, seq in inscriptions.items():
        if len(seq) == len(target) and tuple(seq) != target:
            diffs = sum(1 for a, b in zip(seq, target) if a != b)
            if diffs == 1:
                pos = next(i for i, (a,b) in enumerate(zip(seq, target)) if a != b)
                variants.append((sid, seq, pos, seq[pos]))

    var_groups = Counter((v[2], v[3]) for v in variants)
    for (pos, sign), count in var_groups.most_common():
        out(f"  pos {pos}: {target[pos]}->{sign} x{count}")

    return hits


# ===================================================================
# IF79 — COMPLETENESS ENTROPY FILTER
# ===================================================================
def if79(inscriptions, meta):
    hr(); out("IF79 :: COMPLETENESS FILTER — DO FRAGMENTS DISTORT ENTROPY?"); hr()
    out("Question: Does filtering out fragmentary inscriptions change\n"
        "the entropy profile?\n")

    complete_vals = Counter(meta[sid]["complete"] for sid in inscriptions if sid in meta)
    out(f"Completeness distribution: {dict(complete_vals.most_common())}")

    groups = {}
    for sid, seq in inscriptions.items():
        comp = meta.get(sid, {}).get("complete", "?")
        if comp not in groups: groups[comp] = []
        groups[comp].append((sid, seq))

    out(f"\n{'Status':>12}  {'N':>6}  {'H2':>8}  {'Tokens':>8}  {'Vocab':>6}")
    for status in sorted(groups.keys()):
        items = groups[status]
        if len(items) < 10: continue
        h2 = compute_h2(items)
        tokens = sum(len(seq) for _, seq in items)
        vocab = len(set(g for _, seq in items for g in seq))
        out(f"{status:>12}  {len(items):>6}  {h2:>8.3f}  {tokens:>8}  {vocab:>6}")

    # Key comparison: complete vs incomplete
    complete = [(sid, seq) for sid, seq in inscriptions.items()
                if meta.get(sid, {}).get("complete") in ("C", "c", "Complete")]
    incomplete = [(sid, seq) for sid, seq in inscriptions.items()
                  if meta.get(sid, {}).get("complete") in ("I", "i", "Incomplete")]

    if complete and incomplete:
        h2_c = compute_h2(complete)
        h2_i = compute_h2(incomplete)
        out(f"\n  Complete H2: {h2_c:.3f} (n={len(complete)})")
        out(f"  Incomplete H2: {h2_i:.3f} (n={len(incomplete)})")
        out(f"  Delta: {h2_i - h2_c:+.3f}")
    elif not incomplete:
        out(f"\n  No 'Incomplete' marked inscriptions found.")
        out(f"  Checking for other completeness markers...")
        # Maybe the field uses different values
        for val, items in sorted(groups.items(), key=lambda x: -len(x[1])):
            out(f"    '{val}': {len(items)} inscriptions")

    return groups


# ===================================================================
# IF80 — POSITIONAL GRAMMAR
# ===================================================================
def if80(inscriptions, meta):
    hr(); out("IF80 :: POSITIONAL GRAMMAR — FIRST/LAST/MEDIAL-ONLY SIGNS"); hr()
    out("Question: Which signs are structurally locked to specific positions?\n")

    first_count = Counter()
    last_count = Counter()
    medial_count = Counter()
    any_count = Counter()

    for sid, seq in inscriptions.items():
        if len(seq) < 2: continue
        first_count[seq[0]] += 1
        last_count[seq[-1]] += 1
        for g in seq[1:-1]:
            medial_count[g] += 1
        for g in seq:
            any_count[g] += 1

    # Classify signs by dominant position
    out(f"[FIRST-DOMINANT] Signs appearing >70% at position 0:")
    first_dominant = []
    for sign in any_count:
        if any_count[sign] < 5: continue
        total = any_count[sign]
        first_pct = first_count.get(sign, 0) / total * 100
        if first_pct > 70:
            first_dominant.append((sign, first_pct, total,
                                   first_count.get(sign,0)))
    first_dominant.sort(key=lambda x: -x[1])
    for sign, pct, total, fc in first_dominant[:15]:
        out(f"  {sign:>6}: {pct:.1f}% first ({fc}/{total})")

    out(f"\n[LAST-DOMINANT] Signs appearing >70% at final position:")
    last_dominant = []
    for sign in any_count:
        if any_count[sign] < 5: continue
        total = any_count[sign]
        last_pct = last_count.get(sign, 0) / total * 100
        if last_pct > 70:
            last_dominant.append((sign, last_pct, total,
                                  last_count.get(sign,0)))
    last_dominant.sort(key=lambda x: -x[1])
    for sign, pct, total, lc in last_dominant[:15]:
        out(f"  {sign:>6}: {pct:.1f}% last ({lc}/{total})")

    out(f"\n[MEDIAL-DOMINANT] Signs appearing >70% in middle positions:")
    medial_dominant = []
    for sign in any_count:
        if any_count[sign] < 10: continue
        total = any_count[sign]
        med_pct = medial_count.get(sign, 0) / total * 100
        if med_pct > 70:
            medial_dominant.append((sign, med_pct, total,
                                    medial_count.get(sign,0)))
    medial_dominant.sort(key=lambda x: -x[1])
    for sign, pct, total, mc in medial_dominant[:15]:
        out(f"  {sign:>6}: {pct:.1f}% medial ({mc}/{total})")

    # Exclusive signs (100% one position)
    out(f"\n[POSITIONALLY EXCLUSIVE] Signs at 100% one position (n>=5):")
    for sign in any_count:
        if any_count[sign] < 5: continue
        total = any_count[sign]
        if first_count.get(sign, 0) == total:
            out(f"  {sign:>6}: 100% FIRST (n={total})")
        elif last_count.get(sign, 0) == total:
            out(f"  {sign:>6}: 100% LAST (n={total})")

    # Summary counts
    out(f"\n[SUMMARY]")
    out(f"  First-dominant (>70%) signs: {len(first_dominant)}")
    out(f"  Last-dominant (>70%) signs: {len(last_dominant)}")
    out(f"  Medial-dominant (>70%) signs: {len(medial_dominant)}")

    return first_dominant, last_dominant, medial_dominant


def main():
    path = resolve_data_path(sys.argv[1] if len(sys.argv) > 1 else None)
    hr("#"); out("KARP MDP :: PUSH TO 90 :: Glass Box (IF75-IF80)"); hr("#")
    con = load(path); inscriptions, meta = build_corpus(con)
    if75(inscriptions, meta)
    if76(inscriptions, meta)
    if77(inscriptions, meta)
    if78(inscriptions, meta)
    if79(inscriptions, meta)
    if80(inscriptions, meta)
    hr("#"); out("RUN COMPLETE — Push to 90: IF75-IF80."); hr("#")
    with open(CONFIG["report_path"], "w", encoding="utf-8") as f:
        f.write("\n".join(TEE))
    print(f"\nReport written to {CONFIG['report_path']}")

if __name__ == "__main__": main()
