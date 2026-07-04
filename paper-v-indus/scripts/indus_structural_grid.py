#!/usr/bin/env python3
"""
indus_structural_grid.py
========================
KARP MDP — Indus Valley Structural Grid Analysis (Wonder Session, Paper V)
Author: Adrian Sharman / SoulDriver Research
Methodology: Glass Box — every finding prints its raw supporting data.

Operates on either a raw SQL dump (population-script.sql style) OR a ready
SQLite database (Karp_Indus_Graph\\data\\indus.db). Zero third-party
dependencies — Python 3.8+ stdlib only.

TASKS
  1. Monte Carlo Cross-Site Matcher  — 3/4-gram sequences shared across sites,
                                       1,000-shuffle null, p-value.
  2. Substitution Frame Miner        — N-1 identical "frames", slot-filler
                                       clusters, animal + stroke cross-reference.
  3. Entropy Audit                   — Shannon entropy, Steatite seals vs
                                       Clay sealings.
  4. Directional Topology            — per-site Sender (steatite copy) vs
                                       Receiver (clay copy) counts.

USAGE
  python indus_structural_grid.py [path\\to\\data.sql|data.db]
  Default search order: population-script.sql, data\\indus.db,
  Karp_Indus_Graph\\data\\indus.db, indus.db
  Output: console (Glass Box) + indus_structural_grid_report.txt
"""

import sqlite3
import sys
import os
import math
import random
import re
from collections import defaultdict, Counter

# ---------------------------------------------------------------------------
# CONFIG — adjust only if schema auto-detection misfires
# ---------------------------------------------------------------------------
CONFIG = {
    "report_path": "indus_structural_grid_report.txt",
    "mc_iterations": 1000,
    "mc_seed": 42,                      # reproducibility — Glass Box requirement
    "min_inscription_len": 3,
    "frame_min_fillers": 3,             # frames must offer >= this many distinct slot fillers
    "stroke_glyph_ids": set(range(1, 11)),   # G1..G10 = stroke numerals
    # Manual schema override (leave None for auto-detect):
    "seal_table": None,                 # e.g. "seals"
    "seq_table": None,                  # e.g. "glyph_sequence"
    "col_seal_id": None, "col_site": None, "col_material": None,
    "col_animal": None,
    "col_seq_seal_id": None, "col_position": None, "col_glyph": None,
    # Finding labels (WF-series to avoid collision with session-1 IF34-IF40):
    "labels": {
        1: "WF3 (spec: IF34) — Monte Carlo Cross-Site Matcher",
        2: "WF4 (spec: IF35-IF38) — Substitution Frame Miner",
        3: "WF5 (spec: IF39) — Entropy Audit: Steatite vs Clay",
        4: "WF6 (spec: IF40) — Directional Topology: Senders vs Receivers",
    },
}

TEE = []          # collected report lines


def out(line=""):
    """Print and buffer for the report file."""
    print(line)
    TEE.append(str(line))


def hr(char="=", width=78):
    out(char * width)


# ---------------------------------------------------------------------------
# STAGE 0 — DATA SOURCE RESOLUTION + RAW SQL EXECUTION
# ---------------------------------------------------------------------------
DEFAULT_DATA_PATHS = [
    "population-script.sql",
    os.path.join("data", "indus.db"),
    os.path.join("Karp_Indus_Graph", "data", "indus.db"),
    "indus.db",
]


def resolve_data_path(cli_arg):
    candidates = [cli_arg] if cli_arg else DEFAULT_DATA_PATHS
    for p in candidates:
        if p and os.path.exists(p):
            return p
    sys.exit("FATAL: no data source found. Tried: "
             + ", ".join(str(c) for c in candidates)
             + "\nPass a path explicitly: python indus_structural_grid.py "
               "<file.sql|file.db>")


def load_database(sql_path):
    """Load the corpus from either a raw SQL dump OR a SQLite .db file.

    Detection is by file signature, not extension. SQL-dump path uses
    executescript (fast) with a statement-by-statement fallback that skips
    engine-specific DDL SQLite rejects (logged, Glass Box).
    """
    if not os.path.exists(sql_path):
        sys.exit(f"FATAL: data file not found: {sql_path}")

    with open(sql_path, "rb") as f:
        magic = f.read(16)
    if magic.startswith(b"SQLite format 3"):
        # Ready-built database (e.g. Karp_Indus_Graph\data\indus.db):
        # copy into memory so the source file is never touched (read-only).
        src = sqlite3.connect(f"file:{sql_path}?mode=ro", uri=True)
        con = sqlite3.connect(":memory:")
        src.backup(con)
        src.close()
        out(f"[load] SQLite database opened read-only and copied to memory "
            f"— {os.path.getsize(sql_path):,} bytes")
        return con

    raw = open(sql_path, "r", encoding="utf-8", errors="replace").read()
    con = sqlite3.connect(":memory:")

    try:
        con.executescript(raw)
        out(f"[load] executescript OK — {os.path.getsize(sql_path):,} bytes")
    except sqlite3.Error as e:
        out(f"[load] executescript failed ({e}); falling back to per-statement mode")
        ok, skipped = 0, 0
        for stmt in split_sql_statements(raw):
            try:
                con.execute(stmt)
                ok += 1
            except sqlite3.Error:
                skipped += 1
        con.commit()
        out(f"[load] per-statement mode: {ok:,} executed, {skipped:,} skipped")
    return con


def split_sql_statements(raw):
    """Naive but robust statement splitter honouring quoted semicolons."""
    stmts, buf, in_str, quote = [], [], False, ""
    for ch in raw:
        if in_str:
            buf.append(ch)
            if ch == quote:
                in_str = False
        elif ch in ("'", '"'):
            in_str, quote = True, ch
            buf.append(ch)
        elif ch == ";":
            s = "".join(buf).strip()
            if s and not s.startswith("--"):
                stmts.append(s)
            buf = []
        else:
            buf.append(ch)
    tail = "".join(buf).strip()
    if tail:
        stmts.append(tail)
    return stmts


# ---------------------------------------------------------------------------
# STAGE 0b — SCHEMA AUTO-DETECTION
# ---------------------------------------------------------------------------
def table_columns(con, table):
    return [r[1] for r in con.execute(f'PRAGMA table_info("{table}")')]


def find_col(cols, *keywords):
    """Return first column whose lowercase name contains any keyword."""
    low = {c.lower(): c for c in cols}
    for kw in keywords:
        for lc, orig in low.items():
            if kw in lc:
                return orig
    return None


def detect_schema(con):
    cfg = CONFIG
    tables = [r[0] for r in con.execute(
        "SELECT name FROM sqlite_master WHERE type='table'")]
    out(f"[schema] tables found: {', '.join(tables)}")

    # Native KARP Indus Graph schema (Karp_Indus_Graph\data\indus.db):
    # seal / glyph_sequence(idx) / iconography(animal) — normalised layout.
    if {"seal", "glyph_sequence", "iconography"}.issubset(set(tables)):
        out("[schema] native KARP indus.db layout detected — using JOIN path")
        return {"native": True}

    seq_t, seal_t = cfg["seq_table"], cfg["seal_table"]

    for t in tables:
        cols = table_columns(con, t)
        lc = [c.lower() for c in cols]
        has_pos = any(k in c for c in lc for k in ("position", "ordinal", "seq", "idx"))
        has_glyph = any(k in c for c in lc for k in ("glyph", "sign"))
        has_site = any("site" in c for c in lc)
        has_material = any("material" in c for c in lc)
        if seq_t is None and has_pos and has_glyph:
            seq_t = t
        if seal_t is None and has_site and has_material:
            seal_t = t

    if not seq_t or not seal_t:
        sys.exit("FATAL: could not auto-detect seal/sequence tables. "
                 "Set CONFIG['seal_table'] / CONFIG['seq_table'] manually.")

    sc = table_columns(con, seal_t)
    qc = table_columns(con, seq_t)

    schema = {
        "seal_table": seal_t,
        "seq_table": seq_t,
        "col_seal_id": cfg["col_seal_id"] or find_col(sc, "seal_id", "artifact", "id"),
        "col_site": cfg["col_site"] or find_col(sc, "site"),
        "col_material": cfg["col_material"] or find_col(sc, "material"),
        "col_animal": cfg["col_animal"] or find_col(sc, "animal", "icon"),
        "col_seq_seal_id": cfg["col_seq_seal_id"] or find_col(qc, "seal_id", "artifact", "id"),
        "col_position": cfg["col_position"] or find_col(qc, "position", "ordinal", "seq", "idx"),
        "col_glyph": cfg["col_glyph"] or find_col(qc, "glyph", "sign"),
    }
    out("[schema] resolved: " + ", ".join(f"{k}={v}" for k, v in schema.items()))
    missing = [k for k, v in schema.items() if v is None]
    if missing:
        sys.exit(f"FATAL: unresolved schema fields: {missing} — set CONFIG overrides.")
    return schema


# ---------------------------------------------------------------------------
# STAGE 0c — CORPUS EXTRACTION
# ---------------------------------------------------------------------------
def normalise_glyph(v):
    """Return canonical 'G<number>' label from int, 'G48', '48', etc."""
    s = str(v).strip()
    m = re.search(r"(\d+)", s)
    return f"G{int(m.group(1))}" if m else s


def glyph_num(g):
    m = re.search(r"(\d+)", g)
    return int(m.group(1)) if m else -1


def extract_corpus(con, sch):
    """Return: inscriptions {seal_id: [G..]}, meta {seal_id: dict}."""
    if sch.get("native"):
        seqs = defaultdict(list)
        for sid, idx, gid in con.execute(
                "SELECT seal_id, idx, glyph_id FROM glyph_sequence"):
            seqs[sid].append((idx, normalise_glyph(gid)))
        inscriptions = {sid: [g for _, g in sorted(v)]
                        for sid, v in seqs.items()}
        meta = {}
        for sid, site, mat, animal in con.execute(
                "SELECT s.seal_id, s.site_name, s.material, i.animal "
                "FROM seal s LEFT JOIN iconography i ON i.seal_id = s.seal_id"):
            meta[sid] = {
                "site": (site or "Unknown").strip() or "Unknown",
                "material": (mat or "Unknown").strip() or "Unknown",
                "animal": (animal or "None").strip() or "None",
            }
        inscriptions = {sid: seq for sid, seq in inscriptions.items()
                        if sid in meta
                        and len(seq) >= CONFIG["min_inscription_len"]}
        out(f"[corpus] {len(inscriptions):,} inscriptions of length >= "
            f"{CONFIG['min_inscription_len']} with metadata "
            f"({sum(len(s) for s in inscriptions.values()):,} sign tokens)")
        return inscriptions, meta

    q = (f'SELECT "{sch["col_seq_seal_id"]}", "{sch["col_position"]}", '
         f'"{sch["col_glyph"]}" FROM "{sch["seq_table"]}"')
    seqs = defaultdict(list)
    for sid, pos, g in con.execute(q):
        seqs[sid].append((pos, normalise_glyph(g)))
    inscriptions = {sid: [g for _, g in sorted(v)] for sid, v in seqs.items()}

    q2 = (f'SELECT "{sch["col_seal_id"]}", "{sch["col_site"]}", '
          f'"{sch["col_material"]}", "{sch["col_animal"]}" '
          f'FROM "{sch["seal_table"]}"')
    meta = {}
    for sid, site, mat, animal in con.execute(q2):
        meta[sid] = {
            "site": (site or "Unknown").strip() or "Unknown",
            "material": (mat or "Unknown").strip() or "Unknown",
            "animal": (animal or "None").strip() or "None",
        }

    inscriptions = {sid: seq for sid, seq in inscriptions.items()
                    if sid in meta and len(seq) >= CONFIG["min_inscription_len"]}
    out(f"[corpus] {len(inscriptions):,} inscriptions of length >= "
        f"{CONFIG['min_inscription_len']} with metadata "
        f"({sum(len(s) for s in inscriptions.values()):,} sign tokens)")
    return inscriptions, meta


# ---------------------------------------------------------------------------
# TASK 1 — MONTE CARLO CROSS-SITE MATCHER
# ---------------------------------------------------------------------------
def ngrams_of(seq, n):
    return [tuple(seq[i:i + n]) for i in range(len(seq) - n + 1)]


def cross_site_ngrams(inscriptions, meta, n):
    """Map ngram -> {site: [seal_ids]}, keeping only ngrams at >= 2 sites."""
    where = defaultdict(lambda: defaultdict(list))
    for sid, seq in inscriptions.items():
        site = meta[sid]["site"]
        for ng in set(ngrams_of(seq, n)):
            where[ng][site].append(sid)
    return {ng: sites for ng, sites in where.items()
            if len([s for s in sites if s != "Unknown"]) >= 2}


def count_cross_site(inscriptions, meta, n):
    return len(cross_site_ngrams(inscriptions, meta, n))


def task1(inscriptions, meta):
    hr()
    out(f"TASK 1 :: {CONFIG['labels'][1]}")
    hr()
    rng = random.Random(CONFIG["mc_seed"])
    results = {}

    for n in (3, 4):
        observed_map = cross_site_ngrams(inscriptions, meta, n)
        observed = len(observed_map)
        out(f"\n--- {n}-sign sequences ---")
        out(f"Observed cross-site {n}-gram types: {observed}")

        # Null: shuffle sign order WITHIN each inscription (preserves per-seal
        # sign multiset, inscription lengths, and site assignment; destroys syntax)
        null_counts = []
        keys = list(inscriptions.keys())
        for _ in range(CONFIG["mc_iterations"]):
            shuffled = {}
            for sid in keys:
                seq = list(inscriptions[sid])
                rng.shuffle(seq)
                shuffled[sid] = seq
            null_counts.append(count_cross_site(shuffled, meta, n))

        null_mean = sum(null_counts) / len(null_counts)
        null_sd = (sum((x - null_mean) ** 2 for x in null_counts)
                   / len(null_counts)) ** 0.5
        ge = sum(1 for x in null_counts if x >= observed)
        p = (ge + 1) / (CONFIG["mc_iterations"] + 1)
        ratio = observed / null_mean if null_mean else float("inf")

        out(f"Null (within-inscription shuffle, N={CONFIG['mc_iterations']}, "
            f"seed={CONFIG['mc_seed']}): mean={null_mean:.1f}, sd={null_sd:.1f}, "
            f"max={max(null_counts)}")
        out(f"Enrichment ratio: {ratio:.2f}x   p-value: {p:.4f} "
            f"({'SIGNIFICANT' if p < 0.05 else 'not significant'})")

        # Glass Box: raw data for every cross-site match, most-widespread first
        out(f"\n[GLASS BOX] All {observed} cross-site {n}-grams "
            f"(sequence | sites | seal IDs | materials):")
        ranked = sorted(observed_map.items(),
                        key=lambda kv: (-len(kv[1]),
                                        -sum(len(v) for v in kv[1].values())))
        for ng, sites in ranked:
            parts = []
            for site, sids in sorted(sites.items()):
                mats = Counter(meta[s]["material"] for s in sids)
                mat_s = ",".join(f"{m}x{c}" for m, c in mats.items())
                parts.append(f"{site}[{','.join(map(str, sids))}|{mat_s}]")
            out(f"  {'->'.join(ng):<28} :: " + "  ".join(parts))

        results[n] = {"map": observed_map, "observed": observed,
                      "null_mean": null_mean, "p": p, "ratio": ratio}
    return results


# ---------------------------------------------------------------------------
# TASK 2 — SUBSTITUTION FRAME MINER
# ---------------------------------------------------------------------------
def task2(inscriptions, meta):
    hr()
    out(f"TASK 2 :: {CONFIG['labels'][2]}")
    hr()
    out("Frame = inscription with exactly one position masked (N-1 signs "
        "identical). Slot fillers grouped per frame.\n")

    frames = defaultdict(lambda: defaultdict(list))   # frame -> filler -> [sids]
    for sid, seq in inscriptions.items():
        t = tuple(seq)
        for i in range(len(t)):
            frame = t[:i] + ("_",) + t[i + 1:]
            frames[(len(t), i, frame)][t[i]].append(sid)

    mined = {k: v for k, v in frames.items()
             if len(v) >= CONFIG["frame_min_fillers"]}
    out(f"Frames with >= {CONFIG['frame_min_fillers']} distinct slot fillers: "
        f"{len(mined)}")

    strokes = CONFIG["stroke_glyph_ids"]
    ranked = sorted(mined.items(), key=lambda kv: -len(kv[1]))

    for (length, pos, frame), fillers in ranked:
        out(f"\n[FRAME] {'->'.join(frame)}   (len={length}, slot=pos {pos}, "
            f"{len(fillers)} fillers, "
            f"{sum(len(v) for v in fillers.values())} seals)")
        n_stroke = sum(1 for f in fillers if glyph_num(f) in strokes)
        cls = ("NUMERIC SLOT (stroke-dominated)"
               if n_stroke >= max(2, len(fillers) // 2)
               else "NOMINAL SLOT (commodity/identifier class)")
        out(f"  Slot class: {cls}  [{n_stroke}/{len(fillers)} fillers are "
            f"stroke signs G1-G10]")
        out(f"  {'FILLER':<8}{'N':>4}  {'STROKE':<7}{'ANIMALS':<38}SITES")
        for filler, sids in sorted(fillers.items(),
                                   key=lambda kv: -len(kv[1])):
            animals = Counter(meta[s]["animal"] for s in sids)
            sites = Counter(meta[s]["site"] for s in sids)
            a_s = ",".join(f"{a}x{c}" for a, c in animals.most_common(3))
            s_s = ",".join(f"{s}x{c}" for s, c in sites.most_common(3))
            stroke = "YES" if glyph_num(filler) in strokes else "-"
            out(f"  {filler:<8}{len(sids):>4}  {stroke:<7}{a_s:<38}{s_s}")
            # Glass Box: raw seal IDs
            out(f"           seals: {','.join(map(str, sorted(sids)))}")
    return mined


# ---------------------------------------------------------------------------
# TASK 3 — ENTROPY AUDIT (STEATITE SEALS vs CLAY SEALINGS)
# ---------------------------------------------------------------------------
def shannon(counter):
    total = sum(counter.values())
    if total == 0:
        return 0.0, 0.0
    h = -sum((c / total) * math.log2(c / total) for c in counter.values())
    hmax = math.log2(len(counter)) if len(counter) > 1 else 1.0
    return h, h / hmax


def task3(inscriptions, meta):
    hr()
    out(f"TASK 3 :: {CONFIG['labels'][3]}")
    hr()

    groups = {"Steatite": Counter(), "Clay": Counter()}
    per_object = {"Steatite": [], "Clay": []}
    counts = Counter()

    for sid, seq in inscriptions.items():
        mat = meta[sid]["material"]
        key = ("Steatite" if "steatite" in mat.lower()
               else "Clay" if "clay" in mat.lower() else None)
        if key is None:
            continue
        counts[key] += 1
        groups[key].update(seq)
        h, _ = shannon(Counter(seq))
        per_object[key].append(h)

    out(f"{'GROUP':<10}{'OBJECTS':>8}{'TOKENS':>8}{'TYPES':>7}"
        f"{'H(bits)':>9}{'H_norm':>8}{'avg H/obj':>11}")
    stats = {}
    for key in ("Steatite", "Clay"):
        h, hn = shannon(groups[key])
        avg = (sum(per_object[key]) / len(per_object[key])
               if per_object[key] else 0.0)
        stats[key] = (h, hn, avg)
        out(f"{key:<10}{counts[key]:>8}{sum(groups[key].values()):>8}"
            f"{len(groups[key]):>7}{h:>9.3f}{hn:>8.3f}{avg:>11.3f}")

    if stats["Steatite"][0] and stats["Clay"][0]:
        out(f"\nEntropy ratio Clay/Steatite (corpus-level): "
            f"{stats['Clay'][0] / stats['Steatite'][0]:.3f} "
            f"(cf. session-1 IF37 preservation ratio)")

    for key in ("Steatite", "Clay"):
        out(f"\n[GLASS BOX] Top 15 signs on {key}:")
        total = sum(groups[key].values())
        for g, c in groups[key].most_common(15):
            out(f"  {g:<8}{c:>5}  {100 * c / total:5.1f}%")
    return stats


# ---------------------------------------------------------------------------
# TASK 4 — DIRECTIONAL TOPOLOGY (SENDER vs RECEIVER)
# ---------------------------------------------------------------------------
def task4(inscriptions, meta, t1_results):
    hr()
    out(f"TASK 4 :: {CONFIG['labels'][4]}")
    hr()
    out("Logic: for every cross-site matched n-gram, a site holding the "
        "STEATITE copy scores Sender; a site holding the CLAY copy scores "
        "Receiver (IF28 audit-trail model: steatite master stamps clay).\n")

    sender, receiver = Counter(), Counter()
    pair_log = []

    seen = set()
    for n in (4, 3):                       # 4-grams first; skip 3-gram subsets
        for ng, sites in t1_results[n]["map"].items():
            if any(ng == big[i:i + n] for big in seen for i in
                   range(len(big) - n + 1)):
                continue
            seen.add(ng)
            site_mat = {}
            for site, sids in sites.items():
                mats = {meta[s]["material"].lower() for s in sids}
                site_mat[site] = mats
            st_sites = [s for s, m in site_mat.items()
                        if any("steatite" in x for x in m)]
            cl_sites = [s for s, m in site_mat.items()
                        if any("clay" in x for x in m)]
            if not st_sites or not cl_sites:
                continue
            for s in set(st_sites):
                sender[s] += 1
            for s in set(cl_sites):
                receiver[s] += 1
            pair_log.append((ng, st_sites, cl_sites))

    all_sites = sorted(set(sender) | set(receiver),
                       key=lambda s: -(sender[s] + receiver[s]))
    out(f"{'SITE':<22}{'SENDER':>8}{'RECEIVER':>10}{'NET':>6}  ROLE")
    for s in all_sites:
        net = sender[s] - receiver[s]
        role = ("HUB (both)" if sender[s] and receiver[s]
                else "SENDER" if sender[s] else "RECEIVER")
        out(f"{s:<22}{sender[s]:>8}{receiver[s]:>10}{net:>+6}  {role}")

    out(f"\n[GLASS BOX] All {len(pair_log)} directional matches "
        f"(sequence | steatite sites -> clay sites):")
    for ng, st, cl in pair_log:
        out(f"  {'->'.join(ng):<28} :: {','.join(sorted(set(st)))} "
            f"=> {','.join(sorted(set(cl)))}")
    return sender, receiver


# ---------------------------------------------------------------------------
# MAIN
# ---------------------------------------------------------------------------
def main():
    sql_path = resolve_data_path(sys.argv[1] if len(sys.argv) > 1 else None)
    hr("#")
    out("KARP MDP :: INDUS STRUCTURAL GRID :: Glass Box run")
    out(f"SQL source: {sql_path}   MC iterations: {CONFIG['mc_iterations']}   "
        f"seed: {CONFIG['mc_seed']}")
    hr("#")

    con = load_database(sql_path)
    schema = detect_schema(con)
    inscriptions, meta = extract_corpus(con, schema)

    t1 = task1(inscriptions, meta)
    task2(inscriptions, meta)
    task3(inscriptions, meta)
    task4(inscriptions, meta, t1)

    hr("#")
    out("RUN COMPLETE. Pre-registered predictions to check against output:")
    out("  WF3: cross-site n-gram enrichment significant (p<0.05) -> imperial")
    out("       formula pipeline replicates IF20 at sequence level.")
    out("  WF4: nominal slots dominated by non-stroke fillers with distinct")
    out("       animal profiles -> paradigmatic commodity classes (WF2).")
    out("  WF5: Clay/Steatite entropy ratio ~1.0 -> full information preserved")
    out("       in transit (IF37); large deviation falsifies.")
    out("  WF6: Mohenjo-daro net SENDER, Lothal net RECEIVER (IF40, WF1).")
    hr("#")

    with open(CONFIG["report_path"], "w", encoding="utf-8") as f:
        f.write("\n".join(TEE))
    print(f"\nReport written to {CONFIG['report_path']}")


if __name__ == "__main__":
    main()
