#!/usr/bin/env python3
"""
indus_phase4.py
===============
KARP MDP — Indus Phase 4 (Wonder Session 2, Paper V)
Author: Adrian Sharman / SoulDriver Research
Methodology: Glass Box. Stdlib only. Runs read-only on indus.db.

TARGETS
  IF46  Co-Signatures on CLAY — impressed objects bearing 2+ animal icons.
  IF47  Duplicates — identical sign sequence AND identical animal ("Clerk Count").
  IF48  Material-Stroke Shift — same commodity sign, different numerals on
        Faience vs Steatite?
  IF49  Direction Check — is G400 sequence-initial regardless of the
        inscription.direction field (R/L vs L/R)?
  IF50  High-Entropy Clusters — do the 10 longest inscriptions carry
        identifier signs (G321, G850, G923 + empirically-locked identifiers)
        of MULTIPLE animals? (Summary Ledger test.)

USAGE
  python indus_phase4.py [path\\to\\indus.db]
  Output: console + indus_phase4_report.txt
"""

import sqlite3
import sys
import os
import re
from collections import defaultdict, Counter

CONFIG = {
    "report_path": "indus_phase4_report.txt",
    "stroke_glyph_ids": set(range(1, 11)),
    "identifier_signs": ["G321", "G850", "G923"],   # user-specified
    "id_lock_min_count": 5,     # for empirically-derived identifier signs
    "id_lock_min_ratio": 3.0,
    "if48_min_pairings": 3,     # commodity must have >=3 stroke pairings per material
    "n_monsters": 10,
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
    sys.exit("FATAL: indus.db not found. Tried: " + ", ".join(map(str, candidates)))


def load(path):
    src = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    con = sqlite3.connect(":memory:")
    src.backup(con)
    src.close()
    out(f"[load] {path} read-only -> memory ({os.path.getsize(path):,} bytes)")
    return con


def norm_material(m):
    m = (m or "").strip().lower()
    for key in ("steatite", "faience", "copper", "clay", "terracotta",
                "ivory", "silver", "gold", "agate", "bone", "shell",
                "stoneware", "paste", "limestone"):
        if key in m:
            return key.capitalize()
    return "Other/Unknown"


def glyph_num(g):
    m = re.search(r"(\d+)", g)
    return int(m.group(1)) if m else -1


def build_corpus(con):
    seqs = defaultdict(list)
    for sid, idx, gid in con.execute(
            "SELECT seal_id, idx, glyph_id FROM glyph_sequence"):
        seqs[sid].append((idx, f"G{gid}"))
    inscriptions = {sid: [g for _, g in sorted(v)] for sid, v in seqs.items()}

    otype = {}
    for sid, q in con.execute(
            "SELECT f.seal_id, ft.quality FROM iconography_feature f "
            "JOIN feature ft ON ft.quality_id = f.quality_id"):
        otype[sid] = q

    direction = {}
    for sid, comp, d in con.execute(
            "SELECT seal_id, complete, direction FROM inscription"):
        direction[sid] = ((d or "?").strip() or "?", (comp or "?").strip())

    meta = {}
    for sid, site, mat, animal, raw in con.execute(
            "SELECT s.seal_id, s.site_name, s.material, i.animal, i.raw_animal "
            "FROM seal s LEFT JOIN iconography i ON i.seal_id = s.seal_id"):
        meta[sid] = {"site": (site or "Unknown").strip() or "Unknown",
                     "material": norm_material(mat),
                     "animal": (animal or "None").strip() or "None",
                     "raw_animal": (raw or "").strip(),
                     "otype": otype.get(sid, "?"),
                     "direction": direction.get(sid, ("?", "?"))[0],
                     "complete": direction.get(sid, ("?", "?"))[1]}
    for sid, animal, raw in con.execute(
            "SELECT seal_id, animal, raw_animal FROM iconography "
            "WHERE seal_id NOT IN (SELECT seal_id FROM seal)"):
        meta[sid] = {"site": "Unknown", "material": "Other/Unknown",
                     "animal": (animal or "None").strip() or "None",
                     "raw_animal": (raw or "").strip(),
                     "otype": otype.get(sid, "?"),
                     "direction": direction.get(sid, ("?", "?"))[0],
                     "complete": direction.get(sid, ("?", "?"))[1]}
    for sid in list(inscriptions):
        if sid not in meta:
            meta[sid] = {"site": "Unknown", "material": "Other/Unknown",
                         "animal": "None", "raw_animal": "",
                         "otype": otype.get(sid, "?"),
                         "direction": direction.get(sid, ("?", "?"))[0],
                         "complete": direction.get(sid, ("?", "?"))[1]}
    out(f"[corpus] {len(meta):,} objects, {len(inscriptions):,} inscribed, "
        f"{sum(len(s) for s in inscriptions.values()):,} tokens")
    return inscriptions, meta


# ---------------------------------------------------------------------------
# IF46 — CO-SIGNATURES ON CLAY
# ---------------------------------------------------------------------------
def if46(inscriptions, meta):
    hr()
    out("IF46 :: CO-SIGNATURES ON CLAY — MULTI-ICON IMPRESSED OBJECTS")
    hr()
    out("Impressed media = Clay / Terracotta / Paste. Multi-icon markers:\n"
        "explicit '+'-joined raw_animal, or ICIT codes Mult/Comp/CompBull/\n"
        "Scene/T-A-T on those media.\n")
    sep = re.compile(r"[+/&,]")
    cat_codes = ("Mult", "Comp", "CompBull", "Scene", "T-A-T")
    media = ("Clay", "Terracotta", "Paste")
    hits = []
    for sid, m in sorted(meta.items()):
        raw = m["raw_animal"]
        if not raw:
            continue
        is_multi = (len([p for p in sep.split(raw) if p.strip()]) >= 2
                    if sep.search(raw) else raw.split(":")[0] in cat_codes)
        if is_multi and m["material"] in media:
            hits.append((sid, raw, m))
    out(f"Clay-media multi-icon objects: {len(hits)}")
    out(f"\n[GLASS BOX] seal_id | raw code | site | material | type | "
        f"inscription:")
    partner_sites = Counter()
    formulas = Counter()
    for sid, raw, m in hits:
        seq = "->".join(inscriptions.get(sid, [])) or "(uninscribed)"
        formulas[seq] += 1
        partner_sites[m["site"]] += 1
        out(f"  {sid:>5} | {raw:<10} | {m['site']:<14} | {m['material']:<10} "
            f"| {m['otype']:<8} | {seq}")
    out(f"\nSite distribution: "
        + ", ".join(f"{s}={c}" for s, c in partner_sites.most_common()))
    out("Repeated formulas on multi-icon clay (the partnership dockets):")
    for f, c in formulas.most_common():
        if c >= 2:
            out(f"  x{c}: {f}")
    return hits


# ---------------------------------------------------------------------------
# IF47 — DUPLICATES (CLERK COUNT)
# ---------------------------------------------------------------------------
def if47(inscriptions, meta):
    hr()
    out("IF47 :: DUPLICATES — IDENTICAL SEQUENCE + IDENTICAL ANIMAL "
        "(CLERK COUNT)")
    hr()
    groups = defaultdict(list)
    for sid, seq in inscriptions.items():
        a = meta[sid]["animal"]
        if a in ("None", "Unknown") or len(seq) < 2:
            continue
        groups[(tuple(seq), a)].append(sid)
    dups = {k: v for k, v in groups.items() if len(v) >= 2}
    total_objects = sum(len(v) for v in dups.values())
    out(f"Duplicate master-groups (>=2 objects, same sequence + same animal): "
        f"{len(dups)}")
    out(f"Objects involved: {total_objects}  |  CLERK COUNT (distinct "
        f"sequence+animal masters in duplicate use): {len(dups)}")

    out(f"\n[GLASS BOX] All duplicate groups "
        f"(n | animal | sequence | sites | materials | seal_ids):")
    for (seq, a), sids in sorted(dups.items(), key=lambda kv: -len(kv[1])):
        sites = Counter(meta[s]["site"] for s in sids)
        mats = Counter(meta[s]["material"] for s in sids)
        cross = " <== CROSS-SITE" if len([s for s in sites
                                          if s != "Unknown"]) >= 2 else ""
        out(f"  x{len(sids):<3}| {a:<12} | {'->'.join(seq):<40} | "
            f"{','.join(f'{s}x{c}' for s, c in sites.most_common())} | "
            f"{','.join(f'{m}x{c}' for m, c in mats.most_common())} | "
            f"{','.join(map(str, sorted(sids)))}{cross}")
    return dups


# ---------------------------------------------------------------------------
# IF48 — MATERIAL-STROKE SHIFT PER COMMODITY
# ---------------------------------------------------------------------------
def if48(inscriptions, meta):
    hr()
    out("IF48 :: MATERIAL-STROKE SHIFT — SAME COMMODITY, DIFFERENT NUMERALS?")
    hr()
    out("Method: collect (commodity, stroke) ADJACENT pairs (stroke G1-G10\n"
        "immediately before or after a non-stroke sign). Compare stroke\n"
        "distribution per commodity on Steatite vs Faience "
        f"(min {CONFIG['if48_min_pairings']} pairings each).\n")
    strokes = CONFIG["stroke_glyph_ids"]
    mats = ("Steatite", "Faience")
    table = {m: defaultdict(Counter) for m in mats}   # commodity -> stroke cnt
    for sid, seq in inscriptions.items():
        m = meta[sid]["material"]
        if m not in mats:
            continue
        for i, g in enumerate(seq):
            if glyph_num(g) in strokes:
                for j in (i - 1, i + 1):
                    if 0 <= j < len(seq) and glyph_num(seq[j]) not in strokes:
                        table[m][seq[j]][g] += 1

    common = [c for c in table["Steatite"]
              if c in table["Faience"]
              and sum(table["Steatite"][c].values()) >= CONFIG["if48_min_pairings"]
              and sum(table["Faience"][c].values()) >= CONFIG["if48_min_pairings"]]
    out(f"Commodity signs with >= {CONFIG['if48_min_pairings']} stroke "
        f"pairings on BOTH materials: {len(common)}")
    shifts = 0
    out(f"\n[GLASS BOX] commodity | Steatite strokes | Faience strokes | "
        f"modal shift?")
    for c in sorted(common, key=glyph_num):
        st, fa = table["Steatite"][c], table["Faience"][c]
        st_s = ",".join(f"{g}x{n}" for g, n in
                        sorted(st.items(), key=lambda kv: -kv[1]))
        fa_s = ",".join(f"{g}x{n}" for g, n in
                        sorted(fa.items(), key=lambda kv: -kv[1]))
        st_mode = st.most_common(1)[0][0]
        fa_mode = fa.most_common(1)[0][0]
        flip = st_mode != fa_mode
        shifts += flip
        out(f"  {c:<7} | {st_s:<28} | {fa_s:<24} | "
            f"{'SHIFT ' + st_mode + '->' + fa_mode if flip else 'same (' + st_mode + ')'}")
    out(f"\nSUMMARY: {shifts}/{len(common)} shared commodities change their "
        f"modal numeral between Steatite and Faience.")
    return common, shifts


# ---------------------------------------------------------------------------
# IF49 — DIRECTION CHECK (G400 HEADER INVARIANCE)
# ---------------------------------------------------------------------------
def if49(inscriptions, meta):
    hr()
    out("IF49 :: DIRECTION CHECK — IS G400 SEQUENCE-INITIAL IN BOTH "
        "R/L AND L/R TEXTS?")
    hr()
    dirs = Counter(meta[sid]["direction"] for sid in inscriptions)
    out("inscription.direction values across inscribed corpus: "
        + ", ".join(f"{d}={c}" for d, c in dirs.most_common()))

    stats = defaultdict(lambda: Counter())
    examples = defaultdict(list)
    for sid, seq in inscriptions.items():
        if "G400" not in seq:
            continue
        d = meta[sid]["direction"]
        pos = seq.index("G400")
        bucket = ("FIRST" if pos == 0 else
                  "LAST" if pos == len(seq) - 1 else "MIDDLE")
        stats[d][bucket] += 1
        if len(examples[(d, bucket)]) < 3:
            examples[(d, bucket)].append((sid, "->".join(seq)))

    out(f"\nG400 position by direction field:")
    out(f"{'DIRECTION':<12}{'N':>5}{'FIRST':>8}{'MIDDLE':>8}{'LAST':>7}"
        f"{'FIRST %':>9}")
    for d, c in stats.items():
        n = sum(c.values())
        out(f"{d:<12}{n:>5}{c['FIRST']:>8}{c['MIDDLE']:>8}{c['LAST']:>7}"
            f"{100*c['FIRST']/n:>8.1f}%")

    out(f"\n[GLASS BOX] Examples per (direction, position):")
    for (d, b), exs in sorted(examples.items()):
        for sid, s in exs:
            out(f"  dir={d:<6} {b:<7} seal {sid}: {s}")
    out("\nNote: OKR stores glyph_sequence in normalised logical order; if\n"
        "G400 is overwhelmingly FIRST in both R/L and L/R texts, the header\n"
        "role is script-logical, not an artefact of writing direction.")
    return stats


# ---------------------------------------------------------------------------
# IF50 — HIGH-ENTROPY CLUSTERS (SUMMARY LEDGER TEST)
# ---------------------------------------------------------------------------
def if50(inscriptions, meta):
    hr()
    out("IF50 :: HIGH-ENTROPY CLUSTERS — DO THE 10 LONGEST INSCRIPTIONS "
        "CARRY MULTI-ANIMAL IDENTIFIERS?")
    hr()

    # Empirical identifier set: unigrams locked to an animal in short corpus,
    # plus the user-specified trio G321, G850, G923.
    animal_objs = Counter()
    sign_animal = defaultdict(Counter)
    sign_total = Counter()
    for sid, seq in inscriptions.items():
        if len(seq) > 10:
            continue
        a = meta[sid]["animal"]
        animal_objs[a] += 1
        for g in set(seq):
            sign_animal[g][a] += 1
            sign_total[g] += 1
    total = sum(animal_objs.values())

    id_map = {}
    for g, animals in sign_animal.items():
        top, c = animals.most_common(1)[0]
        if top in ("None", "Unknown") or c < CONFIG["id_lock_min_count"]:
            continue
        exp = sign_total[g] * animal_objs[top] / total
        ratio = c / exp if exp else 0
        if ratio >= CONFIG["id_lock_min_ratio"]:
            id_map[g] = (top, ratio, c)
    for g in CONFIG["identifier_signs"]:
        if g not in id_map and sign_total[g]:
            top, c = sign_animal[g].most_common(1)[0]
            exp = sign_total[g] * animal_objs[top] / total if total else 0
            id_map[g] = (top, (c / exp) if exp else 0.0, c)
    out(f"Identifier inventory: {len(id_map)} signs "
        f"(empirical locks >= {CONFIG['id_lock_min_ratio']}x with count >= "
        f"{CONFIG['id_lock_min_count']}, plus specified "
        f"{', '.join(CONFIG['identifier_signs'])}).")
    for g in CONFIG["identifier_signs"]:
        if g in id_map:
            a, r, c = id_map[g]
            out(f"  {g}: primary animal {a} ({r:.1f}x, n={c})")
        else:
            out(f"  {g}: NOT ATTESTED in short corpus")

    monsters = sorted(inscriptions.items(), key=lambda kv: -len(kv[1]))[
        :CONFIG["n_monsters"]]
    out(f"\n[GLASS BOX] The {CONFIG['n_monsters']} longest inscriptions:")
    multi = 0
    for sid, seq in monsters:
        m = meta[sid]
        found = defaultdict(list)
        for i, g in enumerate(seq):
            if g in id_map:
                found[id_map[g][0]].append(f"{g}@{i}")
        n_animals = len(found)
        multi += (n_animals >= 2)
        tag = (f"MULTI-ANIMAL ({n_animals}) <== SUMMARY-LEDGER CANDIDATE"
               if n_animals >= 2 else f"single/none ({n_animals})")
        out(f"\n  seal {sid} | len={len(seq)} | {m['site']} | {m['material']} "
            f"| icon={m['animal']} | dir={m['direction']}  ==> {tag}")
        out(f"    {'->'.join(seq)}")
        for a, sig in sorted(found.items(), key=lambda kv: -len(kv[1])):
            out(f"    identifiers of {a:<12}: {', '.join(sig)}")
    out(f"\nSUMMARY: {multi}/{len(monsters)} of the longest inscriptions "
        f"carry identifier signs of 2+ different animals.")
    return multi


def main():
    path = resolve_data_path(sys.argv[1] if len(sys.argv) > 1 else None)
    hr("#")
    out("KARP MDP :: INDUS PHASE 4 :: Glass Box run (IF46-IF50)")
    hr("#")
    con = load(path)
    inscriptions, meta = build_corpus(con)
    if46(inscriptions, meta)
    if47(inscriptions, meta)
    if48(inscriptions, meta)
    if49(inscriptions, meta)
    if50(inscriptions, meta)
    hr("#")
    out("RUN COMPLETE — Phase 4 targets IF46-IF50.")
    hr("#")
    with open(CONFIG["report_path"], "w", encoding="utf-8") as f:
        f.write("\n".join(TEE))
    print(f"\nReport written to {CONFIG['report_path']}")


if __name__ == "__main__":
    main()
