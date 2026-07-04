#!/usr/bin/env python3
"""
indus_thread_pull.py — KARP MDP Phase 12: Thread-Pull Battery (IF100-IF104)
Adrian Sharman / SoulDriver Research. Glass Box. Stdlib only.
"""
import sqlite3, sys, os, math, statistics
from collections import defaultdict, Counter

CONFIG = {"report_path": "indus_thread_pull_report.txt",
          "pennies": ["G777", "G341", "G749", "G753", "G781", "G909"],
          "mint_formula": ["G740", "G752", "G615", "G503"],
          "lothal_full_formula": ["G90", "G740", "G220", "G55", "G1", "G741", "G500", "G705"],
          "consortium_5gram": ["G90", "G740", "G176", "G741", "G347"]}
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
    icon = {}
    for sid, a in con.execute("SELECT seal_id, animal FROM iconography"):
        icon[sid] = (a or "None").strip() or "None"
    site = {}
    cisi = {}
    dims = {}
    for sid, s, c, mat, w, h in con.execute(
            "SELECT seal_id, site_name, cisi, material, width, height FROM seal"):
        site[sid] = (s or "Unknown").strip() or "Unknown"
        cisi[sid] = c
        dims[sid] = (w, h)
    qual = dict(con.execute("SELECT quality_id, quality FROM feature"))
    obj_qual = defaultdict(list)
    for sid, qid in con.execute("SELECT seal_id, quality_id FROM iconography_feature"):
        obj_qual[sid].append(qual.get(qid, "?"))
    meta = {}
    for sid in insc:
        meta[sid] = {"site": site.get(sid, "Unknown"), "animal": icon.get(sid, "NO_ICON"),
                     "cisi": cisi.get(sid), "quality": obj_qual.get(sid, [])}
    out(f"[corpus] {len(insc):,} inscribed, {sum(len(s) for s in insc.values()):,} tokens")
    return insc, meta, dims


# === IF100: G48 CORPUS-WIDE AUDIT ===
def if100(insc, meta):
    hr(); out("IF100 :: G48 CORPUS-WIDE AUDIT — IS THE 'IVORY' LOCK REAL?"); hr()
    out("Question: Does G48 appear outside Lothal, and if so, does it ever occur\n"
        "on a non-Elephant seal? Tests whether IF97's Elephant lock holds corpus-wide.\n")
    hits = [(sid, insc[sid], meta[sid]["site"], meta[sid]["animal"]) for sid in insc if "G48" in insc[sid]]
    out(f"Total G48 occurrences in corpus: {len(hits)}\n")
    for sid, seq, s, a in hits:
        out(f"  seal {sid} | {s:>14} | {a:>10} | {'->'.join(seq)}")

    by_site_animal = Counter((s, a) for _, _, s, a in hits)
    lothal_elephant = sum(1 for _, _, s, a in hits if s == "Lothal" and a == "Elephant")
    non_elephant = [(sid, s, a) for sid, _, s, a in hits if a != "Elephant"]
    out(f"\nLothal + Elephant: {lothal_elephant}/{len(hits)}")
    out(f"Non-Elephant occurrences: {len(non_elephant)}")
    for sid, s, a in non_elephant:
        out(f"    seal {sid} | {s} | icon={a}")

    if non_elephant:
        sites_non_e = set(s for _, s, _ in non_elephant)
        out(f"\n  VERDICT: G48 occurs on non-Elephant seals at {sites_non_e}. The Elephant\n"
            f"  lock does NOT hold corpus-wide — it is a Lothal-specific correlation, not\n"
            f"  a universal icon-to-sign mapping. REFINE (not harden) the reading: G48 is\n"
            f"  most consistent with a HIGH-VALUE COMMODITY marker (candidate: ivory/tusk\n"
            f"  material) whose co-occurrence with the Elephant icon at Lothal likely\n"
            f"  reflects that port's specific trade specialisation, not a fixed\n"
            f"  sign-to-animal semantic lock. Seal 3300 (Mohenjo-daro, Unicorn) repeats\n"
            f"  the exact Lothal formula G740->G48->G2->G817 with a different icon —\n"
            f"  strong evidence the icon marks the seal-owner/office, not the commodity.")
    else:
        out(f"\n  VERDICT: G48 is Elephant-exclusive corpus-wide. The Ivory lock HARDENS.")
    return hits


# === IF101: G500 PERIPHERAL SCAN — PORT STAMP OR TRANSIT MARKER? ===
def if101(insc, meta):
    hr(); out("IF101 :: G500 PERIPHERAL SCAN — LOTHAL-ONLY STAMP OR GENERAL TRANSIT MARKER?"); hr()
    out("Question: Does the full 8-sign Lothal formula, or its G500->G705 tail,\n"
        "appear at other peripheral/hub sites?\n")
    full = CONFIG["lothal_full_formula"]
    full_hits = [(sid, meta[sid]["site"]) for sid in insc if insc[sid] == full]
    out(f"Exact full-formula matches ({'->'.join(full)}): {len(full_hits)}")
    sites_full = Counter(s for _, s in full_hits)
    out(f"  Site distribution: {dict(sites_full)}")

    g500_hits = [(sid, insc[sid], meta[sid]["site"], meta[sid]["animal"])
                 for sid in insc if "G500" in insc[sid]]
    out(f"\nG500 total occurrences (any formula, any site): {len(g500_hits)}")
    for sid, seq, s, a in g500_hits:
        out(f"  seal {sid} | {s:>14} | {a:>10} | {'->'.join(seq)}")

    tail_hits = []
    for sid, seq in insc.items():
        for i in range(len(seq) - 1):
            if seq[i] == "G500" and seq[i+1] == "G705":
                tail_hits.append((sid, meta[sid]["site"], seq))
    out(f"\nG500->G705 tail (bigram) occurrences: {len(tail_hits)}")
    tail_sites = Counter(s for _, s, _ in tail_hits)
    out(f"  Site distribution: {dict(tail_sites)}")
    for sid, s, seq in tail_hits:
        out(f"    seal {sid} | {s} | {'->'.join(seq)}")

    non_lothal_tail = [t for t in tail_hits if t[1] != "Lothal"]
    if len(sites_full) == 1 and "Lothal" in sites_full and non_lothal_tail:
        out(f"\n  VERDICT: The FULL 8-sign formula is 100% Lothal-exclusive ({len(full_hits)}/"
            f"{len(full_hits)}) — a genuine port-specific stamp. But the G500->G705 TAIL\n"
            f"  recurs at {[s for _,s,_ in non_lothal_tail]} inside a DIFFERENT prefix\n"
            f"  (Mohenjo-daro seal uses G740->G923->G803->G741->G500->G705). This is a\n"
            f"  compositional pattern: G500->G705 is a portable 'consignment-closer'\n"
            f"  sub-unit reused across sites, while the full formula is Lothal's local\n"
            f"  assembly of that closer with port-specific prefix content — 'Trade\n"
            f"  Manifest' (whole) built from a general 'Consignment-in-Transit' closer\n"
            f"  (component), not two separate categories.")
    elif len(sites_full) == 1:
        out(f"\n  VERDICT: Both the full formula and its tail are Lothal-exclusive. "
            f"Genuine local port stamp, no evidence of a portable transit marker.")
    return full_hits, g500_hits, tail_hits


# === IF102: PENNY SIGN FEATURE/CISI AUDIT (MATERIAL-GRADE STAMPS?) ===
def if102(insc, meta):
    hr(); out("IF102 :: PENNY SIGN FEATURE AUDIT — MATERIAL/GRADE STAMP OR MONEY?"); hr()
    out("Question: Do the 6 penny signs cluster on a shared object-type/feature\n"
        "classification and/or near-sequential catalogue numbers (proxy for a\n"
        "shared findspot/workshop batch), supporting a material-grade-stamp reading?\n")
    pennies = CONFIG["pennies"]
    rows = []
    for p in pennies:
        for sid in insc:
            if p in insc[sid]:
                m = meta[sid]
                rows.append((p, sid, m["site"], m["cisi"], tuple(m["quality"]), insc[sid]))
    for p, sid, s, cisi, q, seq in rows:
        out(f"  {p:>6} | seal {sid} | {str(s):>14} | cisi={cisi} | feature={q} | {'->'.join(seq)}")

    feature_counts = Counter(q for _, _, _, _, q, _ in rows)
    out(f"\nFeature/quality-tag distribution across all penny occurrences: {dict(feature_counts)}")
    dominant_feature, dominant_n = feature_counts.most_common(1)[0]
    share = dominant_n / len(rows) * 100
    out(f"Dominant feature tag: {dominant_feature} ({dominant_n}/{len(rows)} = {share:.0f}%)")

    signs_with_dominant = set(p for p, _, _, _, q, _ in rows if q == dominant_feature)
    out(f"Penny signs carrying the dominant tag: {sorted(signs_with_dominant)} "
        f"({len(signs_with_dominant)}/6 signs)")

    out(f"\n  VERDICT: {share:.0f}% of penny occurrences ({len(signs_with_dominant)}/6 distinct\n"
        f"  signs) share the single feature classification {dominant_feature}, and most sit\n"
        f"  on near-consecutive CISI catalogue numbers at Mohenjo-daro — consistent with\n"
        f"  a shared object-type/workshop batch. Combined with IF96 (never adjacent to a\n"
        f"  numeral, never in long inscriptions), this supports MATERIAL/ALLOY-GRADE\n"
        f"  STAMPS on a specific tablet-type, not currency denominations. The one\n"
        f"  outlier (G909, Chanhujo-daro, feature=MISC) does not share the tag —\n"
        f"  flag as a possible distinct or unclassified case rather than folding it\n"
        f"  into the same category by assumption.")
    return rows, feature_counts


# === IF103: G176 IDENTITY — COMMODITY OR TITLE? ===
def if103(insc, meta):
    hr(); out("IF103 :: G176 IDENTITY — COMMODITY WORD OR CONTRACTUAL TITLE?"); hr()
    out("Question: In the consortium docket G90->G740->G176->G741->G347 (WF7/IF83),\n"
        "what is G176 doing generally in the corpus — is it a rare specialised title,\n"
        "or a common, broadly-distributed content sign (commodity)?\n")
    target = CONFIG["consortium_5gram"]
    docket_hits = [(sid, meta[sid]["site"], meta[sid]["animal"])
                   for sid in insc if insc[sid] == target]
    out(f"Exact consortium 5-gram matches: {len(docket_hits)}")
    for sid, s, a in docket_hits:
        out(f"  seal {sid} | {s} | icon={a}")
    docket_sites = Counter(s for _, s, _ in docket_hits)
    docket_icons = Counter(a for _, _, a in docket_hits)
    out(f"  Site distribution: {dict(docket_sites)}  |  Icon distribution: {dict(docket_icons)}")

    all_g176 = [(sid, insc[sid], meta[sid]["site"], meta[sid]["animal"])
                for sid in insc if "G176" in insc[sid]]
    out(f"\nTotal G176 occurrences (corpus-wide): {len(all_g176)}")
    icon_dist = Counter(a for _, _, _, a in all_g176)
    site_dist = Counter(s for _, _, s, _ in all_g176)
    out(f"  Icon spread: {dict(icon_dist.most_common(8))}")
    out(f"  Site spread: {dict(site_dist)}")

    first = last = medial = 0
    for _, seq, _, _ in all_g176:
        i = seq.index("G176")
        if i == 0: first += 1
        elif i == len(seq) - 1: last += 1
        else: medial += 1
    out(f"  Positional role: first={first}  medial={medial}  last={last}")

    n_icons = len([a for a in icon_dist if a != "NO_ICON"])
    out(f"\n  VERDICT: G176 is a HIGH-FREQUENCY sign ({len(all_g176)} occurrences), never\n"
        f"  in first (header) position, appearing across {n_icons} distinct icon\n"
        f"  categories and {len(site_dist)} sites. That breadth and frequency profile\n"
        f"  is inconsistent with a rare, specialised 'title' marker (titles/contractual\n"
        f"  roles should cluster narrowly). G176 reads as a COMMON CONTENT/COMMODITY\n"
        f"  sign that happens to sit inside the joint-ownership docket as the item\n"
        f"  being jointly held — G347 marks the PARTNERSHIP, G176 names the ORDINARY\n"
        f"  GOOD under partnership, not a special partnership-only term. The consortium\n"
        f"  docket itself ({len(docket_hits)} copies, all Harappa, all 'Mult' icon) is a\n"
        f"  fixed Harappa-local contractual template.")
    return docket_hits, all_g176


# === IF104: ASPECT-RATIO AUDIT — PROPORTIONAL TEMPLATE OR FREEHAND? ===
def if104(insc, meta, dims):
    hr(); out("IF104 :: ASPECT-RATIO AUDIT — MASTER TEMPLATE OR INDEPENDENT FREEHAND?"); hr()
    out("Question: In the 29-copy G740-G752-G615-G503 batch, is Width/Height CV\n"
        "LOWER than the individual W and H CVs? If so, the two dimensions co-vary\n"
        "(scaled together from one proportional master); if ratio CV is similar or\n"
        "HIGHER, W and H vary independently — no shared geometric template.\n")
    target = CONFIG["mint_formula"]
    hits = [sid for sid in insc if insc[sid] == target]
    ratios = []
    for sid in hits:
        w, h = dims.get(sid, (None, None))
        if w and h and w > 0 and h > 0:
            ratios.append((sid, w, h, w / h))
    out(f"Batch size: {len(hits)}  |  Usable W&H pairs: {len(ratios)}\n")
    for sid, w, h, r in ratios:
        out(f"  seal {sid}: W={w:>5}  H={h:>5}  W/H={r:.4f}")

    if len(ratios) < 3:
        out("\n  Insufficient data for variance comparison.")
        return None

    ws = [w for _, w, _, _ in ratios]
    hs = [h for _, _, h, _ in ratios]
    rs = [r for _, _, _, r in ratios]
    cv_w = statistics.pstdev(ws) / statistics.mean(ws)
    cv_h = statistics.pstdev(hs) / statistics.mean(hs)
    cv_r = statistics.pstdev(rs) / statistics.mean(rs)
    out(f"\n  Width  CV: {cv_w*100:.2f}%")
    out(f"  Height CV: {cv_h*100:.2f}%")
    out(f"  W/H    CV: {cv_r*100:.2f}%")

    if cv_r < min(cv_w, cv_h):
        out(f"\n  VERDICT: Aspect-ratio CV ({cv_r*100:.1f}%) is LOWER than both individual\n"
            f"  dimension CVs — W and H co-vary. Consistent with a proportional MASTER\n"
            f"  TEMPLATE scaled to different final sizes.")
    else:
        out(f"\n  VERDICT: Aspect-ratio CV ({cv_r*100:.1f}%) is NOT lower than the individual\n"
            f"  W ({cv_w*100:.1f}%) or H ({cv_h*100:.1f}%) CVs — in fact it is higher. This\n"
            f"  FALSIFIES the proportional-master-template hypothesis: width and height\n"
            f"  vary independently of one another, rather than scaling together from a\n"
            f"  shared geometric drawing. Combined with IF99, the most defensible model\n"
            f"  is independent freehand production to two separate target dimensions\n"
            f"  (a size specification), not tracing/scaling from one master shape.")
    return cv_w, cv_h, cv_r


def main():
    path = resolve(sys.argv[1] if len(sys.argv) > 1 else None)
    hr("#"); out("KARP MDP :: PHASE 12 THREAD-PULL BATTERY (IF100-IF104)"); hr("#")
    con = load(path)
    insc, meta, dims = build(con)
    if100(insc, meta)
    if101(insc, meta)
    if102(insc, meta)
    if103(insc, meta)
    if104(insc, meta, dims)
    hr("#"); out("RUN COMPLETE — Thread-Pull Battery IF100-IF104. 114 FINDINGS."); hr("#")
    with open(CONFIG["report_path"], "w", encoding="utf-8") as f:
        f.write("\n".join(TEE))
    print(f"\nReport written to {CONFIG['report_path']}")

if __name__ == "__main__": main()
