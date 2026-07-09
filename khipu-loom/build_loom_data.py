#!/usr/bin/env python3
"""
build_loom_data.py -- generates loom_data.js for The Khipu Loom web app
=======================================================================
Author: Adrian Sharman / SoulDriver Research
Glass Box: stdlib only, deterministic, read-only on khipu.db.

Curates a showcase set of 12-25 khipu from the Open Khipu Repository,
runs classify_system and test_summation in pure Python (mirroring the
KARP Khipu Graph MCP tools), and exports cord-level data with knot
detail for the browser-based 3D viewer and receipt engine.

Source DB: khipu.db (OKR, DOI: 10.5281/zenodo.18025748)
DB path:   ../Karp_Khipu_Graph/data/khipu.db (or ./khipu.db)

USAGE (from the khipu_interactive/ folder):
    python build_loom_data.py

Output: loom_data.js
"""

import sqlite3, os, sys, json, hashlib, math
from collections import defaultdict, Counter
from datetime import datetime, timezone

# ═══════════════════════════════════════════════════
# 1. LOCATE AND CONNECT TO DATABASE (read-only)
# ═══════════════════════════════════════════════════

DB_SEARCH = [
    os.path.join("..", "Karp_Khipu_Graph", "data", "khipu.db"),
    os.path.join("Karp_Khipu_Graph", "data", "khipu.db"),
    "khipu.db",
]

db_path = None
for p in DB_SEARCH:
    if os.path.exists(p):
        db_path = p
        break
if not db_path:
    sys.exit(f"FATAL: khipu.db not found (looked in: {', '.join(DB_SEARCH)})")

db_size = os.path.getsize(db_path)
with open(db_path, "rb") as f:
    db_hash = hashlib.sha256(f.read()).hexdigest()[:16]

print(f"Database: {db_path} ({db_size:,} bytes, sha256:{db_hash})")

src = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
con = sqlite3.connect(":memory:")
src.backup(con)
src.close()
con.row_factory = sqlite3.Row

primary_cord_ids = set(
    r[0] for r in con.execute("SELECT PCORD_ID FROM primary_cord").fetchall()
)
print(f"Primary cords cached: {len(primary_cord_ids)}")

# ═══════════════════════════════════════════════════
# 2. COLOUR HEX MAP (NO semantic glosses)
# ═══════════════════════════════════════════════════

COLOUR_HEX = {
    "W":"#f5f0e8","AB":"#b08040","BS":"#8a9aaa","BG":"#4a7a6a","DB":"#5a4a3a",
    "FB":"#a87d5a","GG":"#808a78","HB":"#c49a5c","KB":"#9e8a6a","LB":"#c4aa7a",
    "LK":"#3a2a1a","MB":"#8a6a4a","MG":"#6a7a5a","NB":"#2a1a0a","OG":"#7a8a5a",
    "0G":"#7a8a5a","RB":"#9a5a3a","RL":"#a05030","SR":"#c9443e","SY":"#d4c27a",
    "VB":"#6a5aaa","YB":"#b89a4a","GA":"#a0a0a0","GY":"#909090","PB":"#7a5a3a",
}

# ═══════════════════════════════════════════════════
# 3. KNOT VALUE COMPUTATION (Locke system)
# ═══════════════════════════════════════════════════

okr_anomalies = 0

def compute_cord_data(khipu_id):
    global okr_anomalies
    rows = con.execute("""
        SELECT c.CORD_ID, c.CORD_ORDINAL, c.CORD_LEVEL, c.TWIST, c.FIBER,
               c.CORD_LENGTH, c.TERMINATION, c.PENDANT_FROM, c.ATTACHMENT_TYPE,
               c.CLUSTER_ID,
               acc.COLOR_CD_1, acc.FULL_COLOR,
               k.TYPE_CODE, k.knot_value_type, k.NUM_TURNS
        FROM cord c
        LEFT JOIN ascher_cord_color acc ON c.CORD_ID = acc.CORD_ID AND acc.PCORD_FLAG = 0
        LEFT JOIN knot k ON c.CORD_ID = k.CORD_ID
        WHERE c.KHIPU_ID = ?
        ORDER BY c.CORD_LEVEL, c.CORD_ORDINAL
    """, (khipu_id,)).fetchall()

    cords = {}
    for r in rows:
        cid = r["CORD_ID"]
        if cid not in cords:
            parent = r["PENDANT_FROM"]
            if parent and parent in primary_cord_ids:
                parent = None
            cords[cid] = {
                "cord_id": cid, "ordinal": r["CORD_ORDINAL"],
                "colour": r["COLOR_CD_1"] or "", "full_colour": r["FULL_COLOR"] or "",
                "twist": r["TWIST"] or "", "fiber": r["FIBER"] or "",
                "length": r["CORD_LENGTH"] or 0, "level": r["CORD_LEVEL"] or 0,
                "termination": r["TERMINATION"] or "",
                "attachment_type": r["ATTACHMENT_TYPE"] or "",
                "cluster_id": r["CLUSTER_ID"], "parent_cord_id": parent,
                "value": 0, "knots_raw": [], "knots_agg": {},
            }

        tc = r["TYPE_CODE"]
        if tc:
            kvt = r["knot_value_type"] or 0
            nt = r["NUM_TURNS"] or 0
            cords[cid]["knots_agg"][tc] = cords[cid]["knots_agg"].get(tc, 0) + 1

            if tc == "L":
                cords[cid]["value"] += nt
                cords[cid]["knots_raw"].append({"type": "L", "turns": nt, "band": 0})
            elif tc == "E":
                cords[cid]["value"] += 1
                cords[cid]["knots_raw"].append({"type": "E", "turns": 1, "band": 0})
            elif tc == "S":
                cords[cid]["value"] += kvt
                if kvt < 10:
                    okr_anomalies += 1
                    if kvt == 1:
                        cords[cid]["knots_raw"].append({"type": "E", "turns": 1, "band": 0})
                    elif kvt >= 2:
                        cords[cid]["knots_raw"].append({"type": "L", "turns": kvt, "band": 0})
                else:
                    band = 1
                    if kvt >= 1000: band = 3
                    elif kvt >= 100: band = 2
                    cords[cid]["knots_raw"].append({"type": "S", "turns": 1, "band": band})
            elif tc == "LL":
                cords[cid]["value"] += nt
                cords[cid]["knots_raw"].append({"type": "L", "turns": nt, "band": 0})

    return sorted(cords.values(), key=lambda c: (c["level"], c["ordinal"]))


# ═══════════════════════════════════════════════════
# 4. CLASSIFY SYSTEM
# ═══════════════════════════════════════════════════

def classify_system(khipu_id, cord_data):
    pendants = [c for c in cord_data if c["level"] == 1 or c["level"] == 0]
    if not pendants:
        return "Mixed", 0.0, "LOW"

    fibers = Counter(c["fiber"] for c in cord_data if c["fiber"])
    dom_fiber = fibers.most_common(1)[0] if fibers else ("", 0)
    fiber_code, fiber_n = dom_fiber
    fiber_pct = fiber_n / len(cord_data) * 100 if cord_data else 0

    n_subs = sum(1 for c in cord_data if c["level"] > 1)
    max_depth = max((c["level"] for c in cord_data), default=1)
    sub_rate = n_subs / len(cord_data) if cord_data else 0

    kt = Counter()
    for c in cord_data:
        for t, n in c["knots_agg"].items(): kt[t] += n
    kt_total = sum(kt.values()) or 1
    s_pct = kt.get("S", 0) / kt_total * 100
    l_pct = kt.get("L", 0) / kt_total * 100
    e_pct = kt.get("E", 0) / kt_total * 100

    colours = set(c["colour"] for c in cord_data if c["colour"])
    n_colors = len(colours)
    values = [c["value"] for c in cord_data if c["value"] > 0]
    mean_val = sum(values) / len(values) if values else 0
    max_val = max(values) if values else 0

    pc = con.execute("SELECT BEGINNING, FIBER, STRUCTURE FROM primary_cord WHERE KHIPU_ID = ?", (khipu_id,)).fetchone()

    scores = []
    if fiber_code == "CL" and fiber_pct > 80: scores.append(1.0)
    elif fiber_code == "CL": scores.append(0.5)
    elif fiber_code == "CN" and fiber_pct > 80: scores.append(-1.0)
    elif fiber_code == "CN": scores.append(-0.5)
    else: scores.append(0)

    if n_subs == 0 and max_depth <= 1: scores.append(1.0)
    elif sub_rate < 0.05: scores.append(0.5)
    elif sub_rate > 0.3: scores.append(-1.0)
    elif sub_rate > 0.1: scores.append(-0.5)
    else: scores.append(0)

    if l_pct >= 90: scores.append(1.0)
    elif l_pct >= 70: scores.append(0.7)
    elif s_pct >= 70: scores.append(-1.0)
    elif s_pct >= 50: scores.append(-0.5)
    elif e_pct >= 90: scores.append(0.3)
    else: scores.append(0)

    if n_colors <= 2: scores.append(0.5)
    elif n_colors <= 4: scores.append(0.2)
    elif n_colors >= 8: scores.append(-0.5)
    else: scores.append(-0.2)

    if max_val <= 50 and 5 <= mean_val <= 30: scores.append(0.5)
    elif max_val > 1000: scores.append(-0.5)
    else: scores.append(0)

    if pc:
        beg = (pc["BEGINNING"] or "").upper()
        if beg in ("NB", "B", "D"): scores.append(0.3)
        elif beg == "T": scores.append(-0.2)
        else: scores.append(0)

    composite = sum(scores) / len(scores) if scores else 0
    if composite >= 0.5:   return "B", composite, "HIGH"
    elif composite >= 0.3: return "B", composite, "MEDIUM"
    elif composite <= -0.5: return "A", composite, "HIGH"
    elif composite <= -0.3: return "A", composite, "MEDIUM"
    else: return "Mixed", composite, "LOW"


# ═══════════════════════════════════════════════════
# 5. TEST SUMMATION (cluster method)
# ═══════════════════════════════════════════════════

def test_summation_cluster(cord_data):
    pendants = [c for c in cord_data if c["level"] == 1]
    clusters = defaultdict(list)
    for c in pendants:
        if c["cluster_id"] is not None:
            clusters[c["cluster_id"]].append(c)

    tested, first_match, last_match, groups = 0, 0, 0, []
    for cl_id, cvs in sorted(clusters.items()):
        cvs.sort(key=lambda x: x["ordinal"])
        vals = [c["value"] for c in cvs if c["value"] > 0]
        if len(vals) < 3: continue
        tested += 1
        first_ok = abs(vals[0] - sum(vals[1:])) <= 2
        last_ok = abs(vals[-1] - sum(vals[:-1])) <= 2
        if first_ok: first_match += 1
        if last_ok: last_match += 1
        if first_ok or last_ok:
            groups.append({"cluster": cl_id, "values": vals, "first_ok": first_ok, "last_ok": last_ok})
    return tested, first_match, last_match, groups


# ═══════════════════════════════════════════════════
# 6. GATHER ALL KHIPU METADATA
# ═══════════════════════════════════════════════════

print("\nLoading khipu metadata...")
all_khipu = {}
for r in con.execute("""
    SELECT k.KHIPU_ID, k.PROVENANCE, k.REGION, k.MUSEUM_NAME,
           k.OKR_NUM, k.NICKNAME, k.INVESTIGATOR_NUM,
           pc.FIBER AS PC_FIBER, pc.PCORD_LENGTH
    FROM khipu_main k
    LEFT JOIN primary_cord pc ON k.KHIPU_ID = pc.KHIPU_ID
""").fetchall():
    all_khipu[r["KHIPU_ID"]] = {
        "id": r["KHIPU_ID"],
        "provenance": (r["PROVENANCE"] or "Unknown").strip(),
        "region": (r["REGION"] or "").strip(),
        "museum": (r["MUSEUM_NAME"] or "").strip(),
        "okr_num": (r["OKR_NUM"] or "").strip(),
        "nickname": (r["NICKNAME"] or "").strip(),
        "inv_num": (r["INVESTIGATOR_NUM"] or "").strip(),
        "pc_fiber": (r["PC_FIBER"] or "").strip(),
        "pc_length": r["PCORD_LENGTH"] or 0,
    }

print(f"Total khipu in corpus: {len(all_khipu)}")

cord_counts = {}
for r in con.execute("SELECT KHIPU_ID, COUNT(DISTINCT CORD_ID) as n FROM cord WHERE CORD_LEVEL = 1 GROUP BY KHIPU_ID").fetchall():
    cord_counts[r["KHIPU_ID"]] = r["n"]


# ═══════════════════════════════════════════════════
# 7. CURATE SHOWCASE SET
# ═══════════════════════════════════════════════════

print("\nScanning corpus for showcase candidates...")
candidates = []
for kid, meta in all_khipu.items():
    n_cords = cord_counts.get(kid, 0)
    if n_cords < 5: continue
    cord_data = compute_cord_data(kid)
    if not cord_data: continue

    system, score, confidence = classify_system(kid, cord_data)
    tested, first_match, last_match, groups = 0, 0, 0, []
    summation_verified = False
    if system != "B":
        tested, first_match, last_match, groups = test_summation_cluster(cord_data)
        if tested >= 2 and (first_match + last_match) > 0:
            rate = max(first_match, last_match) / tested
            summation_verified = rate >= 0.5

    has_colour = sum(1 for c in cord_data if c["colour"]) / len(cord_data) if cord_data else 0
    has_knots = sum(1 for c in cord_data if c["value"] > 0)
    candidates.append({
        "kid": kid, "meta": meta, "system": system, "score": score,
        "confidence": confidence, "n_cords": n_cords,
        "summation_verified": summation_verified, "summation_tested": tested,
        "summation_first": first_match, "summation_last": last_match,
        "summation_groups": groups, "colour_coverage": has_colour,
        "knot_cords": has_knots, "provenance": meta["provenance"], "cord_data": cord_data,
    })

print(f"Candidates scanned: {len(candidates)}")
print(f"Summation-verified: {sum(1 for c in candidates if c['summation_verified'])}")
print(f"System A: {sum(1 for c in candidates if c['system'] == 'A')}")
print(f"System B: {sum(1 for c in candidates if c['system'] == 'B')}")
print(f"Mixed: {sum(1 for c in candidates if c['system'] == 'Mixed')}")

def showcase_score(c):
    s = 0
    if c["summation_verified"]: s += 1000
    s += c["colour_coverage"] * 100
    s += min(c["knot_cords"], 50) * 2
    if 10 <= c["n_cords"] <= 200: s += 50
    if c["n_cords"] > 200: s -= 20
    if c["confidence"] == "HIGH": s += 30
    return s

candidates.sort(key=showcase_score, reverse=True)
showcase, seen_provenance = [], Counter()
sys_a_count = sys_b_count = 0
TARGET = 20

for c in candidates:
    if len(showcase) >= TARGET: break
    prov = c["provenance"]
    if seen_provenance[prov] >= 3: continue
    if len(showcase) >= TARGET - 2:
        if sys_a_count == 0 and c["system"] != "A": continue
        if sys_b_count == 0 and c["system"] != "B": continue
    showcase.append(c)
    seen_provenance[prov] += 1
    if c["system"] == "A": sys_a_count += 1
    if c["system"] == "B": sys_b_count += 1

if sys_a_count == 0:
    for c in candidates:
        if c["system"] == "A" and c not in showcase: showcase.append(c); break
if sys_b_count == 0:
    for c in candidates:
        if c["system"] == "B" and c not in showcase: showcase.append(c); break

print(f"\nShowcase selected: {len(showcase)}")
for s in showcase:
    v = "✓" if s["summation_verified"] else " "
    print(f"    [{v}] {s['kid']:>10}  {s['system']:>5}  {s['n_cords']:>4} cords  {s['provenance']}")


# ═══════════════════════════════════════════════════
# 7b. STORY CARDS (CP-8 B4)
# ═══════════════════════════════════════════════════

def generate_story(s):
    """Build 1–2 sentence story from khipu data. Template-based, no hand-written claims."""
    m = s["meta"]
    prov = m["provenance"]
    n = s["n_cords"]
    sys_cls = s["system"]

    if prov and prov.lower() not in ("unknown", "peru"):
        opening = f"From {prov}"
    else:
        opening = "A Peruvian khipu"

    if sys_cls == "A":
        opening += f" with {n} cords, classified System A (logistical/warehouse)"
    elif sys_cls == "B":
        opening += f" with {n} cords, classified System B (demographic/governor)"
    else:
        opening += f" with {n} cords, of mixed or unclassified system type"

    fib = m["pc_fiber"]
    if fib == "CN": opening += " on cotton fibre."
    elif fib == "CL": opening += " on camelid fibre."
    else: opening += "."

    notable = []
    if s["summation_verified"]:
        rate = max(s["summation_first"], s["summation_last"])
        notable.append(f"summation-verified ({rate}/{s['summation_tested']} clusters pass)")

    colours = set(c["colour"] for c in s["cord_data"] if c["colour"])
    nc = len(colours)
    if nc >= 6: notable.append(f"{nc}-colour polychrome palette")
    elif nc >= 3: notable.append(f"{nc} colours")

    vals = [c["value"] for c in s["cord_data"] if c["value"] > 0]
    if vals:
        mx = max(vals)
        if mx >= 1000: notable.append(f"values reaching {mx:,}")
        elif mx >= 100: notable.append(f"values up to {mx}")

    has_canuto = False
    try:
        has_table = con.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='table' AND name='canuto'").fetchone()[0]
        if has_table:
            cc = con.execute("SELECT COUNT(*) FROM canuto WHERE khipu_id = ?", (s["kid"],)).fetchone()[0]
            if cc > 0:
                notable.append("canuto authentication seals present")
                has_canuto = True
    except Exception:
        pass

    if notable:
        line2 = "Notable: " + "; ".join(notable) + "."
    else:
        line2 = f"Carries {len(vals)} valued cords across {n} pendants."

    return opening + " " + line2, has_canuto


# ═══════════════════════════════════════════════════
# 8. BUILD EXPORT DATA
# ═══════════════════════════════════════════════════

def museum_id(meta):
    if meta["okr_num"]: return meta["okr_num"]
    if meta["nickname"]: return meta["nickname"]
    if meta["inv_num"]: return meta["inv_num"]
    return f"KH{meta['id']}"

khipu_export = []
for s in showcase:
    m = s["meta"]
    cords_out = []
    for c in s["cord_data"]:
        if c["level"] != 1: continue
        cords_out.append({
            "pos": c["ordinal"], "colour": c["colour"], "full_colour": c["full_colour"],
            "fiber": c["fiber"], "attach": c["attachment_type"], "twist": c["twist"],
            "length": c["length"], "knots": c["knots_raw"], "value": c["value"],
        })

    sum_data = None
    if s["summation_verified"]:
        sum_data = {
            "tested": s["summation_tested"], "first_match": s["summation_first"],
            "last_match": s["summation_last"],
            "groups": [{"values": g["values"], "first_ok": g["first_ok"], "last_ok": g["last_ok"]} for g in s["summation_groups"]],
        }

    story, has_canuto = generate_story(s)

    khipu_export.append({
        "id": s["kid"], "museum_id": museum_id(m),
        "provenance": m["provenance"], "region": m["region"], "fiber": m["pc_fiber"],
        "system": s["system"], "system_score": round(s["score"], 2),
        "confidence": s["confidence"], "primary_len": m["pc_length"],
        "cords": cords_out, "summation": sum_data, "verified": s["summation_verified"],
        "story": story, "has_canuto": has_canuto,
    })

# Colour map
colour_freq = Counter()
for s in showcase:
    for c in s["cord_data"]:
        if c["colour"]: colour_freq[c["colour"]] += 1

total_colour_cords = sum(colour_freq.values()) or 1
colours_export = {}
for code, count in colour_freq.most_common():
    pct = count / total_colour_cords * 100
    if pct > 40: desc = "dominant"
    elif pct > 10: desc = "common"
    elif pct > 2: desc = "moderate"
    else: desc = "rare"
    colours_export[code] = {"hex": COLOUR_HEX.get(code, "#888888"), "freq": count, "pct": round(pct, 1), "level": desc}

corpus_total = len(all_khipu)
corpus_cords = sum(cord_counts.values())
meta_export = {
    "corpus_khipu": corpus_total, "corpus_cords": corpus_cords,
    "showcase_count": len(khipu_export),
    "paper_iii_doi": "10.17613/c97d4-pgs78", "paper_iv_doi": "10.17613/2d7r8-26m93",
    "generated": datetime.now(timezone.utc).isoformat(), "db_hash": db_hash,
    "source": "Open Khipu Repository (DOI: 10.5281/zenodo.18025748)",
    "attribution": "Cord data derives from the Open Khipu Repository / Harvard Khipu Field Guide lineage.",
}

# ═══════════════════════════════════════════════════
# 9. WRITE loom_data.js
# ═══════════════════════════════════════════════════

data = {"KHIPU": khipu_export, "COLOURS": colours_export, "META": meta_export}
js = "const LOOM_DATA = " + json.dumps(data, separators=(",", ":")) + ";\n"
out_path = "loom_data.js"
with open(out_path, "w", encoding="utf-8") as f:
    f.write(js)

# ═══════════════════════════════════════════════════
# 10. SANITY BLOCK
# ═══════════════════════════════════════════════════

total_cords_exported = sum(len(k["cords"]) for k in khipu_export)
total_values = sum(sum(1 for c in k["cords"] if c["value"] > 0) for k in khipu_export)
verified_count = sum(1 for k in khipu_export if k["verified"])

reverify_ok = reverify_total = 0
for k in khipu_export:
    if k["summation"] and k["summation"]["groups"]:
        for g in k["summation"]["groups"]:
            vals = g["values"]
            if len(vals) < 3: continue
            reverify_total += 1
            if g["first_ok"] and abs(vals[0] - sum(vals[1:])) <= 2: reverify_ok += 1
            elif g["last_ok"] and abs(vals[-1] - sum(vals[:-1])) <= 2: reverify_ok += 1

print(f"\n{'='*60}")
print(f"SANITY BLOCK")
print(f"{'='*60}")
print(f"Output:              {out_path} ({os.path.getsize(out_path):,} bytes)")
print(f"Khipu exported:      {len(khipu_export)}")
print(f"Cords exported:      {total_cords_exported:,}")
print(f"Cords with values:   {total_values:,}")
print(f"Summation verified:  {verified_count}")
print(f"Summation re-check:  {reverify_ok}/{reverify_total} groups re-verified")
print(f"Colour codes:        {len(colours_export)}")
print(f"Corpus total:        {corpus_total} khipu, {corpus_cords:,} cords")
print(f"DB hash:             {db_hash}")
print(f"OKR anomalies:       {okr_anomalies} S-knots with sub-10 value (synthesised as L/E)")
print(f"Story cards:         {sum(1 for k in khipu_export if k.get('story'))}")
print(f"{'='*60}")

if reverify_total > 0 and reverify_ok < reverify_total:
    print(f"WARNING: {reverify_total - reverify_ok} summation groups failed re-verification!")
else:
    print("All summation groups re-verified OK.")

con.close()
