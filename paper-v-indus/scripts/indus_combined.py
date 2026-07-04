#!/usr/bin/env python3
"""
indus_combined.py — KARP MDP Combined Battery (IF70-IF74), Paper V
Adrian Sharman / SoulDriver Research. Glass Box. Stdlib only.
Run: python indus_combined.py [path\to\indus.db]
Output: console + indus_combined_report.txt
"""
import sqlite3, sys, os, math
from collections import defaultdict, Counter
CONFIG = {"report_path": "indus_combined_report.txt", "stroke_signs": {f"G{i}" for i in range(1,11)}, "token_signs": ["G752","G615","G503"], "target_trigram": ("G741","G60","G920")}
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
    src = sqlite3.connect(f"file:{path}?mode=ro", uri=True); con = sqlite3.connect(":memory:"); src.backup(con); src.close()
    out(f"[load] SQLite database opened read-only and copied to memory — {os.path.getsize(path):,} bytes"); return con
def norm_material(m):
    m = (m or "").strip().lower()
    for key in ("steatite","faience","copper","clay","terracotta","ivory","silver","gold","agate","bone","shell","stoneware","paste","limestone"):
        if key in m: return key.capitalize()
    return "Other/Unknown"
def build_corpus(con):
    seqs = defaultdict(list)
    for sid, idx, gid in con.execute("SELECT seal_id, idx, glyph_id FROM glyph_sequence"): seqs[sid].append((idx, f"G{gid}"))
    inscriptions = {sid: [g for _, g in sorted(v)] for sid, v in seqs.items()}
    icon_map = {}
    for sid, animal in con.execute("SELECT seal_id, animal FROM iconography"): icon_map[sid] = (animal or "None").strip() or "None"
    meta = {}
    for sid, site, mat in con.execute("SELECT seal_id, site_name, material FROM seal"):
        meta[sid] = {"site": (site or "Unknown").strip() or "Unknown", "material": norm_material(mat), "animal": icon_map.get(sid,"NO_ICON"), "has_icon": sid in icon_map}
    for sid in list(inscriptions):
        if sid not in meta: meta[sid] = {"site":"Unknown","material":"Other/Unknown","animal":icon_map.get(sid,"NO_ICON"),"has_icon":sid in icon_map}
    out(f"[corpus] {len(meta):,} objects, {len(inscriptions):,} inscribed, {sum(len(s) for s in inscriptions.values()):,} tokens"); return inscriptions, meta
def if70(inscriptions, meta):
    hr(); out("IF70 :: TOKEN SCRIPT EXCLUSIVITY — PRIVATE FINANCIAL VOCABULARY"); hr()
    out("Question: Do G752, G615, G503 ever appear on steatite seals with animal icons?\n")
    targets = CONFIG["token_signs"]; any_breach = False
    for sign in targets:
        out(f"\n--- {sign} ---"); contexts = {"copper_noicon":[],"copper_icon":[],"steatite_icon":[],"steatite_noicon":[],"other":[]}; total = 0
        for sid, seq in inscriptions.items():
            if sign not in seq: continue
            total += 1; m = meta.get(sid,{}); mat = m.get("material","?"); has_icon = m.get("has_icon",False); animal = m.get("animal","?"); site = m.get("site","?")
            if mat=="Copper" and not has_icon: contexts["copper_noicon"].append((sid,site,animal,seq))
            elif mat=="Copper" and has_icon: contexts["copper_icon"].append((sid,site,animal,seq))
            elif mat=="Steatite" and has_icon: contexts["steatite_icon"].append((sid,site,animal,seq))
            elif mat=="Steatite" and not has_icon: contexts["steatite_noicon"].append((sid,site,animal,seq))
            else: contexts["other"].append((sid,site,mat,animal,seq))
        out(f"  Total: {total}  Copper(no icon): {len(contexts['copper_noicon'])}  Copper(icon): {len(contexts['copper_icon'])}  Steatite(icon): {len(contexts['steatite_icon'])}  Steatite(no icon): {len(contexts['steatite_noicon'])}  Other: {len(contexts['other'])}")
        if contexts["steatite_icon"]:
            any_breach = True; out(f"  [BREACH] {sign} on steatite+icon:")
            for sid,site,animal,seq in contexts["steatite_icon"][:5]: out(f"    seal {sid} | {site} | {animal} | {'->'.join(seq)}")
        else: out(f"  [EXCLUSIVE] {sign} NEVER on steatite+icon.")
    out(f"\nOVERALL VERDICT:")
    if not any_breach: out(f"  RESTRICTED FINANCIAL SCRIPT confirmed.")
    else: out(f"  Vocabulary is SHARED, not restricted.")
    return any_breach
def if71(inscriptions, meta):
    hr(); out("IF71 :: MONSTER GLUE TEST — CONCATENATIVE LOGIC VS SYNTAX"); hr()
    out("Question: Are monsters built from known docket n-grams?\n")
    docket_3grams = Counter(); docket_4grams = Counter()
    for sid, seq in inscriptions.items():
        if 3<=len(seq)<=5:
            for i in range(len(seq)-2): docket_3grams[tuple(seq[i:i+3])] += 1
            for i in range(len(seq)-3): docket_4grams[tuple(seq[i:i+4])] += 1
    out(f"Docket corpus: {sum(1 for s in inscriptions.values() if 3<=len(s)<=5)} inscriptions, {len(docket_3grams)} 3-grams, {len(docket_4grams)} 4-grams")
    monsters = sorted([(sid,seq) for sid,seq in inscriptions.items() if len(seq)>10], key=lambda x:-len(x[1]))
    out(f"Monsters: {len(monsters)}\n"); t3s=t3m=t4s=t4m=hm=tm=0
    for sid,seq in monsters:
        m=meta.get(sid,{}); n=len(seq)
        m3=[tuple(seq[i:i+3]) for i in range(n-2)]; matched3=[g for g in m3 if g in docket_3grams]
        m4=[tuple(seq[i:i+4]) for i in range(n-3)]; matched4=[g for g in m4 if g in docket_4grams]
        c3=len(matched3)/len(m3)*100 if m3 else 0; c4=len(matched4)/len(m4)*100 if m4 else 0
        t3s+=len(m3); t3m+=len(matched3); t4s+=len(m4); t4m+=len(matched4)
        h3=tuple(seq[:3]) in docket_3grams; h4=tuple(seq[:4]) in docket_4grams if n>=4 else False
        tl3=tuple(seq[-3:]) in docket_3grams; tl4=tuple(seq[-4:]) in docket_4grams if n>=4 else False
        if h3 or h4: hm+=1
        if tl3 or tl4: tm+=1
        tg=CONFIG["target_trigram"]; hc=any((seq[i],seq[i+1],seq[i+2])==tg for i in range(n-2))
        out(f"  seal {sid:>5} | len={n:>2} | {m.get('site','?'):>14} | 3g={len(matched3)}/{len(m3)} ({c3:.0f}%) | 4g={len(matched4)}/{len(m4)} ({c4:.0f}%) | head={'Y' if h3 or h4 else 'N'} | tail={'Y' if tl3 or tl4 else 'N'} | closer={'Y' if hc else 'N'}")
    a3=t3m/t3s*100 if t3s else 0; a4=t4m/t4s*100 if t4s else 0
    out(f"\n[AGGREGATE]\n  3-gram: {t3m}/{t3s} ({a3:.1f}%)\n  4-gram: {t4m}/{t4s} ({a4:.1f}%)\n  Head: {hm}/{len(monsters)} ({hm/len(monsters)*100:.1f}%)\n  Tail: {tm}/{len(monsters)} ({tm/len(monsters)*100:.1f}%)")
    if a3>60: out(f"\n  VERDICT: MODULAR COMPOSITES.")
    elif a3>30: out(f"\n  VERDICT: PARTIAL modularity.")
    else: out(f"\n  VERDICT: NOT modular — different vocabulary.")
    return a3, a4, hm, tm
def if72(inscriptions, meta):
    hr(); out("IF72 :: FULL-STOP GEOGRAPHY — G741->G60->G920 BY SITE"); hr()
    out("Question: Which site uses the imperial closer most?\n")
    tg=CONFIG["target_trigram"]; site_total=Counter(); site_closer=Counter()
    for sid,seq in inscriptions.items():
        site=meta.get(sid,{}).get("site","Unknown"); site_total[site]+=1
        for i in range(len(seq)-2):
            if (seq[i],seq[i+1],seq[i+2])==tg: site_closer[site]+=1; break
    ti=sum(site_total.values()); tc=sum(site_closer.values()); cr=tc/ti*100 if ti else 0
    out(f"Corpus rate: {tc}/{ti} ({cr:.2f}%)\n")
    out(f"{'Site':>16}  {'Total':>6}  {'Closer':>7}  {'Rate%':>7}  {'Enrichment':>11}")
    for site in sorted(site_total.keys(), key=lambda s:-site_total[s]):
        t=site_total[site]; c=site_closer.get(site,0); r=c/t*100 if t else 0; e=r/cr if cr>0 else 0
        out(f"{site:>16}  {t:>6}  {c:>7}  {r:>7.2f}  {e:>10.2f}x{' <<<' if e>2 and t>=10 else ''}")
    return site_total, site_closer
def if73(inscriptions, meta):
    hr(); out("IF73 :: NAUSHARO LIMITED MENU — MOST RIGID COLONY"); hr()
    out("Question: What was Nausharo authorised to process?\n")
    ns=[(sid,seq) for sid,seq in inscriptions.items() if meta.get(sid,{}).get("site")=="Nausharo"]
    out(f"Inscriptions: {len(ns)}"); formulas=Counter()
    for sid,seq in ns: formulas[tuple(seq)]+=1
    out(f"Unique formulas: {len(formulas)}\n")
    for seq,count in formulas.most_common():
        rep=next(sid for sid,s in ns if tuple(s)==seq); m=meta.get(rep,{})
        out(f"  x{count} | len={len(seq)} | {m.get('material','?'):>12} | {m.get('animal','?'):>14} | {'->'.join(seq)}")
    signs=Counter(); strokes=CONFIG["stroke_signs"]; sc=Counter()
    for sid,seq in ns:
        for g in seq: signs[g]+=1
        for g in seq:
            if g in strokes: sc[g]+=1
    out(f"\nVocab: {len(signs)} signs, {sum(signs.values())} tokens\nTop: {signs.most_common(10)}\nStrokes: {dict(sc.most_common())}")
    mats=Counter(meta[sid]["material"] for sid,_ in ns); animals=Counter(meta[sid]["animal"] for sid,_ in ns)
    out(f"Materials: {dict(mats.most_common())}\nAnimals: {dict(animals.most_common())}")
    out(f"\nVERDICT: {len(formulas)} formulas across {len(ns)} inscriptions — {'LIMITED MENU' if len(formulas)<len(ns) else 'all unique, restricted sign set'}.")
    return formulas
def if74(inscriptions, meta):
    hr(); out("IF74 :: G2 SETTLEMENT BASE — POSITION VS G817"); hr()
    out("Question: Does G2 cluster before G817 as a settlement unit?\n")
    both=[(sid,seq) for sid,seq in inscriptions.items() if "G2" in seq and "G817" in seq]
    g2_only=sum(1 for seq in inscriptions.values() if "G2" in seq and "G817" not in seq)
    g817_only=sum(1 for seq in inscriptions.values() if "G817" in seq and "G2" not in seq)
    out(f"Both G2+G817: {len(both)}\nG2 only: {g2_only}\nG817 only: {g817_only}")
    g2b=g2a=g2adj=0; gaps=[]
    for sid,seq in both:
        g2p=[i for i,g in enumerate(seq) if g=="G2"]; g817p=[i for i,g in enumerate(seq) if g=="G817"]
        for p in g2p:
            nearest=min(g817p, key=lambda x:abs(x-p))
            if p<nearest: g2b+=1; gap=nearest-p; gaps.append(gap); g2adj+=(gap==1)
            else: g2a+=1
    tot=g2b+g2a
    if tot: out(f"\n  G2 BEFORE G817: {g2b} ({g2b/tot*100:.1f}%)\n  G2 AFTER G817: {g2a} ({g2a/tot*100:.1f}%)\n  Adjacent (gap=1): {g2adj} ({g2adj/tot*100:.1f}%)")
    if gaps: out(f"\n  Mean gap: {sum(gaps)/len(gaps):.2f}\n  Gap dist: {dict(Counter(gaps).most_common())}")
    total_g2=sum(1 for seq in inscriptions.values() for g in seq if g=="G2")
    bg817=sum(1 for seq in inscriptions.values() for i in range(len(seq)-1) if seq[i]=="G2" and seq[i+1]=="G817")
    bg820=sum(1 for seq in inscriptions.values() for i in range(len(seq)-1) if seq[i]=="G2" and seq[i+1]=="G820")
    bg861=sum(1 for seq in inscriptions.values() for i in range(len(seq)-1) if seq[i]=="G2" and seq[i+1]=="G861")
    tc=bg817+bg820+bg861
    out(f"\n  G2->G817: {bg817}  G2->G820: {bg820}  G2->G861: {bg861}")
    out(f"  G2->ANY closer: {tc}/{total_g2} ({tc/total_g2*100:.1f}%)")
    if tc/total_g2>0.5: out(f"\n  VERDICT: G2 is a SETTLEMENT UNIT — {tc/total_g2*100:.0f}% precede closers.")
    elif tc/total_g2>0.3: out(f"\n  VERDICT: DUAL ROLE — settlement in {tc/total_g2*100:.0f}%, commodity in rest.")
    else: out(f"\n  VERDICT: COMMODITY QUANTITY — only {tc/total_g2*100:.0f}% precede closers.")
    return g2b, g2a, g2adj
def main():
    path = resolve_data_path(sys.argv[1] if len(sys.argv) > 1 else None)
    hr("#"); out("KARP MDP :: INDUS COMBINED BATTERY :: Glass Box (IF70-IF74)"); hr("#")
    con = load(path); inscriptions, meta = build_corpus(con)
    if70(inscriptions, meta); if71(inscriptions, meta); if72(inscriptions, meta); if73(inscriptions, meta); if74(inscriptions, meta)
    hr("#"); out("RUN COMPLETE — Combined Battery targets IF70-IF74."); hr("#")
    with open(CONFIG["report_path"], "w", encoding="utf-8") as f: f.write("\n".join(TEE))
    print(f"\nReport written to {CONFIG['report_path']}")
if __name__ == "__main__": main()
