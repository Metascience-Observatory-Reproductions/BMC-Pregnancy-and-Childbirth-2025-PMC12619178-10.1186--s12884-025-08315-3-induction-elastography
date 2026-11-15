"""Consistency checks on Supplementary Material 1 that need no generator, plus the searches that
back the statements under "Not explained" in README.md. Needs only NumPy (and replay.py in this folder).

Run: python checks.py        (prints numbered checks; takes about a minute for check 9)
"""

import csv
import re
import sys
import zipfile
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
import replay
from replay import COLUMNS, DATA, HERE, r_rnorm_std, r_set_seed_mt, r_unif

rows = replay.load_sheet()
by_row = {int(r["sheet_row"]): r for r in rows}
REAL = range(2, 161)          # sheet rows 2..160: 159 rows that supply the mean and SD
GEN = range(161, 1002)        # sheet rows 161..1001: 841 rows matched to the stream
HEAD = list(rows[0])
C = {name: name for name, _ in COLUMNS}
HR, ECI, IOS, EOS, SR, CL, BISHOP, FW, BMI, AGE = [c for c, _ in COLUMNS]
OUTCOME = HEAD[1]


def col(name, rng, cast=float):
    return np.array([cast(by_row[i][name]) for i in rng])


def dec(text):
    return len(text.split(".")[1]) if "." in text else 0


def head(n, title):
    print(f"\n[{n}] {title}")


# ---------------------------------------------------------------------------------------------------
head(1, "Sheet layout: 1000 data rows; rows 2-160 versus rows 161-1001")
print(f"  data rows: {len(rows)} (sheet rows 2..{len(rows) + 1}); rows 2-160 = {len(REAL)}, rows 161-1001 = {len(GEN)}")
print("  The paper says: 'a total of 1000 cases' (Materials and methods, Subjects).")

# ---------------------------------------------------------------------------------------------------
head(2, "Mean and SD of rows 2-160 are the generator's location and scale (replay.py uses them unrounded)")
print(f"  {'column':58s} {'mean 2-160':>12s} {'sd 2-160':>11s} | {'mean 161-1001':>13s} {'sd 161-1001':>11s}")
for name, _ in COLUMNS:
    r, g = col(name, REAL), col(name, GEN)
    print(f"  {name[:58]:58s} {r.mean():12.6f} {r.std(ddof=1):11.6f} | {g.mean():13.6f} {g.std(ddof=1):11.6f}")
print("  (the moments of rows 161-1001 are those of 841 draws from the stream, so they differ from the parameters by sampling error)")

# ---------------------------------------------------------------------------------------------------
head(3, "Printed precision differs between the two row ranges (decimal places in the cell text)")
print(f"  {'column':58s} {'rows 2-160: decimals (count)':>40s} | {'rows 161-1001: decimals (count)':>36s}")
for name, _ in COLUMNS:
    def tally(rng):
        t = {}
        for i in rng:
            k = dec(by_row[i][name])
            t[k] = t.get(k, 0) + 1
        return " ".join(f"{k}:{v}" for k, v in sorted(t.items()))
    print(f"  {name[:58]:58s} {tally(REAL):>40s} | {tally(GEN):>36s}")
print("  The paper: 'Each pregnant woman was measured 3 times, and the average value was taken.' (Materials and methods, Image analysis)")
long_real = sum(dec(by_row[i][ECI]) >= 14 for i in REAL)
print(f"  ECI cells with 14 or more decimals (non-terminating averages): rows 2-160: {long_real} of 159; rows 161-1001: "
      f"{sum(dec(by_row[i][ECI]) >= 14 for i in GEN)} of 841")

# ---------------------------------------------------------------------------------------------------
head(4, "Strain ratio versus IOS / EOS")
ratio = lambda rng: col(IOS, rng) / col(EOS, rng)
d_real = col(SR, REAL) - ratio(REAL)
d_gen = col(SR, GEN) - ratio(GEN)
print(f"  rows 2-160: max |SR - IOS/EOS| = {np.abs(d_real).max():.2e}  (the cells hold the formula =D/E)")
print(f"  rows 161-1001: max |SR - IOS/EOS| = {np.abs(d_gen).max():.3f}; "
      f"{int((np.abs(d_gen) > 0.01).sum())} of 841 differ by more than 0.01; "
      f"correlation of SR with IOS/EOS = {np.corrcoef(col(SR, GEN), ratio(GEN))[0, 1]:.3f}")
try:
    with zipfile.ZipFile(HERE / "sources" / "12884_2025_8315_MOESM1_ESM.xlsx") as z:
        xml = z.read("xl/worksheets/sheet1.xml").decode("utf-8")
    fcells = re.findall(r'<c r="F(\d+)"[^>]*>\s*<f[ >/]', xml)
    nums = sorted(int(x) for x in fcells)
    print(f"  in the .xlsx, column F holds a formula in {len(nums)} cells: rows {nums[0]}..{nums[-1]}; rows 161-1001 hold typed numbers")
except FileNotFoundError:
    print("  (sources/12884_2025_8315_MOESM1_ESM.xlsx not present: formula count skipped)")
neg = int((col(SR, GEN) < 0).sum())
print(f"  negative Strain ratio values: rows 2-160: {int((col(SR, REAL) < 0).sum())}; rows 161-1001: {neg}")

# ---------------------------------------------------------------------------------------------------
head(5, "Values outside the range of the first 159 rows, and physically implausible values")
for name, _ in COLUMNS:
    r, g = col(name, REAL), col(name, GEN)
    out_ = int(((g < r.min()) | (g > r.max())).sum())
    print(f"  {name[:58]:58s} rows 2-160 range [{r.min():g}, {r.max():g}]; rows 161-1001 range [{g.min():g}, {g.max():g}]; "
          f"{out_} of 841 outside the first range")
print(f"  Cervical length below 1.0 cm: rows 2-160: {int((col(CL, REAL) < 1).sum())}, rows 161-1001: {int((col(CL, GEN) < 1).sum())}"
      f" (smallest {col(CL, GEN).min():g} cm)")
print(f"  BMI below 14: rows 2-160: {int((col(BMI, REAL) < 14).sum())}, rows 161-1001: {int((col(BMI, GEN) < 14).sum())}"
      f" (smallest in rows 2-160: {col(BMI, REAL).min():.3f}; in rows 161-1001: {col(BMI, GEN).min():.3f})")
print(f"  Bishop rating values: rows 2-160 {sorted(set(int(v) for v in col(BISHOP, REAL)))}; rows 161-1001 {sorted(set(int(v) for v in col(BISHOP, GEN)))}")

# ---------------------------------------------------------------------------------------------------
head(6, "Outcome column versus the paper's group sizes")
oc = col(OUTCOME, range(2, 1002), int)
ones = [i for i in range(2, 1002) if int(by_row[i][OUTCOME]) == 1]
print(f"  '{OUTCOME}': 0 in {int((oc == 0).sum())} rows, 1 in {int((oc == 1).sum())} rows; the 1s are in sheet rows {ones[0]}..{ones[-1]}"
      f" ({len(ones)} consecutive rows: {ones == list(range(ones[0], ones[-1] + 1))})")
print("  The paper reports success in 715 (71.5%) and failure in 285 (28.5%) of 1000 (Results, 'Comparative analysis of clinical metrics')."
      " The sheet's 0/1 split (899/101) is not that split; the sheet does not say which code is which.")

# ---------------------------------------------------------------------------------------------------
head(7, "Paper's Tables 1 and 2 versus the sheet (mean ± SD)")
TABLE = [  # (label, sheet column, success mean, sd, failure mean, sd)
    ("T2 HR", HR, 46.9, 13.6, 54.1, 10.6), ("T2 ECI", ECI, 3.91, 0.99, 3.50, 1.12),
    ("T2 IOS", IOS, 0.38, 0.11, 0.35, 0.09), ("T2 EOS", EOS, 0.35, 0.10, 0.32, 0.08),
    ("T2 IOS/EOS", SR, 0.34, 0.10, 0.33, 0.09), ("T1 age", AGE, 29.2, 5.2, 30.4, 6.3),
    ("T1 BMI", BMI, 24.3, 3.4, 25.4, 3.6), ("T1 CL", CL, 2.59, 0.68, 2.67, 0.64),
    ("T1 Bishop", BISHOP, 5.19, 0.78, 4.87, 0.89), ("T1 birth weight", FW, 3056.5, 444.6, 3157.8, 497.1),
]
all_rows = range(2, 1002)
print(f"  {'':16s} {'paper success':>16s} {'paper failure':>16s} | {'sheet all 1000':>16s} {'sheet code 0':>16s} {'sheet code 1':>16s}")
for lab, name, m1, s1, m0, s0 in TABLE:
    x = col(name, all_rows)
    f = lambda v: f"{v.mean():.4g} ± {v.std(ddof=1):.3g}"
    print(f"  {lab:16s} {f'{m1:g} ± {s1:g}':>16s} {f'{m0:g} ± {s0:g}':>16s} | {f(x):>16s} {f(x[oc == 0]):>16s} {f(x[oc == 1]):>16s}")
print("  No row of the table equals the corresponding sheet summary for all rows or for either outcome code.")
print("  Table 2 gives IOS/EOS = 0.34 ± 0.10 and 0.33 ± 0.09, while its own IOS (0.38, 0.35) and EOS (0.35, 0.32) means have a ratio near 1.1,")
print(f"  and the sheet's Strain ratio averages {col(SR, all_rows).mean():.3f}.")
# denominators implied by Table 1's percentages
for lab, n, pct in [("Cervical surgical history", 11, 9.73), ("  (failed group)", 3, 6.67), ("Previous curettage", 12, 10.6),
                    ("  (failed group)", 8, 17.8), ("Smoking history", 3, 2.65), ("  (failed group)", 1, 2.22),
                    ("IVF-ET", 6, 5.31), ("  (failed group)", 2, 4.44)]:
    print(f"  Table 1 {lab:28s} {n} = {pct}%  -> implied group size {n / pct * 100:.1f}")
print("  (the group sizes in the header are 715 and 285; the percentages imply about 113 and 45, i.e. 158 women)")

# ---------------------------------------------------------------------------------------------------
head(8, "The seven yes/no columns and three constant columns")
for name in HEAD[12:22]:
    tr = {}
    for rng, lab in ((REAL, "rows 2-160"), (GEN, "rows 161-1001")):
        c = {}
        for i in rng:
            v = by_row[i][name]
            c[v if v else "(blank)"] = c.get(v if v else "(blank)", 0) + 1
        tr[lab] = ", ".join(f"{k}:{v}" for k, v in sorted(c.items()))
    print(f"  {name[:46]:46s} rows 2-160 {{{tr['rows 2-160']}}}  rows 161-1001 {{{tr['rows 161-1001']}}}")

# ---------------------------------------------------------------------------------------------------
head(9, "Search: do the sparse 0/1 columns of rows 161-1001 come from the same seed-123 stream?")
# For a column with k >= 3 ones among 841 rows, test whether any 841-long window of (a) the seed-123 uniforms
# (first 40000) or (b) the seed-123 normals (first 20000), read in either direction, separates the ones from
# the zeros by a single threshold. For k ones the chance of that is ~ 1 / C(841, k) per window.
bg = r_set_seed_mt(123)
u = r_unif(bg, 40000)
z = r_rnorm_std(123, 20000)
n = len(GEN)
found = []
for name in HEAD[15:22]:
    v = np.array([int(by_row[i][name]) for i in GEN])
    k = int(v.sum())
    if k < 3:
        print(f"  {name[:46]:46s} {k} one(s) among {n}: too few to test")
        continue
    hits = 0
    for label, s in (("uniform", u), ("normal", z)):
        win = np.lib.stride_tricks.sliding_window_view(s, n)
        for sign in (1, -1):
            w = sign * win
            hi_ones = np.where(v == 1, w, -np.inf).max(axis=1)
            lo_zero = np.where(v == 0, w, np.inf).min(axis=1)
            hits += int((hi_ones < lo_zero).sum())
    print(f"  {name[:46]:46s} {k} ones among {n}: windows separating the ones from the zeros: {hits}")
    if hits:
        found.append(name)
print("  windows tested per column: %d (uniform) + %d (normal), each in both directions" % (len(u) - n + 1, len(z) - n + 1))
print("  columns with a separating window: " + (", ".join(found) if found else "none"))

# ---------------------------------------------------------------------------------------------------
head(10, "Near-miss cells: a small change of the two parameters would make them match")
# Least-squares fit of (published - generated) = dm + ds * z over the 841 cells of a column.
z_all = r_rnorm_std(123, 10000)
print(f"  {'column':58s} {'cells >0.5 unit':>16s} {'largest miss':>13s}  {'fitted shift of mean, sd':>28s}")
for k, (name, d) in enumerate(COLUMNS):
    real = col(name, REAL)
    m, s = real.mean(), real.std(ddof=1)
    zz = z_all[k * 1000 + 1: k * 1000 + 842]
    pub = col(name, GEN)
    e = pub - (m + s * zz)
    unit = 10.0 ** (-d)
    bad = int((np.abs(e) > 0.5 * unit * (1 + 1e-9)).sum())
    if bad:
        dm, ds = np.polyfit(zz, e, 1)[::-1]
        print(f"  {name[:58]:58s} {bad:16d} {np.abs(e).max() / unit:10.3f} u  {dm:12.2e} {ds:12.2e}")
    else:
        print(f"  {name[:58]:58s} {bad:16d} {np.abs(e).max() / unit:10.3f} u")
print("  (u = one unit of the last printed digit; a reproduced cell has |published - generated| <= 0.5 u)")
# ---------------------------------------------------------------------------------------------------
head(11, "Does the sheet support the paper's logistic model (Table 3: Bishop score, CL, HR, ECI)?")
y = (oc == 1).astype(float)
X = np.column_stack([np.ones(1000), col(BISHOP, all_rows), col(CL, all_rows), col(HR, all_rows), col(ECI, all_rows)])
Xs = X.copy()
Xs[:, 1:] = (X[:, 1:] - X[:, 1:].mean(0)) / X[:, 1:].std(0)          # standardised predictors; coefficients per SD
b = np.zeros(5)
for _ in range(50):                                                   # iteratively reweighted least squares
    p = 1 / (1 + np.exp(-Xs @ b))
    W = p * (1 - p)
    b = b + np.linalg.solve(Xs.T @ (Xs * W[:, None]), Xs.T @ (y - p))
p = 1 / (1 + np.exp(-Xs @ b))
se = np.sqrt(np.diag(np.linalg.inv(Xs.T @ (Xs * (p * (1 - p))[:, None]))))
order = np.argsort(p)
ranks = np.empty(1000)
ranks[order] = np.arange(1, 1001)
auc = (ranks[y == 1].sum() - y.sum() * (y.sum() + 1) / 2) / (y.sum() * (1000 - y.sum()))
print("  outcome code 1 on Bishop, CL, HR, ECI (standardised), all 1000 rows:")
for nm, bi, si in zip(["constant", "Bishop", "CL", "HR", "ECI"], b, se):
    print(f"    {nm:9s} coefficient {bi:7.3f}  SE {si:6.3f}  z {bi / si:6.2f}")
print(f"  AUC of the fitted model on the sheet: {auc:.3f}   (the paper: AUC 0.79, 95% CI 0.71-0.85, Results, 'Validation and evaluation')")
sys.exit(0)
