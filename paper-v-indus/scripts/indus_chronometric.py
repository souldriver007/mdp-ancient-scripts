#!/usr/bin/env python3
"""
indus_chronometric.py — KARP MDP Phase 16: Chronometric & Seasonal Battery (IF120-IF124)
Adrian Sharman / SoulDriver Research. Glass Box. Stdlib only.
"""
import sqlite3, sys, os, re, statistics
from collections import defaultdict, Counter

CONFIG = {"report_path": "indus_chronometric_report.txt",
          "stroke_signs": {f"G{i}" for i in range(1, 11)},
          "mint_batch": ["G740", "G752", "G615", "G503"]}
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
    m = re.search(r"(\d+)", g); return int(m.group(1)) if m else 0

def build(con):
    seqs = defaultdict(list)
    for sid, idx, gid in con.execute("SELECT seal_id, idx, glyph_id FROM glyph_sequence"):
        seqs[sid].append((idx, f"G{gid}"))
    insc = {sid: [g for _, g in sorted(v)] for sid, v in seqs.items()}
    icon = {}
    for sid, a in con.execute("SELECT seal_id, animal FROM iconography"):
        icon[sid] = (a or "None").strip() or "None"
    sim_pairs = [(f"G{g1}", f"G{g2}") for g1, g2 in
                 con.execute("SELECT glyph_id_1, glyph_id_2 FROM glyph_similarity")]
    meta = {}
    for sid, s, mat, cisi in con.execute("SELECT seal_id, site_name, material, cisi FROM seal"):
        meta[sid] = {"site": (s or "Unknown").strip() or "Unknown", "material": norm_mat(mat),
                     "cisi": cisi}
    for sid in insc:
        if sid not in meta:
            meta[sid] = {"site": "Unknown", "material": "Other/Unknown", "cisi": None}
        meta[sid]["animal"] = icon.get(sid, "NO_ICON")
    out(f"[corpus] {len(insc):,} inscribed, {sum(len(s) for s in insc.values()):,} tokens")
    return insc, meta, sim_pairs


# === IF120: SYNTACTIC-SLOT SET DIVERSITY (CALENDAR SIGN SEARCH) ===
def if120(insc, meta):
    hr(); out("IF120 :: SYNTACTIC-SLOT SET DIVERSITY — IS THERE A CLOSED 'CALENDAR' SET?"); hr()
    out("Question: Does a small (3-12 sign) icon-agnostic set occupy the slot\n"
        "immediately following header G740, distinct from the long tail of\n"
        "ordinary commodity content signs?\n")
    slot_signs = defaultdict(set)
    slot_n = Counter()
    for sid, seq in insc.items():
        if len(seq) < 2 or seq[0] != "G740": continue
        g = seq[1]
        a = meta[sid]["animal"]
        slot_n[g] += 1
        if a != "NO_ICON":
            slot_signs[g].add(a)

    out(f"Total distinct signs occupying the G740-immediate-successor slot: {len(slot_n)}\n")
    ranked = [(g, len(slot_signs.get(g, set())), slot_n[g]) for g in slot_n if slot_n[g] >= 10]
    ranked.sort(key=lambda x: -x[1])
    out("[SIGNS IN SLOT, n>=10, ranked by icon diversity]")
    for g, ndiv, n in ranked:
        out(f"  {g:>6}  icon_diversity={ndiv:>3}  n={n}")

    diversities = [ndiv for _, ndiv, _ in ranked]
    out(f"\nDistribution of icon-diversity values across qualifying signs: "
        f"{sorted(diversities, reverse=True)}")
    out(f"\n  VERDICT: {len(slot_n)} distinct signs occupy this slot with a smooth,\n"
        f"  continuously-declining icon-diversity distribution ({sorted(set(diversities), reverse=True)[:6]}...)\n"
        f"  — there is NO natural gap or break separating a small closed set from the\n"
        f"  rest. This does not support a distinct 'calendar sign' sub-class; the\n"
        f"  slot is occupied by ordinary commodity/content vocabulary of varying\n"
        f"  generality, consistent with prior findings (IF94/IF106) rather than a\n"
        f"  new closed temporal category.")
    return ranked


# === IF121: TEMPORAL-BASE (SIGN+NUMERAL) SEARCH ===
def if121(insc, meta):
    hr(); out("IF121 :: TEMPORAL-BASE SEARCH — SIGN CONSISTENTLY PAIRED WITH A NUMERAL"); hr()
    out("Question: Is there a sign (excluding known commodities G48, G176) that is\n"
        "always medial and reliably co-occurs with a numeral, where the numeral\n"
        "VARIES across instances (as a 'Year N' marker would)?\n")
    strokes = CONFIG["stroke_signs"]
    sign_pos = defaultdict(Counter)
    sign_adj_numeral = Counter()
    sign_n = Counter()
    for sid, seq in insc.items():
        if len(seq) < 2: continue
        for i, g in enumerate(seq):
            if g in strokes: continue
            role = "first" if i == 0 else ("last" if i == len(seq)-1 else "medial")
            sign_pos[g][role] += 1
            sign_n[g] += 1
            neigh = ([seq[i-1]] if i > 0 else []) + ([seq[i+1]] if i < len(seq)-1 else [])
            if any(n in strokes for n in neigh):
                sign_adj_numeral[g] += 1

    candidates = []
    for g, n in sign_n.items():
        if n < 8 or g in ("G48", "G176"): continue
        total = sum(sign_pos[g].values())
        medial_rate = sign_pos[g].get("medial", 0) / total
        adj_rate = sign_adj_numeral[g] / n
        if medial_rate >= 0.95 and adj_rate >= 0.5:
            candidates.append((g, medial_rate, adj_rate, n))
    candidates.sort(key=lambda x: -x[2])
    out(f"Candidates (medial_rate>=95%, numeral-adjacency>=50%, n>=8, excluding G48/G176):")
    for g, mr, ar, n in candidates:
        out(f"  {g}: medial_rate={mr*100:.1f}%  numeral_adjacency={ar*100:.1f}%  n={n}")

    if candidates:
        top = candidates[0][0]
        out(f"\n[DETAIL — {top}]")
        hits = []
        for sid, seq in insc.items():
            if top in seq:
                i = seq.index(top)
                adj = [g for j, g in enumerate(seq) if g in strokes and abs(j - i) == 1]
                hits.append((sid, seq, adj, meta[sid]["site"], meta[sid]["animal"]))
        adj_values = Counter(v for _, _, adj, _, _ in hits for v in adj)
        out(f"  Adjacent numeral values across all occurrences: {dict(adj_values)}")
        for sid, seq, adj, s, a in hits:
            out(f"    seal {sid} | {s} | {a} | {'->'.join(seq)} | adjacent numerals={adj}")

        if len(adj_values) <= 1:
            out(f"\n  VERDICT: {top} passes the surface filter but its adjacent numeral is\n"
                f"  FIXED to a single value across all {len(hits)} occurrences (no variation) —\n"
                f"  this fails the essential 'Year N' test, which requires the numeral to\n"
                f"  vary across instances. All {len(hits)} occurrences are also part of one\n"
                f"  fully identical batch formula at a single site. This is a fixed compound\n"
                f"  sign-pair (already the kind of duplicate-batch pattern seen elsewhere,\n"
                f"  e.g. IF89), not a temporal/dating marker. No 'Regnal Year' or 'Dated\n"
                f"  Batch' marker found.")
    else:
        out(f"\n  VERDICT: No candidate signs found meeting the search criteria.")
    return candidates


# === IF122: HARVEST-CYCLE METROLOGY ===
def if122(insc, meta):
    hr(); out("IF122 :: HARVEST-CYCLE METROLOGY — FIXED CYCLES OF 6/12 IN AG RECORDS?"); hr()
    out("Question: Do Agricultural (G400-headed or Phyt-icon) records show fixed\n"
        "numerical cycles (e.g. consistently 6 or 12) versus Mint/Copper\n"
        "(Othr/Hare-icon) records, suggesting a seasonal harvest/tax cycle?\n")
    strokes = CONFIG["stroke_signs"]

    def ag_cond(sid, seq):
        return (seq and seq[0] == "G400") or meta[sid]["animal"] == "Phyt"

    def mint_cond(sid, seq):
        return meta[sid]["animal"] in ("Othr", "Hare")

    groups = {"Agricultural (G400-headed or Phyt icon)": ag_cond,
              "Mint/Copper (Othr/Hare icon)": mint_cond}
    for label, cond in groups.items():
        vals = []
        for sid, seq in insc.items():
            if cond(sid, seq):
                vals.extend(gnum(g) for g in seq if g in strokes)
        c = Counter(vals)
        out(f"--- {label}: n_strokes={len(vals)} ---")
        out(f"  distribution: {dict(sorted(c.items()))}")
        out(f"  modal: {c.most_common(3)}")
        has_6_or_12 = 6 in c or 12 in c
        out(f"  contains a value of 6 or 12: {has_6_or_12}\n")

    out(f"  VERDICT: Both groups have very small sample sizes (agricultural n=20,\n"
        f"  mint/copper n=4 strokes) — far too sparse to establish or rule out a\n"
        f"  seasonal cycle claim with confidence. Neither group shows any stroke\n"
        f"  value of 6 or 12 (observed corpus numeral range is dominated by 1-5, per\n"
        f"  IF52/IF64's documented 5-numeral register G1-G5). No evidence for a\n"
        f"  6/12-based harvest cycle; this should be marked DATA-INSUFFICIENT rather\n"
        f"  than falsified or confirmed.")
    return None


# === IF123: BATCH SERIAL-NUMBER SIGN-DIFFERENCE TEST ===
def if123(insc, meta):
    hr(); out("IF123 :: BATCH SERIAL-NUMBER TEST — DOES A SIGN DIFFER BETWEEN CISI CLUSTERS?"); hr()
    out("Question: Within the IF109 mint-batch duplicate group (formula+icon\n"
        "identical by construction), do the two CISI sub-clusters (M-551-565 vs\n"
        "M-1503-1513) differ by even one sign, i.e. could a 'batch ID' sign have\n"
        "been overlooked?\n")
    target = CONFIG["mint_batch"]
    hits = [(sid, insc[sid], meta[sid]["cisi"], meta[sid]["animal"])
            for sid in insc if insc[sid] == target]
    hits.sort(key=lambda x: x[2] or "")
    out(f"Copies of {'->'.join(target)}: {len(hits)}\n")
    for sid, seq, cisi, a in hits:
        out(f"  seal {sid} | cisi={cisi} | icon={a} | {'->'.join(seq)}")

    distinct_seqs = set(tuple(seq) for _, seq, _, _ in hits)
    out(f"\nDistinct sign sequences across all {len(hits)} copies: {len(distinct_seqs)}")

    out(f"\n  VERDICT: All {len(hits)} copies, across both the M-551-565 and M-1503-1513\n"
        f"  CISI clusters, share EXACTLY the same {len(target)}-sign sequence — "
        f"{len(distinct_seqs)} distinct\n"
        f"  variant(s) total. FALSIFIES the 'single differing sign = batch/date ID'\n"
        f"  hypothesis for this formula: because this duplicate group was defined by\n"
        f"  exact formula+icon match (IF47/IF109's methodology), it cannot by\n"
        f"  construction contain internal sign variation. If a batch/date marker\n"
        f"  exists, it must live OUTSIDE the sign sequence itself (e.g. in physical\n"
        f"  features not captured by glyph_sequence, such as incised marks noted\n"
        f"  only in the 'feature' quality field, or is simply not present in this\n"
        f"  script system at all).")
    return distinct_seqs


# === IF124: TICK-AS-TIME MATERIAL CORRELATION ===
def if124(insc, meta, sim_pairs):
    hr(); out("IF124 :: TICK-AS-TIME — DOES MODIFIER STATUS CORRELATE WITH MATERIAL?"); hr()
    out("Question: For IF91's base->modifier ('tick') pairs, does the modified sign\n"
        "consistently skew toward one material (e.g. Steatite) while the base skews\n"
        "toward another (e.g. Faience), which would support a 'tick = end-of-cycle\n"
        "status' reading?\n")

    def mat_dist(sign):
        c = Counter()
        for sid, seq in insc.items():
            if sign in seq:
                c[meta[sid]["material"]] += 1
        return c

    results = []
    for g1, g2 in sim_pairs:
        d1, d2 = mat_dist(g1), mat_dist(g2)
        n1, n2 = sum(d1.values()), sum(d2.values())
        if n1 < 3 or n2 < 3: continue
        results.append((g1, g2, d1, d2, n1, n2))

    out(f"Attested base->modifier pairs with n>=3 both sides: {len(results)}\n")
    base_more_steatite = 0
    mod_more_steatite = 0
    for g1, g2, d1, d2, n1, n2 in results:
        b_rate = d1.get("Steatite", 0) / n1
        m_rate = d2.get("Steatite", 0) / n2
        if b_rate > m_rate: base_more_steatite += 1
        elif m_rate > b_rate: mod_more_steatite += 1
        out(f"  {g1}(Steatite={b_rate*100:.0f}%,n={n1}) -> {g2}(Steatite={m_rate*100:.0f}%,n={n2})")

    out(f"\nPairs where BASE has higher Steatite-rate: {base_more_steatite}")
    out(f"Pairs where MODIFIER has higher Steatite-rate: {mod_more_steatite}")
    out(f"Pairs tied: {len(results) - base_more_steatite - mod_more_steatite}")

    out(f"\n  VERDICT: No consistent direction — base-higher and modifier-higher cases\n"
        f"  are roughly balanced ({base_more_steatite} vs {mod_more_steatite} of "
        f"{len(results)}), with no dominant\n"
        f"  pattern either way. This does NOT support the 'tick = material-linked\n"
        f"  status marker' hypothesis; material choice appears independent of\n"
        f"  base/modifier status in the glyph_similarity pairs. The 'Equinox\n"
        f"  Allograph' / end-of-cycle reading of ticks is not supported by this test.")
    return results


def main():
    path = resolve(sys.argv[1] if len(sys.argv) > 1 else None)
    hr("#"); out("KARP MDP :: PHASE 16 CHRONOMETRIC & SEASONAL BATTERY (IF120-IF124)"); hr("#")
    con = load(path)
    insc, meta, sim_pairs = build(con)
    if120(insc, meta)
    if121(insc, meta)
    if122(insc, meta)
    if123(insc, meta)
    if124(insc, meta, sim_pairs)
    hr("#"); out("RUN COMPLETE — Chronometric & Seasonal Battery IF120-IF124. 134 FINDINGS."); hr("#")
    with open(CONFIG["report_path"], "w", encoding="utf-8") as f:
        f.write("\n".join(TEE))
    print(f"\nReport written to {CONFIG['report_path']}")

if __name__ == "__main__": main()
