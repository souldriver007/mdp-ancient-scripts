#!/usr/bin/env python3
"""
indus_information_density.py — KARP MDP Phase 20: Information Density Battery
(IF148 registry precision, IF149 northern artery, IF150 the universal zero sign)
Adrian Sharman / SoulDriver Research. Glass Box. Stdlib only.
"""
import sqlite3, sys, os, math
from collections import defaultdict, Counter

CONFIG = {"report_path": "indus_information_density_report.txt",
          "fixed_depts": ["Unicorn", "Zebu", "Gaur"],
          "mobile_depts": ["Hare", "Othr"],
          "strokes": {f"G{i}" for i in range(1, 11)},
          "known_closers": {"G817","G820","G861","G741","G60","G920","G501","G104"},
          "known_headers": {"G740","G700","G520","G400","G390"}}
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
    if "steatite" in m: return "Steatite"
    if "clay" in m: return "Clay"
    return "Other"

def build(con):
    seqs = defaultdict(list)
    for sid, idx, gid in con.execute("SELECT seal_id, idx, glyph_id FROM glyph_sequence"):
        seqs[sid].append((idx, f"G{gid}"))
    insc = {sid: [g for _, g in sorted(v)] for sid, v in seqs.items()}
    icon = dict(con.execute("SELECT seal_id, animal FROM iconography"))
    site = dict(con.execute("SELECT seal_id, site_name FROM seal"))
    mat = {}
    for sid, m in con.execute("SELECT seal_id, material FROM seal"):
        mat[sid] = norm_mat(m)
    variant_signs = set()
    for g1, g2 in con.execute("SELECT glyph_id_1, glyph_id_2 FROM glyph_similarity"):
        variant_signs.add(f"G{g2}")
    out(f"[corpus] {len(insc):,} inscribed, {sum(len(s) for s in insc.values()):,} tokens")
    return insc, icon, site, mat, variant_signs


def main():
    path = resolve(sys.argv[1] if len(sys.argv) > 1 else None)
    hr("#"); out("KARP MDP :: PHASE 20 INFORMATION DENSITY BATTERY (IF148-IF150, 150th FINDING)"); hr("#")
    con = load(path)
    insc, icon, site, mat, variant_signs = build(con)

    def get_icon(sid): return (icon.get(sid) or "").strip() or "NO_ICON"
    def get_site(sid): return (site.get(sid) or "").strip() or "Unknown"

    # === IF148: REGISTRY PRECISION -- TICK USAGE RATE ===
    hr(); out("IF148 :: REGISTRY PRECISION -- TICK/ALLOGRAPH RATE, FIXED vs MOBILE"); hr()
    out("Question: Do Fixed (Registry) departments use allograph/tick variant signs\n"
        "at a higher rate than Mobile (Production) departments?\n")

    def tick_rate(depts):
        total = 0; variant = 0; n_objs = 0
        for sid, seq in insc.items():
            if get_icon(sid) not in depts: continue
            n_objs += 1
            for g in seq:
                total += 1
                if g in variant_signs: variant += 1
        return total, variant, n_objs

    ft, fv, fo = tick_rate(CONFIG["fixed_depts"])
    mt, mv, mo = tick_rate(CONFIG["mobile_depts"])
    out(f"FIXED ({'+'.join(CONFIG['fixed_depts'])}): n_objs={fo} tokens={ft} variant={fv} "
        f"rate={fv/ft*100:.3f}%")
    out(f"MOBILE ({'+'.join(CONFIG['mobile_depts'])}): n_objs={mo} tokens={mt} variant={mv} "
        f"rate={mv/mt*100:.3f}%")
    out("\nPer-department breakdown:")
    for d in CONFIG["fixed_depts"] + CONFIG["mobile_depts"]:
        t, v, o = tick_rate([d])
        out(f"  {d}: n_objs={o} tokens={t} variant={v} rate={v/t*100:.3f}%" if t else f"  {d}: no tokens")
    out("\n  VERDICT: check whether ALL mobile departments individually show a lower\n"
        "  rate than ALL fixed departments. If one mobile department (e.g. the Mint)\n"
        "  matches the fixed rate while another (e.g. Hare) shows near-zero, the\n"
        "  Mobile-vs-Fixed framing is not clean -- the effect may be specific to one\n"
        "  production line rather than a general category difference.")

    # === IF149: THE NORTHERN ARTERY ===
    hr(); out("IF149 :: THE NORTHERN ARTERY -- HARAPPA(STEATITE) -> MOHENJO-DARO(CLAY)"); hr()
    out("Question: Is there a rare, specific commodity marker (analogous to G48's\n"
        "Mohenjo-daro->Lothal signature) showing Harappa as originator (Steatite)\n"
        "and Mohenjo-daro as recipient (Clay)?\n")
    formula_site_mat = defaultdict(lambda: defaultdict(Counter))
    for sid, seq in insc.items():
        if len(seq) < 2: continue
        formula_site_mat[tuple(seq)][get_site(sid)][mat.get(sid, "Other")] += 1

    candidates = []
    for formula, sd in formula_site_mat.items():
        hs = sd.get("Harappa", Counter()).get("Steatite", 0)
        mc = sd.get("Mohenjo-daro", Counter()).get("Clay", 0)
        if hs >= 1 and mc >= 1 and len(formula) >= 2:
            candidates.append((formula, hs, mc, dict(sd)))
    candidates.sort(key=lambda x: -(x[1] + x[2]))
    out(f"Formula-level candidates (len>=2, Harappa-Steatite AND Mohenjo-daro-Clay present): "
        f"{len(candidates)}")
    for formula, hs, mc, sd in candidates[:10]:
        out(f"  {'->'.join(formula)} | HarappaSteatite={hs} MohenjoDaroClay={mc} | {sd}")

    out("\n  VERDICT: if candidates are absent, or only match already-known generic\n"
        "  reused formulas (not single batches) or ubiquitous Universal-tier signs,\n"
        "  this is a NULL RESULT -- no analog to G48 exists for a reverse Harappa-to-\n"
        "  Mohenjo-daro trade direction. The G48/Lothal pattern (IF146) may be a\n"
        "  genuine one-off tied to Lothal's specific port role.")

    # === IF150: THE UNIVERSAL ZERO SIGN ===
    hr(); out("IF150 :: THE UNIVERSAL ZERO SIGN -- LOWEST-ENTROPY MEDIAL SIGN"); hr()
    out("Question: Is there a medial (non-header, non-closer) sign so predictable\n"
        "in what follows it that it functions as a fixed structural marker rather\n"
        "than a free content word?\n")
    strokes = CONFIG["strokes"]
    first_c = Counter(); last_c = Counter(); any_c = Counter()
    next_given = defaultdict(Counter)
    for sid, seq in insc.items():
        if len(seq) < 2: continue
        first_c[seq[0]] += 1; last_c[seq[-1]] += 1
        for i, g in enumerate(seq):
            any_c[g] += 1
            if i < len(seq) - 1:
                next_given[g][seq[i+1]] += 1

    def h_of_next(g):
        c = next_given[g]; total = sum(c.values())
        if total == 0: return None, 0
        h = -sum((v/total) * math.log2(v/total) for v in c.values())
        return h, total

    candidates = []
    for g in any_c:
        if any_c[g] < 15 or g in strokes or g in CONFIG["known_closers"] or g in CONFIG["known_headers"]:
            continue
        fp = first_c.get(g, 0) / any_c[g]
        lp = last_c.get(g, 0) / any_c[g]
        if fp > 0.7 or lp > 0.7: continue
        h, n_next = h_of_next(g)
        if h is None or n_next < 10: continue
        candidates.append((g, h, n_next, any_c[g]))
    candidates.sort(key=lambda x: x[1])

    out(f"{'Sign':>6} {'H(next|sign)':>13} {'n_transitions':>14} {'total_freq':>11}  top_successor")
    for g, h, n_next, freq in candidates[:10]:
        top = next_given[g].most_common(1)[0]
        out(f"{g:>6} {h:>13.3f} {n_next:>14} {freq:>11}  {top}")

    if candidates:
        winner, h, n_next, freq = candidates[0]
        out(f"\n[DEEP-DIVE ON WINNER: {winner}]")
        hits = []
        for sid, seq in insc.items():
            if winner in seq:
                i = seq.index(winner)
                hits.append((sid, seq, i, len(seq), get_icon(sid), get_site(sid)))
        icon_c = Counter(h2[4] for h2 in hits)
        site_c = Counter(h2[5] for h2 in hits)
        pos_c = Counter("first" if h2[2] == 0 else ("last" if h2[2] == h2[3]-1 else "medial") for h2 in hits)
        out(f"  total occurrences: {len(hits)}")
        out(f"  icon distribution: {dict(icon_c)}")
        out(f"  site distribution: {dict(site_c)}")
        out(f"  positional role: {dict(pos_c)}")
        for sid, seq, i, l, a, s in hits:
            out(f"    seal {sid} | {s} | {a} | pos={i}/{l-1} | {'->'.join(seq)}")

    out("\n  VERDICT: a sign with H(next|sign)=0 (or near-zero) that is also 100% medial,\n"
        "  spans multiple sites, and spans multiple icon departments is best read as a\n"
        "  FIXED STRUCTURAL COMPOUND bound to its successor (and often to the header\n"
        "  slot), not a free-standing content word -- the clearest sub-header/content\n"
        "  structural element found beyond IF90's template itself.")

    hr("#"); out("RUN COMPLETE — Information Density Battery (IF148, IF149, IF150). 150 FINDINGS."); hr("#")
    with open(CONFIG["report_path"], "w", encoding="utf-8") as f:
        f.write("\n".join(TEE))
    print(f"\nReport written to {CONFIG['report_path']}")

if __name__ == "__main__": main()
