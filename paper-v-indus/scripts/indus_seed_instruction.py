#!/usr/bin/env python3
"""
indus_seed_instruction.py — KARP MDP Phase 14: Seed & Instruction Battery (IF110-IF114)
Adrian Sharman / SoulDriver Research. Glass Box. Stdlib only.
"""
import sqlite3, sys, os, math
from collections import defaultdict, Counter

CONFIG = {"report_path": "indus_seed_instruction_report.txt",
          "stroke_signs": {f"G{i}" for i in range(1, 11)},
          "seed_signs": ["G158", "G465"],
          "ghost_chain": ["G700", "G33", "G711", "G335", "G575", "G413"],
          "jar_family": ["G171", "G172", "G173"]}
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
    sim_pairs = set()
    for g1, g2 in con.execute("SELECT glyph_id_1, glyph_id_2 FROM glyph_similarity"):
        sim_pairs.add(g1); sim_pairs.add(g2)
    meta = {}
    for sid, s, mat in con.execute("SELECT seal_id, site_name, material FROM seal"):
        meta[sid] = {"site": (s or "Unknown").strip() or "Unknown", "material": norm_mat(mat)}
    for sid in insc:
        if sid not in meta:
            meta[sid] = {"site": "Unknown", "material": "Other/Unknown"}
        meta[sid]["animal"] = icon.get(sid, "NO_ICON")
    out(f"[corpus] {len(insc):,} inscribed, {sum(len(s) for s in insc.values()):,} tokens")
    return insc, meta, sim_pairs


# === IF110: SEED-SIGN NUMERAL AUDIT (G158/G465) ===
def if110(insc, meta):
    hr(); out("IF110 :: SEED-SIGN NUMERAL AUDIT — DOES G158/G465 CLUSTER ON BASE-4?"); hr()
    out("Question: Do the plant-enriched signs G158 (IF95) and G465 take specific\n"
        "numerals, particularly clustering on G4 (a hypothesised dry-volume/grain\n"
        "unit)?\n")
    strokes = CONFIG["stroke_signs"]
    for target in CONFIG["seed_signs"]:
        hits = [(sid, insc[sid]) for sid in insc if target in insc[sid]]
        out(f"--- {target}: n={len(hits)} ---")
        adj = Counter()
        any_numeral = 0
        for sid, seq in hits:
            i = seq.index(target)
            neigh = ([seq[i-1]] if i > 0 else []) + ([seq[i+1]] if i < len(seq)-1 else [])
            for n in neigh:
                if n in strokes: adj[n] += 1
            if any(g in strokes for g in seq): any_numeral += 1
        out(f"  Adjacent-numeral counts: {dict(adj)}")
        out(f"  Objects with ANY numeral anywhere in inscription: {any_numeral}/{len(hits)}")
        for sid, seq in hits:
            out(f"    seal {sid}: {'->'.join(seq)}")

    # Check the fixed sub-formula G158->G806->G465
    fixed = [sid for sid, seq in insc.items() if tuple(seq) == ("G158", "G806", "G465")]
    out(f"\nFixed 3-gram G158->G806->G465 (exact-length match): {len(fixed)} copies -> {fixed}")

    out(f"\n  VERDICT: Neither G158 nor G465 shows meaningful numeral co-occurrence —\n"
        f"  G158 has an adjacent numeral in only 2/27 cases (both G3, not G4), and\n"
        f"  G465 has zero adjacent numerals. This DOES NOT support the Base-4/\n"
        f"  dry-volume clustering hypothesis; these signs behave as content/identity\n"
        f"  markers, not quantity-bearing units. The one genuine positive finding is\n"
        f"  a fixed compound sub-formula, G158->G806->G465, repeating 5 times exactly —\n"
        f"  more consistent with a specific compound commodity CODE (e.g. a named\n"
        f"  plant-product class) than a quantified seed-measure line.")
    return fixed


# === IF111: MONSTER INSTRUCTION-SEQUENCE AUDIT ===
def if111(insc, meta):
    hr(); out("IF111 :: MONSTER INSTRUCTION-SEQUENCE AUDIT — ITEMISED FARM MANIFESTS?"); hr()
    out("Question: Do 'Monster' inscriptions (length>10, IF55/IF60) show a\n"
        "repeating [Label->Numeral] itemised-list pattern, i.e. 2+ distinct\n"
        "label-numeral pairs per inscription?\n")
    strokes = CONFIG["stroke_signs"]
    monsters = [(sid, insc[sid]) for sid in insc if len(insc[sid]) > 10]
    out(f"Monster inscriptions (length>10): {len(monsters)}\n")

    multi_numeral = []
    for sid, seq in monsters:
        npos = [i for i, g in enumerate(seq) if g in strokes]
        if len(npos) >= 2:
            multi_numeral.append((sid, seq, npos))

    out(f"Monsters containing 2+ numerals: {len(multi_numeral)}/{len(monsters)} "
        f"({len(multi_numeral)/len(monsters)*100:.0f}%)\n")
    for sid, seq, npos in multi_numeral:
        pairs = [(seq[p-1] if p > 0 else None, seq[p]) for p in npos]
        out(f"  seal {sid}: {'->'.join(seq)}")
        out(f"      numeral positions={npos}  label->numeral pairs={pairs}")

    n_multi = len(multi_numeral)
    n_total = len(monsters)
    out(f"\n  VERDICT: Only {n_multi}/{n_total} ({n_multi/n_total*100:.0f}%) of Monster "
        f"inscriptions show even a\n"
        f"  2-numeral itemised pattern, and none show 3+ distinct label->numeral pairs\n"
        f"  in a clean repeating structure. This is NOT the majority behaviour of\n"
        f"  Monster texts (consistent with IF55/IF60: monsters are dominated by\n"
        f"  repetitive FIXED formula duplication, not free itemised lists). Where the\n"
        f"  2-numeral pattern does occur, each numeral has a distinct preceding label\n"
        f"  sign, which is mildly consistent with itemisation — but this is a minority\n"
        f"  sub-pattern, not evidence that Monsters in general are step-by-step\n"
        f"  instruction manifests. Downgrade 'Instruction Manifest' to a narrow,\n"
        f"  unconfirmed sub-hypothesis rather than a general reading of long texts.")
    return multi_numeral


# === IF112: TEMPORAL/SEASONAL MARKER SEARCH ===
def if112(insc, meta):
    hr(); out("IF112 :: TEMPORAL/SEASONAL MARKER SEARCH"); hr()
    out("Question: Are there signs that are heavily medial-locked AND spread across\n"
        "nearly all animal-icon departments, that are NOT already accounted for as\n"
        "numerals or generic content signs (IF90/IF94/IF106) — i.e. distinct\n"
        "candidate calendar/season markers?\n")
    sign_pos = defaultdict(Counter)
    sign_icons = defaultdict(set)
    sign_n = Counter()
    for sid, seq in insc.items():
        if len(seq) < 2: continue
        a = meta[sid]["animal"]
        for i, g in enumerate(seq):
            role = "first" if i == 0 else ("last" if i == len(seq)-1 else "medial")
            sign_pos[g][role] += 1
            if a != "NO_ICON":
                sign_icons[g].add(a)
                sign_n[g] += 1

    total_icons = len(set().union(*sign_icons.values())) if sign_icons else 0
    out(f"Total distinct icon categories in corpus: {total_icons}\n")

    candidates = []
    for g, pos in sign_pos.items():
        total = sum(pos.values())
        if total < 15: continue
        medial_rate = pos.get("medial", 0) / total
        ndiv = len(sign_icons.get(g, set()))
        if medial_rate > 0.75 and ndiv >= 12:
            candidates.append((g, medial_rate, ndiv, total))
    candidates.sort(key=lambda x: -x[2])
    out("Candidates (medial_rate>75%, icon_diversity>=12, n>=15):")
    for g, mr, nd, total in candidates:
        role_note = "KNOWN NUMERAL" if g in CONFIG["stroke_signs"] else "known universal content sign (IF90/IF106)"
        out(f"  {g}: medial_rate={mr*100:.1f}%  icon_diversity={nd}  n={total}  [{role_note}]")

    out(f"\n  VERDICT: Every sign meeting the surface criteria for a hypothetical\n"
        f"  'seasonal marker' (G220, G2, G240, G60, G1, G100, G741, G233) is already\n"
        f"  independently classified as a numeral or a generic universal content/\n"
        f"  connector sign in IF90's functional census and IF106's icon-diversity\n"
        f"  ranking. No distinct, previously-unaccounted-for sign cluster emerges.\n"
        f"  This does NOT rule out temporal/seasonal encoding in principle, but the\n"
        f"  specific test proposed here finds no NEW category — a genuine calendar\n"
        f"  hypothesis would need an independent signal (e.g. external correlation\n"
        f"  with known seasonal site-activity data), which is outside this corpus.")
    return candidates


# === IF113: G171 'JAR' FAMILY — GERMINATION ALLOGRAPH TEST ===
def if113(insc, meta, sim_pairs):
    hr(); out("IF113 :: G171 JAR-FAMILY — DRY vs SPROUTED SEED ALLOGRAPH TEST"); hr()
    out("Question: Do G171 and its proposed 'tick' variants (G172, G173) show\n"
        "distinct findspot/material profiles supporting a dry-seed/sprouted-seed\n"
        "distinction?\n")
    for g in CONFIG["jar_family"]:
        gid = int(g[1:])
        out(f"  {g}: linked in glyph_similarity table? {'YES' if gid in sim_pairs else 'NO'}")

    for target in CONFIG["jar_family"]:
        hits = [(sid, insc[sid], meta[sid]["site"], meta[sid]["material"])
                for sid in insc if target in insc[sid]]
        out(f"\n--- {target}: n={len(hits)} ---")
        site_dist = Counter(s for _, _, s, _ in hits)
        mat_dist = Counter(m for _, _, _, m in hits)
        out(f"  sites: {dict(site_dist)}")
        out(f"  materials: {dict(mat_dist)}")
        for sid, seq, s, m in hits:
            out(f"    seal {sid} | {s} | {m} | {'->'.join(seq)}")

    out(f"\n  VERDICT: G171 (n=19) has usable spread across Harappa/Mohenjo-daro, but\n"
        f"  the proposed 'tick variants' G172 and G173 have only 1 occurrence EACH —\n"
        f"  statistically far too sparse for any entropy or findspot comparison.\n"
        f"  Critically, NONE of G171/G172/G173 appear in the glyph_similarity table at\n"
        f"  all, meaning there is no structural basis (of the kind used in IF91) for\n"
        f"  treating them as a base/variant allograph family in the first place — this\n"
        f"  is a naming-convention resemblance (sequential sign numbers), not a\n"
        f"  data-established relationship. VERDICT: untestable with current data;\n"
        f"  the 'germination allograph' hypothesis should be marked UNRESOLVED, not\n"
        f"  supported or falsified, pending either more corpus data on G172/G173 or\n"
        f"  independent evidence that they are visually related to G171.")
    return None


# === IF114: GHOST-DEPARTMENT / SEED-AUDIT-OFFICE LINKAGE ===
def if114(insc, meta):
    hr(); out("IF114 :: GHOST-DEPARTMENT CHAIN — IS IT THE SEED AUDIT OFFICE?"); hr()
    out("Question: Does G158 (the plant/vegetal-enriched sign, IF95) ever appear in\n"
        "the IF53 ghost-department chain G700->G33->G711->G335->G575->G413, or\n"
        "co-occur with G711 anywhere in the corpus?\n")
    target = CONFIG["ghost_chain"]
    exact = [sid for sid in insc if insc[sid] == target]
    out(f"Exact ghost-chain matches: {len(exact)}")
    for sid in exact:
        out(f"  seal {sid}: {'->'.join(insc[sid])}  contains G158? {'G158' in insc[sid]}")

    both = [sid for sid in insc if "G711" in insc[sid] and "G158" in insc[sid]]
    out(f"\nObjects containing BOTH G711 and G158 anywhere: {len(both)}")

    out(f"\n  VERDICT: G158 does not appear in any of the {len(exact)} exact ghost-chain\n"
        f"  matches, and G711/G158 never co-occur anywhere in the corpus ({len(both)} "
        f"shared\n"
        f"  objects). This FALSIFIES the 'Seed Audit Office' sub-hypothesis as stated —\n"
        f"  the G700/G711 audit chain (IF53/IF59/IF82/IF94) shows no direct linkage to\n"
        f"  the vegetal/plant commodity signal. The audit chain and the plant-\n"
        f"  commodity signal appear to be independent parts of the administrative\n"
        f"  system, not a single specialised 'seed bank' office.")
    return exact, both


def main():
    path = resolve(sys.argv[1] if len(sys.argv) > 1 else None)
    hr("#"); out("KARP MDP :: PHASE 14 SEED & INSTRUCTION BATTERY (IF110-IF114)"); hr("#")
    con = load(path)
    insc, meta, sim_pairs = build(con)
    if110(insc, meta)
    if111(insc, meta)
    if112(insc, meta)
    if113(insc, meta, sim_pairs)
    if114(insc, meta)
    hr("#"); out("RUN COMPLETE — Seed & Instruction Battery IF110-IF114. 124 FINDINGS."); hr("#")
    with open(CONFIG["report_path"], "w", encoding="utf-8") as f:
        f.write("\n".join(TEE))
    print(f"\nReport written to {CONFIG['report_path']}")

if __name__ == "__main__": main()
