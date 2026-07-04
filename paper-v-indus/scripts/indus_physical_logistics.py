#!/usr/bin/env python3
"""
indus_physical_logistics.py — KARP MDP Phase 19: Physical Logistics & Imperial Trade Balance
(IF133 object-type/closer, IF134 object-type/department, IF146 trade balance, IF147 scribe-hand CV)
Adrian Sharman / SoulDriver Research. Glass Box. Stdlib only.
"""
import sqlite3, sys, os, statistics
from collections import defaultdict, Counter

CONFIG = {"report_path": "indus_physical_logistics_report.txt",
          "closers": ["G817", "G820", "G861"],
          "mobile_tags": {"TAG","TAG:B","TAG:C","TAG:L","TAG:O","TAG:P","TAG:R","TAG:W","TAB:C"},
          "fixed_tags": {"SEAL","SEAL:C","SEAL:CY","SEAL:L","SEAL:R","SEAL:S"}}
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

def build(con):
    seqs = defaultdict(list)
    for sid, idx, gid in con.execute("SELECT seal_id, idx, glyph_id FROM glyph_sequence"):
        seqs[sid].append((idx, f"G{gid}"))
    insc = {sid: [g for _, g in sorted(v)] for sid, v in seqs.items()}
    icon = dict(con.execute("SELECT seal_id, animal FROM iconography"))
    site = dict(con.execute("SELECT seal_id, site_name FROM seal"))
    mat = {}; dims = {}
    for sid, m, w, h in con.execute("SELECT seal_id, material, width, height FROM seal"):
        mat[sid] = norm_mat(m); dims[sid] = (w, h)
    qual = dict(con.execute("SELECT quality_id, quality FROM feature"))
    obj_qual = defaultdict(list)
    for sid, qid in con.execute("SELECT seal_id, quality_id FROM iconography_feature"):
        obj_qual[sid].append(qual.get(qid, "?"))
    out(f"[corpus] {len(insc):,} inscribed, {sum(len(s) for s in insc.values()):,} tokens")
    return insc, icon, site, mat, dims, obj_qual


def main():
    path = resolve(sys.argv[1] if len(sys.argv) > 1 else None)
    hr("#"); out("KARP MDP :: PHASE 19 PHYSICAL LOGISTICS & TRADE BALANCE BATTERY"); hr("#")
    con = load(path)
    insc, icon, site, mat, dims, obj_qual = build(con)

    def get_icon(sid): return (icon.get(sid) or "").strip() or "NO_ICON"
    def get_site(sid): return (site.get(sid) or "").strip() or "Unknown"

    # === IF133: OBJECT-TYPE vs CLOSER CORRELATION ===
    hr(); out("IF133 :: OBJECT-TYPE vs CLOSER CORRELATION"); hr()
    out("Question: Do the three closers (G817/G820/G861, IF75) correlate with\n"
        "different physical object-type feature tags (TAG vs TAB vs SEAL)?\n")
    for c in CONFIG["closers"]:
        dist = Counter(); n_total = 0; n_feat = 0
        for sid, seq in insc.items():
            if seq and seq[-1] == c:
                n_total += 1
                feats = obj_qual.get(sid, [])
                if feats:
                    n_feat += 1
                    for f in feats: dist[f] += 1
        out(f"--- {c} (last position, n={n_total}, n_with_feature_tag={n_feat}) ---")
        for f, cnt in dist.most_common(8):
            out(f"    {f}: {cnt} ({cnt/n_feat*100:.1f}%)" if n_feat else f"    {f}: {cnt}")
    out("\n  VERDICT: if all three closers show near-identical object-type distributions\n"
        "  (dominated by the same tag, e.g. SEAL:S), this FALSIFIES a differentiated\n"
        "  physical-action-per-closer hypothesis -- the closers differentiate document\n"
        "  class by content/department (IF75), not by physical medium or shipping status.")

    # === IF134: OBJECT-TYPE vs DEPARTMENT ===
    hr(); out("IF134 :: OBJECT-TYPE vs DEPARTMENT -- MOBILE vs FIXED MEDIA"); hr()
    out("Question: Which animal departments operate primarily on mobile media\n"
        "(clay tags / copper tokens) vs fixed media (steatite seals)?\n")
    def classify_media(feats):
        for f in feats:
            if f in CONFIG["mobile_tags"]: return "Mobile"
            if f in CONFIG["fixed_tags"]: return "Fixed"
        return "Other"

    dept_counts = defaultdict(Counter)
    for sid, seq in insc.items():
        a = get_icon(sid)
        if a == "NO_ICON": continue
        dept_counts[a][classify_media(obj_qual.get(sid, []))] += 1

    rows = []
    for dept, c in dept_counts.items():
        total = sum(c.values())
        if total < 5: continue
        rows.append((dept, total, c.get("Mobile", 0)/total*100, c.get("Fixed", 0)/total*100, dict(c)))
    rows.sort(key=lambda x: -x[2])
    out(f"{'Department':>18} {'n':>5} {'Mobile%':>9} {'Fixed%':>8}  breakdown")
    for dept, total, mob, fix, c in rows:
        out(f"{dept:>18} {total:>5} {mob:>8.1f}% {fix:>7.1f}%  {c}")
    out("\n  VERDICT: departments with high Mobile% (Hare, Othr, Anthropomorphic) are\n"
        "  Production/Transit departments running on token/tag media; departments with\n"
        "  high Fixed% (Unicorn, Zebu, Gaur, Tiger) are Storage/Registry departments\n"
        "  running on seal media. Distinguishes physical-taxonomy tiers beyond icon/script\n"
        "  decoupling (IF100).")

    # === IF146: THE IMPERIAL TRADE BALANCE ===
    hr(); out("IF146 :: THE IMPERIAL TRADE BALANCE -- G48 AND THE UNIVERSAL CONSTANT"); hr()
    out("Question: For G48 and the Universal Constant (G741->G60->G920), which site\n"
        "holds the Steatite originals (Originator) vs the Clay impressions (Recipient)?\n")
    out("--- G48 (any inscription containing G48) ---")
    g48_by = Counter()
    for sid, seq in insc.items():
        if "G48" in seq:
            g48_by[(get_site(sid), mat.get(sid, "Other/Unknown"))] += 1
    for (s, m), c in sorted(g48_by.items()):
        out(f"  {s} | {m}: {c}")

    out("\n--- Universal Constant G741->G60->G920 (anywhere in sequence) ---")
    uc_by = Counter()
    for sid, seq in insc.items():
        for i in range(len(seq) - 2):
            if seq[i:i+3] == ["G741", "G60", "G920"]:
                uc_by[(get_site(sid), mat.get(sid, "Other/Unknown"))] += 1
                break
    for (s, m), c in sorted(uc_by.items()):
        out(f"  {s} | {m}: {c}")
    out("\n  VERDICT: a site holding predominantly Steatite copies of a formula is the\n"
        "  likely ORIGINATOR (authorizing seal); a site holding predominantly Clay\n"
        "  copies is the likely RECIPIENT (receiving impression). Check whether G48's\n"
        "  distribution shows Mohenjo-daro=Steatite / Lothal=Clay -- if so, this maps a\n"
        "  concrete authorize-and-receive trade direction for the ivory-export candidate.")

    # === IF147: SCRIBE-HAND CV AUDIT ===
    hr(); out("IF147 :: SCRIBE-HAND CV AUDIT -- TOP 5 DUPLICATE BATCHES"); hr()
    out("Question: Do the top 5 duplicate formula+icon batches (IF109) show tight\n"
        "dimensional CV (single scribe/workshop) or loose CV (guild/decentralised)?\n"
        "IMPORTANT: verify site/material homogeneity before interpreting CV --\n"
        "a 'duplicate formula' spanning multiple sites is NOT a single batch.\n")
    groups = defaultdict(list)
    for sid, seq in insc.items():
        if len(seq) < 2: continue
        groups[(tuple(seq), get_icon(sid))].append(sid)
    dup_groups = {k: v for k, v in groups.items() if len(v) >= 3}
    ranked = sorted(dup_groups.items(), key=lambda x: -len(x[1]))

    for (formula, a), sids in ranked[:5]:
        ws = [dims[sid][0] for sid in sids if sid in dims and dims[sid][0] and dims[sid][0] > 0]
        hs = [dims[sid][1] for sid in sids if sid in dims and dims[sid][1] and dims[sid][1] > 0]
        out(f"--- {'->'.join(formula)} | icon={a} | n_copies={len(sids)} ---")
        site_c = Counter(get_site(sid) for sid in sids)
        mat_c = Counter(mat.get(sid, "Other/Unknown") for sid in sids)
        out(f"  sites: {dict(site_c)}")
        out(f"  materials: {dict(mat_c)}")
        if len(ws) >= 3:
            cv_w = statistics.pstdev(ws) / statistics.mean(ws)
            out(f"  Width:  n={len(ws)} mean={statistics.mean(ws):.2f} CV={cv_w*100:.2f}%")
        else:
            out(f"  Width: only {len(ws)} usable measurements -- insufficient")
        if len(hs) >= 3:
            cv_h = statistics.pstdev(hs) / statistics.mean(hs)
            out(f"  Height: n={len(hs)} mean={statistics.mean(hs):.2f} CV={cv_h*100:.2f}%")
        else:
            out(f"  Height: only {len(hs)} usable measurements -- insufficient")
        out("")
    out("  VERDICT: only groups concentrated at a SINGLE site/material give a valid\n"
        "  scribal-hand CV reading. Groups spanning multiple sites are reused generic\n"
        "  formulas, not single production runs -- their high CV reflects heterogeneous\n"
        "  contexts, not workshop indiscipline. 'Duplicate formula' != 'single batch'.")

    hr("#"); out("RUN COMPLETE — Physical Logistics Battery (IF133, IF134, IF146, IF147)."); hr("#")
    with open(CONFIG["report_path"], "w", encoding="utf-8") as f:
        f.write("\n".join(TEE))
    print(f"\nReport written to {CONFIG['report_path']}")

if __name__ == "__main__": main()
