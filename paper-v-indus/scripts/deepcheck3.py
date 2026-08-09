#!/usr/bin/env python3
"""
deepcheck3.py -- A2: null ladder on the OUT-OF-CORPUS (lipi) holdout.

Grammar frozen from the FULL primary corpus (IF161 protocol, unchanged).
Nulls fitted on the PRIMARY corpus only, generated at lipi holdout lengths.
Holdout uses the STRICT IF161 definition: genuinely-new CISI codes only,
excluding the 222 unlinked (cisi == '-') rows -- reproduces n = 959.

Stdlib only. Read-only on indus.db + lipi_inscriptions.csv.
Runs from either the flat Latest_MDP_research folder or the
mdp-ancient-scripts/paper-v-indus repo layout -- paths are resolved by search.
"""
import csv, re, os, sys, random, statistics, importlib.util
from collections import Counter, defaultdict

# -------------------------------------------------------------------------
# Path resolution -- works from either folder layout
# -------------------------------------------------------------------------

HERE = os.path.dirname(os.path.abspath(__file__))

def find(name, extra=()):
    """Locate a file by trying common relative locations, then walking."""
    cands = [
        os.path.join(HERE, name),
        os.path.join(HERE, "scripts", name),
        os.path.join(HERE, "data", name),
        os.path.join(HERE, "Karp_Indus_Graph", "data", name),
        os.path.join(HERE, "paper-v-indus", name),
        os.path.join(HERE, "paper-v-indus", "scripts", name),
        os.path.join(HERE, "paper-v-indus", "data", name),
        os.path.join(HERE, "..", "data", name),
        os.path.join(HERE, "..", name),
    ] + [os.path.join(HERE, p, name) for p in extra]
    for c in cands:
        if os.path.exists(c):
            return os.path.abspath(c)
    for root, _dirs, files in os.walk(HERE):
        if name in files:
            return os.path.join(root, name)
    sys.exit(f"FATAL: could not locate {name} anywhere under {HERE}")

BATTERY = find("indus_if162_null_battery.py")
DB      = find("indus.db")
LIPI    = find("lipi_inscriptions.csv")
# basenames only: absolute paths differ per machine and would break the
# byte-identical reference comparison in run_all.py
print(f"[paths] battery : {os.path.basename(BATTERY)}")
print(f"[paths] database: {os.path.basename(DB)}")
print(f"[paths] lipi csv: {os.path.basename(LIPI)}")

spec = importlib.util.spec_from_file_location("nb", BATTERY)
nb = importlib.util.module_from_spec(spec); spec.loader.exec_module(nb)

MIN_LEN = 3
END = "<END>"
TOKEN_RE = re.compile(r"[+\]\[]")

def clean(text):
    """'+740-017-495-000+' -> [740, 17, 495]  (verbatim from IF161)."""
    if not text:
        return []
    s = TOKEN_RE.sub("", text.strip())
    o = []
    for t in s.split("-"):
        t = t.strip()
        if not t:
            continue
        if "/" in t:
            t = t.split("/")[0]
        if t == "000":
            continue
        try:
            o.append(int(t))
        except ValueError:
            continue
    return o

# -------------------------------------------------------------------------

con = nb.load(DB)
ins = nb.build_corpus(con)
primary = [s for s in ins.values() if len(s) >= MIN_LEN]
db_cisi = {r[0] for r in con.execute("SELECT DISTINCT cisi FROM seal")}

hold = []
skipped_unlinked = 0
for row in csv.DictReader(open(LIPI, encoding="utf-8")):
    c = row.get("cisi", "-")
    if c in db_cisi:
        continue
    if c == "-" or not c:
        skipped_unlinked += 1      # STRICT: object overlap impossible only
        continue                    # for genuinely-new CISI codes (IF161)
    q = clean(row.get("text", ""))
    if len(q) >= MIN_LEN:
        hold.append(q)
print(f"[holdout] STRICT lipi holdout: {len(hold):,} inscriptions, "
      f"{sum(map(len, hold)):,} tokens "
      f"({skipped_unlinked:,} unlinked cisi='-' rows excluded)")

classes, det = nb.derive_grammar(primary)      # frozen on FULL primary corpus
uni, first, t1 = nb.build_samplers(primary)

def end_chain(train):
    f = Counter(); tr = defaultdict(Counter)
    for s in train:
        f[s[0]] += 1
        for a, b in zip(s, s[1:]):
            tr[a][b] += 1
        tr[s[-1]][END] += 1                     # absorbing END state
    p = lambda c: (list(c.keys()), list(c.values()))
    return p(f), {a: p(c) for a, c in tr.items()}

fp, tc = end_chain(primary)

def gen_d3r(rng, lengths):
    """END-aware chain, length-matched by rejection. Never sees H/M/T."""
    want = Counter(lengths); docs = []
    for L, need in want.items():
        got = 0; tries = 0
        while got < need and tries < 4000 * need:
            tries += 1
            seq = [nb.draw(rng, fp)]
            while True:
                p = tc.get(seq[-1])
                if p is None:
                    seq.append(END); break
                n = nb.draw(rng, p); seq.append(n)
                if n == END:
                    break
                if len(seq) > 40:
                    seq.append(END); break
            body = seq[:-1]
            if len(body) == L:
                docs.append(body); got += 1
    return docs

def build_pos(train):
    b = defaultdict(Counter)
    for s in train:
        for i, g in enumerate(s):
            b['F' if i == 0 else ('L' if i == len(s) - 1 else 'M')][g] += 1
    return {k: (list(v.keys()), list(v.values())) for k, v in b.items()}

pos = build_pos(primary)

rng = random.Random(42)
L = [len(s) for s in hold]
R = {'A': [], 'B': [], 'D1': [], 'P': [], 'D3r': []}
for _ in range(20):
    R['A'].append(nb.parse_rate(hold, classes, det))
    R['B'].append(nb.parse_rate(nb.scramble_corpus(rng, hold), classes, det))
    R['D1'].append(nb.parse_rate(
        nb.gen_markov1(rng, L, first, t1, uni), classes, det))
    R['P'].append(nb.parse_rate(
        [[nb.draw(rng, pos['F'])] + [nb.draw(rng, pos['M']) for _ in range(n - 2)]
         + [nb.draw(rng, pos['L'])] for n in L], classes, det))
    R['D3r'].append(nb.parse_rate(gen_d3r(rng, L), classes, det))

m = statistics.mean
lines = []
def out(s=""):
    print(s); lines.append(s)

out("\n" + "=" * 70)
out("A2 -- OUT-OF-CORPUS NULL LADDER (frozen grammar, STRICT n=959 holdout)")
out("=" * 70)
out(f"  {'condition':<34}{'parse':>9}{'gap vs A':>11}")
for k, lab in [('A',   'A   real lipi holdout documents'),
               ('B',   'B   order-shuffled'),
               ('P',   'P   positional-marginal'),
               ('D1',  'D1  Markov-1 (no END)'),
               ('D3r', 'D3r Markov-1 + absorbing END')]:
    g = '' if k == 'A' else f"{m(R['A']) - m(R[k]):>+11.1f}"
    out(f"  {lab:<34}{m(R[k]):>8.1f}%{g}")
out("")
out("  Expected (Opus run, seed 42): A 80.3 / B 35.3 / P 77.7 / D1 76.2 / D3r 88.0")
out("  NOTE: IF161's published shuffled null is 38.2%, computed by bootstrapping")
out("  20 resamples of the fixed holdout; this script shuffles the whole holdout")
out("  20 times. Different procedure, not a data discrepancy -- state which the")
out("  paper uses.")
out("=" * 70)

REPORT_PATH = "deepcheck3_report.txt"   # written to CWD, per run_all.py convention
with open(REPORT_PATH, "w", encoding="utf-8") as f:
    f.write("\n".join(lines))
print(f"\nReport written to {REPORT_PATH}")
