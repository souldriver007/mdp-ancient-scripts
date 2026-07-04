#!/usr/bin/env python3
"""
indus_political_economy.py
==========================
KARP MDP — Indus Political Economy Battery (Paper V)
Author: Adrian Sharman / SoulDriver Research
Methodology: Glass Box. Stdlib only. Runs read-only on indus.db.

TARGETS
  IF66  Peripheral Decay — H2 at hub sites vs peripheral sites.
  IF67  Volumetric Metrology — correlate seal volume (W*H*T) with strokes.
  IF68  Sacred Metrology — Scene/Comp stroke profile vs Unicorn.
  IF69  Geometric Bank — do Othr objects cluster in G600-700 range?

NOTE: Spatial Segregation not testable (CISI codes lack area data).

USAGE
  python indus_political_economy.py [path\to\indus.db]
  Output: console + indus_political_economy_report.txt
"""

import sqlite3, sys, os, math, re
from collections import defaultdict, Counter

CONFIG = {
    "report_path": "indus_political_economy_report.txt",
    "stroke_signs": {f"G{i}" for i in range(1, 11)},
    "hub_sites": ["Mohenjo-daro", "Harappa"],
    "peripheral_sites": ["Lothal", "Kalibangan", "Chanhujo-daro",
                          "Nausharo", "Banawali", "Allahdino", "Alamgirpur"],
    "geometric_range": (600, 700),
}
TEE = []
def out(line=""): print(line); TEE.append(str(line))
def hr(char="=", width=78): out(char * width)
DEFAULT_DATA_PATHS = [os.path.join("data","indus.db"), os.path.join("Karp_Indus_Graph","data","indus.db"), "indus.db"]
def resolve_data_path(cli_arg):
    candidates = [cli_arg] if cli_arg else DEFAULT_DATA_PATHS
    for p in candidates:
        if p and os.path.exists(p): return p
    sys.exit("FATAL: indus.db not found.")
def load(path):
    src = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    con = sqlite3.connect(":memory:"); src.backup(con); src.close()
    out(f"[load] SQLite database opened read-only and copied to memory — {os.path.getsize(path):,} bytes")
    return con
def norm_material(m):
    m = (m or "").strip().lower()
    for key in ("steatite","faience","copper","clay","terracotta","ivory","silver","gold","agate","bone","shell","stoneware","paste","limestone"):
        if key in m: return key.capitalize()
    return "Other/Unknown"
def glyph_num(g):
    m = re.search(r"(\d+)", g)
    return int(m.group(1)) if m else -1
def build_corpus(con):
    seqs = defaultdict(list)
    for sid, idx, gid in con.execute("SELECT seal_id, idx, glyph_id FROM glyph_sequence"):
        seqs[sid].append((idx, f"G{gid}"))
    inscriptions = {sid: [g for _, g in sorted(v)] for sid, v in seqs.items()}
    icon_map = {}
    for sid, animal in con.execute("SELECT seal_id, animal FROM iconography"):
        icon_map[sid] = (animal or "None").strip() or "None"
    dims = {}; meta = {}
    for sid, site, mat, w, h, t in con.execute("SELECT seal_id, site_name, material, width, height, thickness FROM seal"):
        meta[sid] = {"site": (site or "Unknown").strip() or "Unknown", "material": norm_material(mat), "animal": icon_map.get(sid, "NO_ICON"), "has_icon": sid in icon_map}
        if w and h and t and w > 0 and h > 0 and t > 0:
            dims[sid] = {"w": w, "h": h, "t": t, "vol": w * h * t}
    for sid in list(inscriptions):
        if sid not in meta:
            meta[sid] = {"site": "Unknown", "material": "Other/Unknown", "animal": icon_map.get(sid, "NO_ICON"), "has_icon": sid in icon_map}
    out(f"[corpus] {len(meta):,} objects, {len(inscriptions):,} inscribed, {sum(len(s) for s in inscriptions.values()):,} tokens, {len(dims)} with dimensions")
    return inscriptions, meta, dims
def compute_h2(items):
    bigrams = Counter()
    for sid, seq in items:
        for i in range(len(seq) - 1): bigrams[(seq[i], seq[i+1])] += 1
    first_counts = Counter()
    for (a,b),c in bigrams.items(): first_counts[a] += c
    total = sum(bigrams.values())
    if total == 0: return 0, 0, 0
    h2 = 0.0
    for (a,b),c in bigrams.items():
        p_joint = c / total; p_cond = c / first_counts[a]
        h2 -= p_joint * math.log2(p_cond)
    vocab = len(set(g for sid, seq in items for g in seq))
    return h2, total, vocab
def if66(inscriptions, meta):
    hr(); out("IF66 :: PERIPHERAL DECAY — HUB VS PERIPHERAL ENTROPY"); hr()
    out("Question: Is administration at peripheral sites 'noisier' (higher entropy) than at the hub cities?\n")
    hubs = CONFIG["hub_sites"]; peripherals = CONFIG["peripheral_sites"]
    groups = {"Hub (Mdaro+Harappa)": [(sid,seq) for sid,seq in inscriptions.items() if meta.get(sid,{}).get("site") in hubs],
              "Peripheral": [(sid,seq) for sid,seq in inscriptions.items() if meta.get(sid,{}).get("site") in peripherals]}
    for site in hubs + peripherals:
        items = [(sid,seq) for sid,seq in inscriptions.items() if meta.get(sid,{}).get("site") == site]
        if len(items) >= 10: groups[site] = items
    out(f"{'Group':>20}  {'N_insc':>7}  {'Bigrams':>8}  {'Vocab':>6}  {'H2':>8}")
    out(f"{'-----':>20}  {'------':>7}  {'-------':>8}  {'-----':>6}  {'--':>8}")
    results = {}
    for label, items in sorted(groups.items(), key=lambda x: -len(x[1])):
        if not items: continue
        h2, n_bi, vocab = compute_h2(items)
        results[label] = (h2, len(items), n_bi, vocab)
        out(f"{label:>20}  {len(items):>7}  {n_bi:>8}  {vocab:>6}  {h2:>8.3f}")
    hub_h2 = results.get("Hub (Mdaro+Harappa)", (0,))[0]; periph_h2 = results.get("Peripheral", (0,))[0]
    if hub_h2 > 0 and periph_h2 > 0:
        out(f"\n[COMPARISON]\n  Hub H2: {hub_h2:.3f} bits\n  Peripheral H2: {periph_h2:.3f} bits\n  Delta: {periph_h2 - hub_h2:+.3f} bits")
        if periph_h2 > hub_h2: out(f"\n  Peripheral sites are NOISIER.\n  VERDICT: Administrative standardisation DECAYS with distance.")
        else: out(f"\n  Peripheral sites are MORE formulaic.\n  VERDICT: Peripheral sites use a REDUCED template set — they follow the rules MORE strictly, not less.")
    out(f"\n[FORMULA FIDELITY] Cross-site 4-gram test:")
    hub_4g = set(); periph_4g = set()
    for sid, seq in groups.get("Hub (Mdaro+Harappa)", []):
        for i in range(len(seq)-3): hub_4g.add((seq[i],seq[i+1],seq[i+2],seq[i+3]))
    for sid, seq in groups.get("Peripheral", []):
        for i in range(len(seq)-3): periph_4g.add((seq[i],seq[i+1],seq[i+2],seq[i+3]))
    shared = hub_4g & periph_4g
    out(f"  Hub 4-grams: {len(hub_4g)}\n  Peripheral 4-grams: {len(periph_4g)}\n  Shared: {len(shared)}")
    if periph_4g: out(f"  Peripheral overlap: {len(shared)/len(periph_4g)*100:.1f}%")
    return results
def if67(inscriptions, meta, dims):
    hr(); out("IF67 :: VOLUMETRIC METROLOGY — SEAL SIZE VS NUMERALS"); hr()
    out("Question: Do larger objects carry higher numerical values?\n")
    strokes = CONFIG["stroke_signs"]
    data_points = []
    for sid in dims:
        if sid not in inscriptions: continue
        seq = inscriptions[sid]
        stroke_vals = [glyph_num(g) for g in seq if g in strokes]
        max_stroke = max(stroke_vals) if stroke_vals else 0
        sum_stroke = sum(stroke_vals)
        has_stroke = len(stroke_vals) > 0
        data_points.append({"sid":sid,"vol":dims[sid]["vol"],"max_stroke":max_stroke,"sum_stroke":sum_stroke,"has_stroke":has_stroke,"material":meta[sid]["material"],"animal":meta[sid]["animal"],"site":meta[sid]["site"]})
    out(f"Objects with dimensions + inscriptions: {len(data_points)}")
    with_strokes = [d for d in data_points if d["has_stroke"]]
    out(f"Of those, with stroke signs: {len(with_strokes)}")
    if not with_strokes: out("Insufficient data."); return
    vols = sorted(d["vol"] for d in with_strokes)
    q1,q2,q3 = vols[len(vols)//4], vols[len(vols)//2], vols[3*len(vols)//4]
    size_classes = {"Small (Q1)": [d for d in with_strokes if d["vol"]<=q1], "Medium (Q2-Q3)": [d for d in with_strokes if q1<d["vol"]<=q3], "Large (Q4)": [d for d in with_strokes if d["vol"]>q3]}
    out(f"\nVolume quartiles: Q1={q1:.0f}, Q2={q2:.0f}, Q3={q3:.0f}")
    out(f"\n{'Size class':>16}  {'N':>5}  {'Mean vol':>10}  {'Mean max stroke':>16}  {'Mean sum stroke':>16}  {'Modal stroke':>13}")
    for label, items in size_classes.items():
        if not items: continue
        mean_vol=sum(d["vol"] for d in items)/len(items); mean_max=sum(d["max_stroke"] for d in items)/len(items); mean_sum=sum(d["sum_stroke"] for d in items)/len(items)
        stroke_mode=Counter(d["max_stroke"] for d in items).most_common(1); modal=stroke_mode[0][0] if stroke_mode else "?"
        out(f"{label:>16}  {len(items):>5}  {mean_vol:>10.0f}  {mean_max:>16.2f}  {mean_sum:>16.2f}  {'G'+str(modal):>13}")
    sorted_data = sorted(with_strokes, key=lambda d: d["vol"]); n = len(sorted_data)
    vol_ranks = {d["sid"]: i for i, d in enumerate(sorted_data)}
    stroke_sorted = sorted(with_strokes, key=lambda d: d["max_stroke"])
    stroke_ranks = {d["sid"]: i for i, d in enumerate(stroke_sorted)}
    d_squared = sum((vol_ranks[d["sid"]] - stroke_ranks[d["sid"]])**2 for d in with_strokes)
    rho = 1 - (6*d_squared)/(n*(n**2-1)) if n > 1 else 0
    out(f"\n[RANK CORRELATION]\n  Spearman rho (volume vs max stroke): {rho:.4f}")
    if abs(rho)<0.1: out(f"  ==> NO correlation. Object size is independent of numerals.")
    elif rho>0.1: out(f"  ==> POSITIVE: larger objects tend to carry higher numerals.")
    else: out(f"  ==> NEGATIVE: larger objects tend to carry lower numerals.")
    out(f"\n[MATERIAL PROFILE]")
    mat_vols=defaultdict(list); mat_strokes=defaultdict(list)
    for d in with_strokes: mat_vols[d["material"]].append(d["vol"]); mat_strokes[d["material"]].append(d["max_stroke"])
    for mat in sorted(mat_vols.keys(), key=lambda m: -len(mat_vols[m])):
        vs=mat_vols[mat]; ss=mat_strokes[mat]
        if len(vs)>=5: out(f"  {mat:>14}: n={len(vs):>4}, mean vol={sum(vs)/len(vs):>8.0f}, mean max stroke={sum(ss)/len(ss):>.2f}")
    return rho, size_classes
def if68(inscriptions, meta):
    hr(); out("IF68 :: SACRED METROLOGY — SCENE/COMP VS UNICORN STROKES"); hr()
    out("Question: Do 'ritual' departments use a different numeral system than Unicorn?\n")
    strokes = CONFIG["stroke_signs"]
    ritual_animals = {"Scene", "Composite animal", "Composite bull"}; trade_animals = {"Unicorn"}
    groups = {"Ritual (Scene/Comp)": [], "Trade (Unicorn)": []}
    for sid, seq in inscriptions.items():
        animal = meta.get(sid, {}).get("animal", "?")
        if animal in ritual_animals: groups["Ritual (Scene/Comp)"].append((sid, seq))
        elif animal in trade_animals: groups["Trade (Unicorn)"].append((sid, seq))
    for label, items in groups.items():
        out(f"\n--- {label} ---\n  Objects: {len(items)}")
        stroke_count = Counter(); total_tokens = total_strokes = 0
        for sid, seq in items:
            for g in seq:
                total_tokens += 1
                if g in strokes: total_strokes += 1; stroke_count[g] += 1
        out(f"  Tokens: {total_tokens}")
        if total_tokens > 0: out(f"  Stroke tokens: {total_strokes} ({total_strokes/total_tokens*100:.1f}%)")
        if stroke_count:
            modal = stroke_count.most_common(1)[0]
            out(f"  Modal stroke: {modal[0]} ({modal[1]}/{total_strokes} = {modal[1]/total_strokes*100:.1f}%)")
            out(f"  Full stroke distribution:")
            for g in sorted(strokes):
                c = stroke_count.get(g, 0); pct = c/total_strokes*100 if total_strokes > 0 else 0
                out(f"    {g:>4}: {c:>4} ({pct:>5.1f}%) {'#'*int(pct/2)}")
    r_strokes=Counter(); t_strokes=Counter(); r_total=t_total=0
    for sid,seq in groups["Ritual (Scene/Comp)"]:
        for g in seq:
            if g in strokes: r_strokes[g]+=1; r_total+=1
    for sid,seq in groups["Trade (Unicorn)"]:
        for g in seq:
            if g in strokes: t_strokes[g]+=1; t_total+=1
    out(f"\n[COMPARISON]\n  {'Stroke':>8}  {'Ritual%':>8}  {'Trade%':>8}  {'Delta':>8}")
    for g in sorted(strokes):
        r_pct=r_strokes.get(g,0)/r_total*100 if r_total>0 else 0; t_pct=t_strokes.get(g,0)/t_total*100 if t_total>0 else 0
        delta=r_pct-t_pct; flag=" <<<" if abs(delta)>10 else ""
        out(f"  {g:>8}  {r_pct:>7.1f}%  {t_pct:>7.1f}%  {delta:>+7.1f}%{flag}")
    r_modal=r_strokes.most_common(1)[0][0] if r_strokes else "?"; t_modal=t_strokes.most_common(1)[0][0] if t_strokes else "?"
    out(f"\n  Ritual modal stroke: {r_modal}\n  Trade modal stroke:  {t_modal}")
    if r_modal!=t_modal: out(f"\n  VERDICT: DIFFERENT modal strokes — different numeral bases.")
    else: out(f"\n  VERDICT: SAME modal stroke ({r_modal}). No separate 'sacred metrology'.")
    return r_strokes, t_strokes
def if69(inscriptions, meta):
    hr(); out("IF69 :: GEOMETRIC BANK — OTHR SIGN RANGE ANALYSIS"); hr()
    out("Question: Do 'Othr' objects cluster in the G600-G700 geometric range?\n")
    geo_lo, geo_hi = CONFIG["geometric_range"]
    othr_sids=[sid for sid,m in meta.items() if m["animal"]=="Othr" and sid in inscriptions]
    non_othr_sids=[sid for sid,m in meta.items() if m["animal"]!="Othr" and m["animal"]!="NO_ICON" and sid in inscriptions]
    out(f"Othr inscribed: {len(othr_sids)}\nNon-Othr icon-bearing: {len(non_othr_sids)}")
    def sign_range_profile(sids, label):
        total=in_range=0; range_signs=Counter()
        for sid in sids:
            for g in inscriptions[sid]:
                total+=1; num=glyph_num(g)
                if geo_lo<=num<=geo_hi: in_range+=1; range_signs[g]+=1
        pct=in_range/total*100 if total>0 else 0
        out(f"\n  {label}:\n    Tokens: {total}\n    G{geo_lo}-G{geo_hi}: {in_range} ({pct:.1f}%)\n    Unique: {len(range_signs)}")
        if range_signs: out(f"    Top: {range_signs.most_common(10)}")
        return total, in_range, pct, range_signs
    o_total,o_range,o_pct,o_signs=sign_range_profile(othr_sids,"Othr")
    n_total,n_range,n_pct,n_signs=sign_range_profile(non_othr_sids,"Non-Othr")
    ratio=o_pct/n_pct if n_pct>0 else float("inf")
    out(f"\n[COMPARISON]\n  Othr: {o_pct:.1f}%\n  Non-Othr: {n_pct:.1f}%\n  Enrichment: {ratio:.2f}x")
    out(f"\n[DECILE ANALYSIS]")
    for label,sids in [("Othr",othr_sids),("Non-Othr",non_othr_sids)]:
        deciles=Counter(); total=0
        for sid in sids:
            for g in inscriptions[sid]:
                num=glyph_num(g)
                if num>=0: bucket=(num//100)*100; deciles[bucket]+=1; total+=1
        out(f"\n  {label} (n={total}):")
        for bucket in sorted(deciles.keys()):
            c=deciles[bucket]; pct=c/total*100 if total>0 else 0
            out(f"    G{bucket:>3}-G{bucket+99:>3}: {c:>4} ({pct:>5.1f}%) {'#'*int(pct)}")
    if ratio>=2.0: out(f"\nVERDICT: {ratio:.1f}x enrichment — Othr IS a geometric/abstract department.")
    elif ratio>=1.3: out(f"\nVERDICT: Moderate enrichment ({ratio:.1f}x). Suggestive.")
    else: out(f"\nVERDICT: No enrichment ({ratio:.1f}x).")
    return o_pct, n_pct, ratio
def main():
    path = resolve_data_path(sys.argv[1] if len(sys.argv) > 1 else None)
    hr("#"); out("KARP MDP :: INDUS POLITICAL ECONOMY BATTERY :: Glass Box (IF66-IF69)"); hr("#")
    con = load(path); inscriptions, meta, dims = build_corpus(con)
    if66(inscriptions, meta); if67(inscriptions, meta, dims); if68(inscriptions, meta); if69(inscriptions, meta)
    hr("#"); out("RUN COMPLETE — Political Economy targets IF66-IF69."); out("NOTE: Spatial Segregation not testable (CISI codes lack area data)."); hr("#")
    with open(CONFIG["report_path"], "w", encoding="utf-8") as f: f.write("\n".join(TEE))
    print(f"\nReport written to {CONFIG['report_path']}")
if __name__ == "__main__": main()
