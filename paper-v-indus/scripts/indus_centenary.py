#!/usr/bin/env python3
"""
indus_centenary.py — KARP MDP Centenary Battery (IF81-IF90)
Adrian Sharman / SoulDriver Research. Glass Box. Stdlib only.
"""
import sqlite3, sys, os, math, re
from collections import defaultdict, Counter

CONFIG = {"report_path": "indus_centenary_report.txt",
          "stroke_signs": {f"G{i}" for i in range(1, 11)},
          "closers": {"G817","G820","G861"}}
TEE = []
def out(line=""): print(line); TEE.append(str(line))
def hr(char="=", width=78): out(char * width)
DEFAULT_PATHS = [os.path.join("data","indus.db"),
                 os.path.join("Karp_Indus_Graph","data","indus.db"), "indus.db"]

def resolve(cli):
    for p in ([cli] if cli else DEFAULT_PATHS):
        if p and os.path.exists(p): return p
    sys.exit("FATAL: indus.db not found.")

def load(path):
    src = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    con = sqlite3.connect(":memory:"); src.backup(con); src.close()
    out(f"[load] {os.path.getsize(path):,} bytes -> memory"); return con

def norm_mat(m):
    m = (m or "").strip().lower()
    for k in ("steatite","faience","copper","clay","terracotta","ivory","silver",
              "gold","agate","bone","shell","stoneware","paste","limestone"):
        if k in m: return k.capitalize()
    return "Other/Unknown"

def gnum(g):
    m = re.search(r"(\d+)", g); return int(m.group(1)) if m else -1

def build(con):
    seqs = defaultdict(list)
    for sid, idx, gid in con.execute("SELECT seal_id, idx, glyph_id FROM glyph_sequence"):
        seqs[sid].append((idx, f"G{gid}"))
    insc = {sid: [g for _, g in sorted(v)] for sid, v in seqs.items()}
    icon = {}
    for sid, a in con.execute("SELECT seal_id, animal FROM iconography"):
        icon[sid] = (a or "None").strip() or "None"
    sim_pairs = []
    for g1, g2 in con.execute("SELECT glyph_id_1, glyph_id_2 FROM glyph_similarity"):
        sim_pairs.append((f"G{g1}", f"G{g2}"))
    meta = {}
    for sid, site, mat in con.execute("SELECT seal_id, site_name, material FROM seal"):
        meta[sid] = {"site":(site or "Unknown").strip() or "Unknown",
                     "material":norm_mat(mat), "animal":icon.get(sid,"NO_ICON"),
                     "has_icon":sid in icon}
    for sid in list(insc):
        if sid not in meta:
            meta[sid] = {"site":"Unknown","material":"Other/Unknown",
                         "animal":icon.get(sid,"NO_ICON"),"has_icon":sid in icon}
    out(f"[corpus] {len(insc):,} inscribed, {sum(len(s) for s in insc.values()):,} tokens, "
        f"{len(sim_pairs)} similarity pairs")
    return insc, meta, sim_pairs


# === IF81: METROLOGICAL CHECKSUM ===
def if81(insc, meta):
    hr(); out("IF81 :: METROLOGICAL CHECKSUM — DO STROKE SUMS BALANCE?"); hr()
    out("Question: In inscriptions with 2+ strokes before a closer,\n"
        "does the final stroke = sum of preceding strokes?\n")
    strokes = CONFIG["stroke_signs"]; closers = CONFIG["closers"]
    checksums = 0; tested = 0; examples = []
    for sid, seq in insc.items():
        # Find all strokes and their positions
        stroke_positions = [(i, gnum(g)) for i, g in enumerate(seq) if g in strokes]
        if len(stroke_positions) < 2: continue
        # Find closer position
        closer_pos = None
        for i, g in enumerate(seq):
            if g in closers: closer_pos = i; break
        if closer_pos is None: continue
        # Get strokes before closer
        before = [(p, v) for p, v in stroke_positions if p < closer_pos]
        if len(before) < 2: continue
        tested += 1
        pre_sum = sum(v for _, v in before[:-1])
        last_val = before[-1][1]
        if pre_sum == last_val:
            checksums += 1
            if len(examples) < 10:
                examples.append((sid, seq, before, pre_sum, last_val))

    out(f"Inscriptions with 2+ strokes before closer: {tested}")
    out(f"Checksum matches (sum of preceding = final): {checksums}")
    out(f"Checksum rate: {checksums/tested*100:.1f}%" if tested else "N/A")

    if examples:
        out(f"\n[CHECKSUM EXAMPLES]")
        for sid, seq, before, ps, lv in examples:
            stroke_str = " + ".join(f"G{v}" for _, v in before[:-1])
            out(f"  seal {sid} | {stroke_str} = G{lv} (sum={ps}) | {'->'.join(seq)}")

    # Compare to chance expectation
    if tested > 0:
        # Under null: random stroke in range 1-10, P(match) ≈ variable
        out(f"\n  Expected by chance: ~10% (1/10 for uniform random)")
        actual = checksums / tested * 100
        if actual > 20:
            out(f"  VERDICT: Checksum rate {actual:.1f}% — SIGNIFICANTLY above chance.")
        elif actual > 12:
            out(f"  VERDICT: Checksum rate {actual:.1f}% — slightly above chance, suggestive.")
        else:
            out(f"  VERDICT: Checksum rate {actual:.1f}% — at or below chance. No checksum logic detected.")
    return checksums, tested


# === IF82: HEADER-MEDIAL LOCKING ===
def if82(insc, meta):
    hr(); out("IF82 :: HEADER-MEDIAL LOCKING — G700 vs G740 COMMODITY DOMAINS"); hr()
    out("Question: Which medial signs are locked to which header?\n")
    g700_medials = Counter(); g740_medials = Counter()
    g700_n = g740_n = 0
    for sid, seq in insc.items():
        if len(seq) < 3: continue
        if seq[0] == "G700":
            g700_n += 1
            for g in seq[1:-1]: g700_medials[g] += 1
        elif seq[0] == "G740":
            g740_n += 1
            for g in seq[1:-1]: g740_medials[g] += 1
    out(f"G700-headed inscriptions: {g700_n}")
    out(f"G740-headed inscriptions: {g740_n}")
    # Find exclusive medials
    g700_exclusive = {g for g in g700_medials if g not in g740_medials and g700_medials[g] >= 3}
    g740_exclusive = {g for g in g740_medials if g not in g700_medials and g740_medials[g] >= 3}
    out(f"\n[G700-EXCLUSIVE medials] (n>=3, never under G740):")
    for g in sorted(g700_exclusive, key=lambda x: -g700_medials[x]):
        out(f"  {g}: {g700_medials[g]} occurrences")
    out(f"\n[G740-EXCLUSIVE medials] (n>=3, never under G700):")
    for g in sorted(g740_exclusive, key=lambda x: -g740_medials[x])[:15]:
        out(f"  {g}: {g740_medials[g]} occurrences")
    # Enrichment for shared signs
    out(f"\n[ENRICHMENT] Signs appearing under both headers:")
    shared = set(g700_medials) & set(g740_medials)
    enriched = []
    for g in shared:
        if g700_medials[g] < 3 and g740_medials[g] < 3: continue
        r700 = g700_medials[g] / sum(g700_medials.values())
        r740 = g740_medials[g] / sum(g740_medials.values())
        ratio = r700 / r740 if r740 > 0 else float('inf')
        if ratio > 3 or ratio < 0.33:
            enriched.append((g, ratio, g700_medials[g], g740_medials[g]))
    enriched.sort(key=lambda x: -x[1])
    out(f"  {'Sign':>6}  {'G700/G740':>10}  {'G700 count':>10}  {'G740 count':>10}")
    for g, ratio, c700, c740 in enriched[:15]:
        out(f"  {g:>6}  {ratio:>10.2f}x  {c700:>10}  {c740:>10}")
    out(f"\nSUMMARY: {len(g700_exclusive)} G700-exclusive, {len(g740_exclusive)} G740-exclusive, "
        f"{len(enriched)} differentially enriched (>3x or <0.33x).")
    return g700_exclusive, g740_exclusive


# === IF83: G347 CONSORTIUM HIERARCHY ===
def if83(insc, meta):
    hr(); out("IF83 :: G347 CONSORTIUM — WHAT PRECEDES THE JOINT MARKER?"); hr()
    out("Question: Does G347 always follow a specific pattern?\n")
    hits = []
    for sid, seq in insc.items():
        if "G347" not in seq: continue
        pos = seq.index("G347")
        m = meta.get(sid, {})
        pre = seq[:pos] if pos > 0 else []
        post = seq[pos+1:] if pos < len(seq)-1 else []
        hits.append((sid, seq, pos, pre, post, m))
    out(f"Inscriptions containing G347: {len(hits)}")
    out(f"\n[ALL G347 INSCRIPTIONS]")
    for sid, seq, pos, pre, post, m in hits:
        out(f"  seal {sid:>5} | {m.get('site','?'):>14} | {m.get('material','?'):>12} | "
            f"{m.get('animal','?'):>14} | {'->'.join(seq)} | G347 at pos {pos}")
    pre_signs = Counter(seq[pos-1] for sid, seq, pos, _, _, _ in hits if pos > 0)
    post_signs = Counter(seq[pos+1] for sid, seq, pos, _, _, _ in hits if pos < len(seq)-1)
    out(f"\n[PREDECESSORS to G347]: {dict(pre_signs.most_common())}")
    out(f"[SUCCESSORS to G347]:  {dict(post_signs.most_common())}")
    # Position analysis
    last_pct = sum(1 for _, seq, pos, _, _, _ in hits if pos == len(seq)-1) / len(hits) * 100 if hits else 0
    out(f"\nG347 at LAST position: {last_pct:.1f}%")
    return hits


# === IF84: WEIGHTED ALLOGRAPH AUDIT ===
def if84(insc, meta, sim_pairs):
    hr(); out("IF84 :: WEIGHTED ALLOGRAPH AUDIT — N-WEIGHTED SHIFT TEST"); hr()
    out("Question: Do visually similar sign pairs shift animal/site\n"
        "at rates above chance, accounting for sample size?\n")
    out(f"Similarity pairs from glyph_similarity table: {len(sim_pairs)}")
    # For each pair, find primary animal and primary site
    def primary(sign):
        animals = Counter(); sites = Counter(); total = 0
        for sid, seq in insc.items():
            if sign in seq:
                total += 1
                animals[meta[sid]["animal"]] += 1
                sites[meta[sid]["site"]] += 1
        if not animals: return None, None, 0
        return animals.most_common(1)[0][0], sites.most_common(1)[0][0], total

    tested = 0; animal_shifts = 0; site_shifts = 0
    n_weighted_animal = 0; n_weighted_site = 0; total_weight = 0
    results = []
    for g1, g2 in sim_pairs:
        a1, s1, n1 = primary(g1)
        a2, s2, n2 = primary(g2)
        if n1 < 1 or n2 < 1: continue
        tested += 1
        min_n = min(n1, n2)
        a_shift = a1 != a2 and a1 is not None and a2 is not None
        s_shift = s1 != s2 and s1 is not None and s2 is not None
        if a_shift: animal_shifts += 1; n_weighted_animal += min_n
        if s_shift: site_shifts += 1; n_weighted_site += min_n
        total_weight += min_n
        results.append((g1, g2, n1, n2, a1, a2, s1, s2, a_shift, s_shift))

    out(f"\nAttested pairs (both signs in corpus): {tested}")
    out(f"Animal shifts: {animal_shifts}/{tested} ({animal_shifts/tested*100:.1f}%)" if tested else "")
    out(f"Site shifts: {site_shifts}/{tested} ({site_shifts/tested*100:.1f}%)" if tested else "")
    if total_weight > 0:
        out(f"\n[N-WEIGHTED]")
        out(f"  N-weighted animal shift: {n_weighted_animal}/{total_weight} "
            f"({n_weighted_animal/total_weight*100:.1f}%)")
        out(f"  N-weighted site shift: {n_weighted_site}/{total_weight} "
            f"({n_weighted_site/total_weight*100:.1f}%)")
    # Show top pairs by N
    out(f"\n[TOP PAIRS by sample size]")
    results.sort(key=lambda x: -(min(x[2],x[3])))
    out(f"  {'G1':>6} {'G2':>6} {'N1':>4} {'N2':>4} {'Animal1':>14} {'Animal2':>14} {'AShift':>7} {'SShift':>7}")
    for g1, g2, n1, n2, a1, a2, s1, s2, ash, ssh in results[:15]:
        out(f"  {g1:>6} {g2:>6} {n1:>4} {n2:>4} {str(a1):>14} {str(a2):>14} "
            f"{'YES' if ash else 'no':>7} {'YES' if ssh else 'no':>7}")
    return animal_shifts, site_shifts, tested


# === IF85: FORMULA DRIFT AT PERIPHERY ===
def if85(insc, meta):
    hr(); out("IF85 :: FORMULA DRIFT — NEAR-MISS UNIVERSAL CONSTANTS AT PERIPHERY"); hr()
    out("Question: Do peripheral sites attempt to replicate Universal Constants\n"
        "but with errors (sign substitutions)?\n")
    peripherals = {"Lothal","Kalibangan","Chanhujo-daro","Nausharo","Banawali","Allahdino","Alamgirpur"}
    hubs = {"Mohenjo-daro","Harappa"}
    # Build hub 3-gram reference
    hub_3g = Counter()
    for sid, seq in insc.items():
        if meta.get(sid,{}).get("site") in hubs:
            for i in range(len(seq)-2):
                hub_3g[tuple(seq[i:i+3])] += 1
    top_hub_3g = set(tg for tg, c in hub_3g.most_common(100))
    out(f"Top 100 hub 3-grams as reference set")
    # Check peripheral inscriptions for edit-distance-1 near-misses
    near_misses = 0; exact_matches = 0; total_periph_3g = 0
    near_examples = []
    for sid, seq in insc.items():
        if meta.get(sid,{}).get("site") not in peripherals: continue
        for i in range(len(seq)-2):
            tg = tuple(seq[i:i+3])
            total_periph_3g += 1
            if tg in top_hub_3g:
                exact_matches += 1
            else:
                # Check edit distance 1 to any top hub 3-gram
                for htg in top_hub_3g:
                    diffs = sum(1 for a, b in zip(tg, htg) if a != b)
                    if diffs == 1:
                        near_misses += 1
                        if len(near_examples) < 10:
                            diff_pos = next(j for j, (a,b) in enumerate(zip(tg, htg)) if a != b)
                            near_examples.append((sid, tg, htg, diff_pos,
                                                  meta.get(sid,{}).get("site","?")))
                        break
    out(f"\nPeripheral 3-grams tested: {total_periph_3g}")
    out(f"Exact hub matches: {exact_matches} ({exact_matches/total_periph_3g*100:.1f}%)" if total_periph_3g else "")
    out(f"Near-misses (edit-distance-1): {near_misses} ({near_misses/total_periph_3g*100:.1f}%)" if total_periph_3g else "")
    if near_examples:
        out(f"\n[NEAR-MISS EXAMPLES] (peripheral 3-gram -> closest hub 3-gram):")
        for sid, ptg, htg, pos, site in near_examples:
            out(f"  seal {sid} | {site} | {'->'.join(ptg)} vs {'->'.join(htg)} | diff at pos {pos}: {ptg[pos]}->{htg[pos]}")
    if total_periph_3g > 0:
        drift_rate = near_misses / total_periph_3g * 100
        out(f"\n  VERDICT: {drift_rate:.1f}% drift rate. {'Significant formula erosion.' if drift_rate > 5 else 'Minimal drift — periphery reproduces hub formulas accurately.'}")
    return exact_matches, near_misses


# === IF86: TWO TEMPLATE SYSTEMS ===
def if86(insc, meta):
    hr(); out("IF86 :: TWO TEMPLATE SYSTEMS — G520/G501 vs G740/G817"); hr()
    sys1 = [(sid,seq) for sid,seq in insc.items() if seq[0]=="G520" and seq[-1]=="G501"]
    sys2 = [(sid,seq) for sid,seq in insc.items() if seq[0]=="G740" and seq[-1] in CONFIG["closers"]]
    out(f"System 1 (G520...G501): {len(sys1)} inscriptions")
    out(f"System 2 (G740...closer): {len(sys2)} inscriptions")
    for label, items in [("System 1", sys1), ("System 2", sys2)]:
        animals = Counter(meta[sid]["animal"] for sid,_ in items)
        sites = Counter(meta[sid]["site"] for sid,_ in items)
        mats = Counter(meta[sid]["material"] for sid,_ in items)
        lens = [len(seq) for _,seq in items]
        out(f"\n  {label}: animals={dict(animals.most_common(3))}, "
            f"sites={dict(sites.most_common(3))}, "
            f"materials={dict(mats.most_common(3))}, "
            f"mean_len={sum(lens)/len(lens):.2f}" if lens else "")
    overlap = set(sid for sid,_ in sys1) & set(sid for sid,_ in sys2)
    out(f"\nOverlap (both systems): {len(overlap)}")
    return len(sys1), len(sys2)


# === IF87: MULTI-SITE DUPLICATE FLOW ===
def if87(insc, meta):
    hr(); out("IF87 :: DUPLICATE FLOW DIRECTION — WHERE DO FORMULAS ORIGINATE?"); hr()
    groups = defaultdict(list)
    for sid, seq in insc.items():
        m = meta.get(sid,{})
        if not m.get("has_icon") or len(seq) < 2: continue
        groups[(tuple(seq), m["animal"])].append(sid)
    multi = {k:v for k,v in groups.items() if len(v)>=2}
    # For multi-site masters, determine which site has more copies
    out(f"Multi-site duplicate masters: {sum(1 for _,v in multi.items() if len(set(meta[s]['site'] for s in v))>1)}")
    origin = Counter()
    for (seq, animal), sids in multi.items():
        sites = Counter(meta[sid]["site"] for sid in sids)
        if len(sites) < 2: continue
        dominant = sites.most_common(1)[0][0]
        origin[dominant] += 1
    out(f"\n[FORMULA ORIGIN] (site with most copies in multi-site groups):")
    for site, c in origin.most_common():
        out(f"  {site:>16}: {c} formulas originate here")
    return origin


# === IF88: G845 BRIDGE CONTEXT ===
def if88(insc, meta):
    hr(); out("IF88 :: G845 BRIDGE — GRAMMATICAL CONNECTOR CONTEXT"); hr()
    pre = Counter(); post = Counter(); hits = 0
    for sid, seq in insc.items():
        for i, g in enumerate(seq):
            if g != "G845": continue
            hits += 1
            if i > 0: pre[seq[i-1]] += 1
            if i < len(seq)-1: post[seq[i+1]] += 1
    out(f"G845 occurrences: {hits}")
    out(f"Predecessors: {dict(pre.most_common(10))}")
    out(f"Successors: {dict(post.most_common(10))}")
    # Is it always between specific sign classes?
    out(f"\nTop bigrams: {pre.most_common(1)[0][0]}->G845->{post.most_common(1)[0][0]}" if pre and post else "")
    return pre, post


# === IF89: KALIBANGAN TERRACOTTA BATCH ===
def if89(insc, meta):
    hr(); out("IF89 :: KALIBANGAN TERRACOTTA BATCH — NON-STANDARD PRODUCTION"); hr()
    target = ("G892","G890","G417","G2","G56","G91")
    hits = [sid for sid, seq in insc.items() if tuple(seq)==target]
    out(f"Formula: {'->'.join(target)}")
    out(f"Copies: {len(hits)}")
    for sid in hits:
        m = meta.get(sid, {})
        out(f"  seal {sid} | {m.get('site','?')} | {m.get('material','?')} | {m.get('animal','?')}")
    # Stroke analysis
    strokes_in = [g for g in target if g in CONFIG["stroke_signs"]]
    out(f"\nStroke signs in formula: {strokes_in}")
    out(f"G417 is deterministic successor to G2 (IF55: P=1.000)")
    return hits


# === IF90: SIGN FUNCTIONAL CENSUS ===
def if90(insc, meta):
    hr(); out("IF90 :: SIGN FUNCTIONAL CENSUS — COMPLETE ROLE CLASSIFICATION"); hr()
    strokes = CONFIG["stroke_signs"]; closers = CONFIG["closers"]
    # Classify every sign by role
    headers = set(); content = set(); numerals = set(); terminals = set()
    first_c = Counter(); last_c = Counter(); med_c = Counter(); any_c = Counter()
    for sid, seq in insc.items():
        if len(seq) < 2: continue
        first_c[seq[0]] += 1; last_c[seq[-1]] += 1
        for g in seq[1:-1]: med_c[g] += 1
        for g in seq: any_c[g] += 1
    for g in any_c:
        if any_c[g] < 5: continue
        fp = first_c.get(g,0)/any_c[g]
        lp = last_c.get(g,0)/any_c[g]
        if g in strokes: numerals.add(g)
        elif g in closers: terminals.add(g)
        elif fp > 0.7: headers.add(g)
        elif lp > 0.7: terminals.add(g)
        else: content.add(g)
    out(f"Headers (>70% first, n>=5): {len(headers)}")
    out(f"  {sorted(headers)[:20]}")
    out(f"Terminals (closers + >70% last, n>=5): {len(terminals)}")
    out(f"  {sorted(terminals)[:20]}")
    out(f"Numerals (G1-G10): {len(numerals)}")
    out(f"  {sorted(numerals)}")
    out(f"Content/Medial (everything else, n>=5): {len(content)}")
    out(f"\nDocument template: [HEADER] [CONTENT...] [NUMERAL] [TERMINAL]")
    out(f"Total classified signs (n>=5): {len(headers)+len(terminals)+len(numerals)+len(content)}")
    out(f"Unclassified (n<5): {len([g for g in any_c if any_c[g]<5])}")
    return headers, content, numerals, terminals


def main():
    path = resolve(sys.argv[1] if len(sys.argv)>1 else None)
    hr("#"); out("KARP MDP :: CENTENARY BATTERY :: Glass Box (IF81-IF90)"); hr("#")
    con = load(path); insc, meta, sim = build(con)
    if81(insc, meta); if82(insc, meta); if83(insc, meta)
    if84(insc, meta, sim); if85(insc, meta); if86(insc, meta)
    if87(insc, meta); if88(insc, meta); if89(insc, meta); if90(insc, meta)
    hr("#"); out("RUN COMPLETE — Centenary Battery IF81-IF90. 100 FINDINGS."); hr("#")
    with open(CONFIG["report_path"], "w", encoding="utf-8") as f:
        f.write("\n".join(TEE))
    print(f"\nReport written to {CONFIG['report_path']}")

if __name__ == "__main__": main()
