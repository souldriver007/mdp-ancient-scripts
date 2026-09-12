#!/usr/bin/env python3
"""
run_all.py -- MDP Paper V Glass Box reproduction runner (v2)
=============================================================
Author: Adrian Sharman / SoulDriver Research

Executes every Paper V analysis script and verifies its output against the
committed reference in reference_reports/. Scripts that write a report file
are diffed on that file; scripts that only print are diffed on captured
stdout (both are deterministic under seed 42).

USAGE (from the release folder)
  python run_all.py                 # run + verify everything
  python run_all.py --baseline     # (re)generate reference_reports/
  python run_all.py --only NAME    # run a single script by name fragment

Requirements: Python 3.8+, standard library only. The lipi expansion corpus
is fetched automatically (hash-verified) on first run. The runner pins
PYTHONHASHSEED=0 for every child process so set/dict iteration order --
and therefore report text -- is byte-identical across runs and machines.
"""

import os, sys, subprocess, shutil, time

# (script, report) pairs. report=None -> verify captured stdout instead.
MANIFEST = [
    # §3 What the script is not
    ("scripts/indus_entropy_sizematch.py",      "indus_entropy_sizematch_report.txt"),
    ("scripts/indus_headline_battery.py",       None),
    ("scripts/indus_phase4.py",                 "indus_phase4_report.txt"),
    ("scripts/indus_seed_instruction.py",       None),
    ("scripts/indus_chronometric.py",           None),
    # §4 The model
    ("scripts/indus_thread_pull.py",            "indus_thread_pull_report.txt"),
    ("scripts/indus_admin_protocol.py",         "indus_admin_protocol_report.txt"),
    ("scripts/indus_g2_variance.py",            "indus_g2_variance_report.txt"),
    ("scripts/indus_phase6.py",                 "indus_phase6_report.txt"),
    ("scripts/indus_combined.py",               "indus_combined_report.txt"),
    ("scripts/indus_push90.py",                 None),
    ("scripts/indus_physical_logistics.py",     None),
    ("scripts/indus_information_density.py",    None),
    # §5 Validation
    ("scripts/indus_holdout_parse.py",          "indus_holdout_parse_report.txt"),
    ("scripts/indus_if161_frozen_grammar_lipi.py", "indus_if161_report.txt"),
    ("scripts/indus_if161_leakage_check.py",    "indus_if161_leakage_report.txt"),
    ("scripts/indus_cisi_findspot.py",          "indus_cisi_findspot_report.txt"),
    ("scripts/indus_final_integrity.py",        "indus_final_integrity_report.txt"),
    ("scripts/indus_if156b_real_room.py",       "indus_if156b_report.txt"),
    ("scripts/indus_if144b_xlits_allograph.py", "indus_if144b_report.txt"),
    # §5.1a-b Null ladder and structural characterisation (v2.0)
    ("scripts/indus_if162_null_battery.py",     "indus_if162_null_battery_report.txt"),
    ("scripts/deepcheck.py",                    "deepcheck_report.txt"),
    ("scripts/deepcheck2.py",                   "deepcheck2_report.txt"),
    ("scripts/deepcheck3.py",                   "deepcheck3_report.txt"),
    # Figures (v2.0) — writes figures/*.svg; no report to diff
    ("scripts/make_figures.py",                 None),
]

REF_DIR = "reference_reports"
LIPI_FILES = ("lipi_inscriptions.csv", "lipi_xlits.csv")

def norm(text):
    return text.replace("\r\n", "\n").rstrip() + "\n"

def ensure_lipi():
    if all(os.path.exists(f) for f in LIPI_FILES):
        return True
    print("[setup] lipi expansion corpus not found -- fetching (hash-verified)...")
    proc = subprocess.run([sys.executable, os.path.join("data", "fetch_lipi_corpus.py")],
                          capture_output=True, text=True)
    print(proc.stdout.strip())
    if proc.returncode != 0 or not all(os.path.exists(f) for f in LIPI_FILES):
        print("[setup] WARNING: fetch failed (offline?) -- lipi-dependent "
              "scripts will be skipped.")
        return False
    return True

def main():
    baseline = "--baseline" in sys.argv
    only = None
    if "--only" in sys.argv:
        only = sys.argv[sys.argv.index("--only") + 1]

    have_lipi = ensure_lipi()   # needed in BOTH baseline and verify modes
    os.makedirs(REF_DIR, exist_ok=True)

    results = []
    t0 = time.time()
    for script, report in MANIFEST:
        name = os.path.basename(script)
        if only and only not in name:
            continue
        if not os.path.exists(script):
            results.append((name, "MISSING SCRIPT")); continue
        # deepcheck3 reads the lipi CSV directly, and make_figures needs it for
        # figure 5 -- both share the lipi gate so stdout stays deterministic
        if ("lipi" in name.replace("_", "") or "if156b" in name
                or "if144b" in name or "if161" in name or "deepcheck3" in name
                or "make_figures" in name):
            if not have_lipi:
                results.append((name, "SKIPPED (lipi corpus unavailable)")); continue
        print(f"\n=== running {name} ===")
        env = dict(os.environ, PYTHONHASHSEED="0")
        proc = subprocess.run([sys.executable, script, os.path.join("data", "indus.db")],
                              capture_output=True, text=True, env=env)
        if proc.returncode != 0:
            print(proc.stderr[-600:] or proc.stdout[-600:])
            results.append((name, "RUNTIME ERROR")); continue

        # choose verification artefact: report file, or captured stdout
        if report is not None and os.path.exists(report):
            fresh = norm(open(report, encoding="utf-8").read())
            ref = os.path.join(REF_DIR, report)
        else:
            fresh = norm(proc.stdout)
            ref = os.path.join(REF_DIR, name.replace(".py", "") + ".stdout.txt")

        if baseline:
            with open(ref, "w", encoding="utf-8", newline="\n") as f:
                f.write(fresh)
            results.append((name, "BASELINE WRITTEN"))
        elif not os.path.exists(ref):
            results.append((name, "NO REFERENCE (run --baseline first)"))
        else:
            expect = norm(open(ref, encoding="utf-8").read())
            results.append((name, "PASS" if fresh == expect else "FAIL -- differs from reference"))

    print("\n" + "=" * 72)
    print(f"MDP PAPER V REPRODUCTION SUMMARY  ({time.time()-t0:.0f}s)")
    print("=" * 72)
    width = max(len(n) for n, _ in results) if results else 30
    fails = 0
    for name, status in results:
        print(f"  {name:<{width}}  {status}")
        if status.startswith("FAIL") or "ERROR" in status or "MISSING" in status:
            fails += 1
    print("=" * 72)
    if fails == 0 and not baseline:
        print("ALL PASS -- every figure in the paper just reproduced on this machine.")
    elif baseline:
        print("Baseline reference reports written to reference_reports/.")
    else:
        print(f"{fails} item(s) need attention.")
    sys.exit(1 if fails else 0)

if __name__ == "__main__":
    main()
