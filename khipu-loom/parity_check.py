#!/usr/bin/env python3
"""
parity_check.py -- verifies knot engine round-trip and JS↔Python parity
=========================================================================
Author: Adrian Sharman / SoulDriver Research
Glass Box: stdlib only.

Tests:
  1. Python encode→decode round-trip for 0-9999
  2. Python decode against every cord in loom_data.js (ground truth)
  3. Optional: compare Python output against Node.js knot_engine.js

USAGE:
    python parity_check.py                  # Python-only checks
    python parity_check.py --node           # Also cross-check with Node.js
"""

import json, sys, os, subprocess, random

# ═══════════════════════════════════════════════════
# 1. PYTHON KNOT ENGINE (must mirror knot_engine.js exactly)
# ═══════════════════════════════════════════════════

def decode_cord(knots):
    """Decode knot array → integer value."""
    if not knots:
        return 0
    value = 0
    for k in knots:
        t = k.get("type", "")
        if t == "S":
            value += 10 ** k.get("band", 0)
        elif t == "L":
            value += k.get("turns", 0)
        elif t == "E":
            value += 1
    return value


def encode_value(n):
    """Encode integer value → knot array."""
    if n <= 0:
        return []
    n = int(n)
    if n > 9999:
        n = 9999

    knots = []
    thousands = n // 1000
    hundreds = (n % 1000) // 100
    tens = (n % 100) // 10
    units = n % 10

    for _ in range(thousands):
        knots.append({"type": "S", "turns": 1, "band": 3})
    for _ in range(hundreds):
        knots.append({"type": "S", "turns": 1, "band": 2})
    for _ in range(tens):
        knots.append({"type": "S", "turns": 1, "band": 1})

    if units == 0:
        pass  # empty band
    elif units == 1:
        knots.append({"type": "E", "turns": 1, "band": 0})
    else:
        knots.append({"type": "L", "turns": units, "band": 0})

    return knots


# ═══════════════════════════════════════════════
# 5. DOCUMENT COMPOSITION ROUND-TRIP (CP-8d)
#    Mirrors the S04 weave assembly in index.html exactly:
#    header -> [subtotal-first?] data* [subtotal-last?] divider ... -> grand
# ═══════════════════════════════════════════════

def compose_document(sections, sum_conv="last", header=False, grand=False, camelid=False):
    """Assemble a full document cord list, mirroring the JS addC logic."""
    palette = ["MB", "AB", "GG", "KB", "RL"]
    cords = []
    pos = [1]

    def add_c(value, colour, role):
        cords.append({"pos": pos[0], "colour": colour, "value": value,
                      "knots": encode_value(value) if value > 0 else [],
                      "role": role})
        pos[0] += 1

    gt_all = sum(v for sec in sections for v in sec)
    if header:
        add_c(gt_all, "SR", "header")
    for si, sec in enumerate(sections):
        sec_col = "DB" if camelid else palette[si % len(palette)]
        st = sum(sec)
        if sum_conv == "first":
            add_c(st, "DB" if camelid else "W", "subtotal")
        for v in sec:
            add_c(v, sec_col, "data")
        if sum_conv == "last":
            add_c(st, "DB" if camelid else "W", "subtotal")
        if si < len(sections) - 1:
            add_c(0, "DB" if camelid else "HB", "divider")
    if grand:
        add_c(gt_all, "SR", "grand")
    return cords, gt_all


def test_document_composition(n_docs=200, seed=42):
    """Round-trip n_docs random composed documents through the knot engine.
    NOTE: values capped at 9999 by encode_value, so test values stay in range."""
    rng = random.Random(seed)
    fails = 0
    for _ in range(n_docs):
        sections = [[rng.randint(0, 1100) for _ in range(rng.randint(1, 3))]
                    for _ in range(rng.randint(1, 3))]
        conv = rng.choice(["first", "last"])
        header = rng.random() < 0.5
        grand = rng.random() < 0.5
        camelid = rng.random() < 0.5
        cords, gt_all = compose_document(sections, conv, header, grand, camelid)

        for c in cords:
            if decode_cord(c["knots"]) != c["value"]:
                fails += 1
        for c in cords:
            if c["role"] == "divider" and (c["value"] != 0 or c["knots"]):
                fails += 1
        subtotals = [c["value"] for c in cords if c["role"] == "subtotal"]
        expected = [sum(sec) for sec in sections]
        if subtotals != expected:
            fails += 1
        for c in cords:
            if c["role"] in ("header", "grand") and c["value"] != gt_all:
                fails += 1
    return fails


def fibre_for(category):
    """Dual-System fibre rule."""
    b_cats = {"census", "herd", "tribute"}
    a_cats = {"stores", "harvest"}
    if category in b_cats:
        return "CL", "B"
    if category in a_cats:
        return "CN", "A"
    return "CN", "A"


# ═══════════════════════════════════════════════════
# 2. ROUND-TRIP TEST (0-9999)
# ═══════════════════════════════════════════════════

def test_roundtrip():
    """Test encode→decode for every value 0-9999."""
    failures = []
    for v in range(10000):
        knots = encode_value(v)
        decoded = decode_cord(knots)
        if decoded != v:
            failures.append((v, decoded, knots))
    return failures


# ═══════════════════════════════════════════════════
# 3. GROUND TRUTH TEST (against loom_data.js)
# ═══════════════════════════════════════════════════

def load_loom_data():
    """Parse loom_data.js to extract the JSON object."""
    path = "loom_data.js"
    if not os.path.exists(path):
        return None
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()
    # Strip "const LOOM_DATA = " prefix and trailing ";\n"
    prefix = "const LOOM_DATA = "
    if text.startswith(prefix):
        text = text[len(prefix):]
    text = text.rstrip().rstrip(";")
    return json.loads(text)


def test_ground_truth(data):
    """Decode every cord in loom_data.js and compare against precomputed value."""
    mismatches = []
    total = 0
    for khipu in data["KHIPU"]:
        for cord in khipu["cords"]:
            total += 1
            decoded = decode_cord(cord["knots"])
            expected = cord["value"]
            if decoded != expected:
                mismatches.append({
                    "khipu": khipu["museum_id"],
                    "pos": cord["pos"],
                    "expected": expected,
                    "decoded": decoded,
                    "knots": cord["knots"],
                })
    return total, mismatches


# ═══════════════════════════════════════════════════
# 4. NODE.JS CROSS-CHECK (optional)
# ═══════════════════════════════════════════════════

NODE_SCRIPT = """
const {decodeCord, encodeValue} = require('./knot_engine.js');
const fs = require('fs');

// Test 1: round-trip 0-9999
let rt_fail = 0;
for (let v = 0; v < 10000; v++) {
    const knots = encodeValue(v);
    const decoded = decodeCord(knots);
    if (decoded !== v) { rt_fail++; console.error(`RT FAIL: ${v} -> ${decoded}`); }
}

// Test 2: ground truth from loom_data.js
const raw = fs.readFileSync('loom_data.js', 'utf8');
const json = raw.replace(/^const LOOM_DATA = /, '').replace(/;\\s*$/, '');
const data = JSON.parse(json);
let gt_total = 0, gt_fail = 0;
for (const khipu of data.KHIPU) {
    for (const cord of khipu.cords) {
        gt_total++;
        const decoded = decodeCord(cord.knots);
        if (decoded !== cord.value) {
            gt_fail++;
            console.error(`GT FAIL: ${khipu.museum_id} #${cord.pos} expected=${cord.value} got=${decoded}`);
        }
    }
}

// Test 3: 200 random encode->decode values, output for Python cross-check
const samples = [];
for (let i = 0; i < 200; i++) {
    const v = Math.floor(Math.random() * 10000);
    const knots = encodeValue(v);
    const decoded = decodeCord(knots);
    samples.push({v, knots: JSON.stringify(knots), decoded});
}

console.log(JSON.stringify({
    roundtrip_failures: rt_fail,
    ground_truth_total: gt_total,
    ground_truth_failures: gt_fail,
    samples: samples
}));
"""


def test_node_parity():
    """Run the JS engine via Node and compare output."""
    # Write temp script
    with open("_parity_node.js", "w") as f:
        f.write(NODE_SCRIPT)
    try:
        result = subprocess.run(
            ["node", "_parity_node.js"],
            capture_output=True, text=True, timeout=30
        )
        if result.returncode != 0:
            print(f"  Node.js error: {result.stderr[:500]}")
            return False
        out = json.loads(result.stdout)
        print(f"  JS round-trip failures:    {out['roundtrip_failures']}")
        print(f"  JS ground truth:           {out['ground_truth_total']} cords, {out['ground_truth_failures']} failures")

        # Cross-check 200 random samples
        cross_fail = 0
        for s in out["samples"]:
            py_knots = encode_value(s["v"])
            py_decoded = decode_cord(py_knots)
            if py_decoded != s["decoded"]:
                cross_fail += 1
                print(f"  CROSS FAIL: v={s['v']} py={py_decoded} js={s['decoded']}")
        print(f"  Cross-check (200 random):  {200 - cross_fail}/200 match")

        ok = (out["roundtrip_failures"] == 0 and
              out["ground_truth_failures"] == 0 and
              cross_fail == 0)
        return ok
    except FileNotFoundError:
        print("  Node.js not found — skipping JS parity check")
        return None
    except subprocess.TimeoutExpired:
        print("  Node.js timed out")
        return False
    finally:
        if os.path.exists("_parity_node.js"):
            os.remove("_parity_node.js")


# ═══════════════════════════════════════════════════
# 5. MAIN
# ═══════════════════════════════════════════════════

if __name__ == "__main__":
    use_node = "--node" in sys.argv
    all_ok = True

    print("=" * 60)
    print("KHIPU LOOM — Parity Check")
    print("=" * 60)

    # Test 1: Python round-trip
    print("\n[1] Python round-trip (0-9999)...")
    failures = test_roundtrip()
    if failures:
        print(f"  FAIL: {len(failures)} mismatches")
        for v, d, k in failures[:10]:
            print(f"    {v} -> {d} (knots={k})")
        all_ok = False
    else:
        print("  PASS: 10,000/10,000 round-trips OK")

    # Test 2: Ground truth
    print("\n[2] Ground truth (loom_data.js)...")
    data = load_loom_data()
    if data is None:
        print("  SKIP: loom_data.js not found")
    else:
        total, mismatches = test_ground_truth(data)
        if mismatches:
            print(f"  FAIL: {len(mismatches)}/{total} mismatches")
            for m in mismatches[:10]:
                print(f"    {m['khipu']} #{m['pos']}: expected={m['expected']} decoded={m['decoded']} knots={m['knots']}")
            all_ok = False
        else:
            print(f"  PASS: {total}/{total} cords decoded correctly")

    # Test 3: Node.js parity
    if use_node:
        print("\n[3] Node.js cross-check...")
        result = test_node_parity()
        if result is None:
            print("  SKIP: Node.js not available")
        elif result:
            print("  PASS: JS↔Python parity confirmed")
        else:
            print("  FAIL: JS↔Python parity broken")
            all_ok = False
    else:
        print("\n[3] Node.js cross-check... SKIP (run with --node to enable)")

    # Test 4: Dual-System fibre rule
    print("\n[4] Dual-System fibre rule...")
    checks = [
        ("census", "CL", "B"), ("herd", "CL", "B"), ("tribute", "CL", "B"),
        ("stores", "CN", "A"), ("harvest", "CN", "A"), ("custom", "CN", "A"),
    ]
    fibre_ok = True
    for cat, exp_f, exp_s in checks:
        f, s = fibre_for(cat)
        if f != exp_f or s != exp_s:
            print(f"  FAIL: {cat} -> fiber={f} system={s} (expected {exp_f}/{exp_s})")
            fibre_ok = False
    if fibre_ok:
        print("  PASS: All 6 categories map correctly")
    else:
        all_ok = False

    # Test 5: Document composition round-trip (CP-8d)
    print("\n[5] Document composition round-trip (200 random documents)...")
    doc_fails = test_document_composition()
    if doc_fails == 0:
        print("  PASS: headers, sections, subtotals (both conventions), dividers, grand totals all round-trip")
    else:
        print(f"  FAIL: {doc_fails} composition failures")
        all_ok = False

    # Summary
    print("\n" + "=" * 60)
    if all_ok:
        print("ALL PARITY CHECKS PASSED")
    else:
        print("PARITY FAILURES DETECTED — do not proceed to CP-3")
    print("=" * 60)

    sys.exit(0 if all_ok else 1)
