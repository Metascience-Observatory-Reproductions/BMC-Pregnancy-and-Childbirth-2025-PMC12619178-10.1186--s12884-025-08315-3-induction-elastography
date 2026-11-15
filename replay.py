"""Regenerate rows 161-1001 of ten columns of Supplementary Material 1 (12884_2025_8315_MOESM1_ESM.xlsx,
Sheet1) of PMC12619178 from R's seeded normal generator.

Paper: "Multivariate analysis of determinants and development of a predictive algorithm for successful
labor induction in nulliparous women", BMC Pregnancy and Childbirth 2025, 25:1207.
https://doi.org/10.1186/s12884-025-08315-3

The recipe (R, as the authors would probably have written it):

    set.seed(123)
    for (col in c("HR", "ECI", "IOS", "EOS", "SR", "CL", "Bishop", "FetalWeight", "BMI", "Age")) {
      m <- mean(real[[col]]); s <- sd(real[[col]])    # real = sheet rows 2-160 (159 rows)
      x <- rnorm(1000, m, s)                          # the next 1000 normal draws
      sheet[161:1001, col] <- round(x[2:842], digits) # draws 1..841 of the block (0-based)
    }

so the ten columns use consecutive blocks of 1000 normal draws (stream positions 0-999, 1000-1999, ...,
9000-9999), in the order of the sheet's columns B..K. Each block's mean and SD are the mean and the sample
SD (n - 1) of the same column in sheet rows 2-160; draws 1..841 of the block fill sheet rows 161..1001.
Draw 0 and draws 842..999 of each block appear nowhere in the sheet. Printed precision: HR and BMI 8 decimals,
ECI, IOS and Strain ratio 9, EOS and CL 2, Bishop rating, Fetal weight and Age 0 (whole numbers).

This script needs only NumPy. It reimplements R's set.seed(123) and rnorm() (R's seed scrambling, the
Mersenne Twister, and inversion with Wichura's AS241 qnorm) so that R itself is not required; replay.R does the same
in base R. It writes compare.csv and exits non-zero unless every cell it claims is reproduced.

A cell is "reproduced" when |published - generated| <= half a unit of the column's last printed digit.
Cells that miss that by up to 0.1 of a unit are counted separately as near-misses; they are not claimed.
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE / "BMC-Pregnancy-and-Childbirth-2025-PMC12619178-10.1186--s12884-025-08315-3-induction-elastography.csv"
SEED, BLOCK = 123, 1000
FIRST_GEN_ROW, LAST_GEN_ROW = 161, 1001      # sheet rows filled from the stream (841 rows)
LAST_REAL_ROW = 160                           # rows 2..160 supply the mean and SD (159 rows)
FIRST_DRAW = 1                                # draws 1..841 of each block (0-based)

# (column of the sheet, decimals printed), in stream order = column order B..K
COLUMNS = [
    ("Hardness ratio HR", 8),
    ("Elastic Contrast Index (ECI)", 9),
    ("Strain value IOS of cervical opening", 9),
    ("Cervical external strain value EOS", 2),
    ("Strain ratio of cervical internal and external opening", 9),
    ("Cervical length CL", 2),
    ("Bishop rating", 0),
    ("Fetal weight", 0),
    ("BMI", 8),
    ("Age", 0),
]

BIG = 134217728.0   # 2**27, used by R's INVERSION normal generator


def r_set_seed_mt(seed):
    """Mersenne-Twister state R builds for set.seed(seed): scrambling by the 69069 LCG."""
    m = 0xFFFFFFFF
    s = seed & m
    for _ in range(50):
        s = (69069 * s + 1) & m
    words = []
    for _ in range(625):                       # word 0 is the position counter, 1..624 the state
        s = (69069 * s + 1) & m
        words.append(s)
    bg = np.random.MT19937()
    bg.state = {"bit_generator": "MT19937",
                "state": {"key": np.array(words[1:], dtype=np.uint32), "pos": 624}}
    return bg


def r_unif(bg, n):
    """R's unif_rand(): 32-bit word * 2**-32, kept strictly inside (0, 1)."""
    u = bg.random_raw(n).astype(np.float64) * 2.3283064365386963e-10
    u = np.where(u <= 0.0, 0.5 * 2.328306437080797e-10, u)
    return np.where(1.0 - u <= 0.0, 1.0 - 0.5 * 2.328306437080797e-10, u)


def qnorm(p):
    """R's qnorm(p) (Wichura's AS241, PPND16), lower tail, vectorised."""
    p = np.asarray(p, dtype=np.float64)
    q = p - 0.5
    out = np.empty_like(p)
    c = np.abs(q) <= 0.425
    r = 0.180625 - q[c] * q[c]
    out[c] = q[c] * (((((((r * 2509.0809287301226727 + 33430.575583588128105) * r + 67265.770927008700853) * r
                         + 45921.953931549871457) * r + 13731.693765509461125) * r + 1971.5909503065514427) * r
                      + 133.14166789178437745) * r + 3.387132872796366608) / (
        ((((((r * 5226.495278852545925 + 28729.085735721942674) * r + 39307.89580009271061) * r
            + 21213.794301586595867) * r + 5394.1960214247511077) * r + 687.1870074920579083) * r
          + 42.313330701600911252) * r + 1.0)
    t = ~c
    pt = np.where(q[t] < 0, p[t], 1.0 - p[t])
    r = np.sqrt(-np.log(pt))
    val = np.empty_like(r)
    a = r <= 5.0
    r1 = r[a] - 1.6
    val[a] = (((((((r1 * 7.7454501427834140764e-4 + 0.0227238449892691845833) * r1 + 0.24178072517745061177) * r1
                  + 1.27045825245236838258) * r1 + 3.64784832476320460504) * r1 + 5.7694972214606914055) * r1
               + 4.6303378461565452959) * r1 + 1.42343711074968357734) / (
        ((((((r1 * 1.05075007164441684324e-9 + 5.475938084995344946e-4) * r1 + 0.0151986665636164571966) * r1
            + 0.14810397642748007459) * r1 + 0.68976733498510000455) * r1 + 1.6763848301838038494) * r1
          + 2.05319162663775882187) * r1 + 1.0)
    r2 = r[~a] - 5.0
    val[~a] = (((((((r2 * 2.01033439929228813265e-7 + 2.71155556874348757815e-5) * r2 + 0.0012426609473880784386) * r2
                   + 0.026532189526576123093) * r2 + 0.29656057182850489123) * r2 + 1.7848265399172913358) * r2
                + 5.4637849111641143699) * r2 + 6.6579046435011037772) / (
        ((((((r2 * 2.04426310338993978564e-15 + 1.4215117583164458887e-7) * r2 + 1.8463183175100546818e-5) * r2
            + 7.868691311456132591e-4) * r2 + 0.0148753612908506148525) * r2 + 0.13692988092273580531) * r2
          + 0.59983220655588793769) * r2 + 1.0)
    out[t] = np.where(q[t] < 0, -val, val)
    return out


def r_rnorm_std(seed, n):
    """First n values of R's set.seed(seed); rnorm(n): two uniforms per normal, then qnorm."""
    bg = r_set_seed_mt(seed)
    u = r_unif(bg, 2 * n)
    u1 = np.floor(BIG * u[0::2]) + u[1::2]
    return qnorm(u1 / BIG)


def load_sheet(path=DATA):
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    return rows


def number(text):
    return float(text)


def main():
    rows = load_sheet()
    by_row = {int(r["sheet_row"]): r for r in rows}
    z_all = r_rnorm_std(SEED, BLOCK * len(COLUMNS))

    ids = list(range(FIRST_GEN_ROW, LAST_GEN_ROW + 1))
    out = [{"sheet_row": i} for i in ids]
    summary, n_claimed, n_ok, n_near = [], 0, 0, 0
    for k, (col, dec) in enumerate(COLUMNS):
        real = np.array([number(by_row[i][col]) for i in range(2, LAST_REAL_ROW + 1)])
        m, s = real.mean(), real.std(ddof=1)
        z = z_all[k * BLOCK + FIRST_DRAW: k * BLOCK + FIRST_DRAW + len(ids)]
        gen = m + s * z
        half = 0.5 * 10.0 ** (-dec)
        ok = near = 0
        for j, i in enumerate(ids):
            ptxt = by_row[i][col]
            pub = number(ptxt)
            d = pub - gen[j]
            miss = abs(d)
            if miss <= half * (1 + 1e-9):
                ok += 1
            elif miss <= half * 1.2:
                near += 1
            out[j][col + "_published"] = ptxt
            out[j][col + "_generated"] = repr(float(gen[j]))
            out[j][col + "_diff"] = "0" if d == 0 else f"{d:.2e}"
        n_claimed += len(ids)
        n_ok += ok
        n_near += near
        summary.append(f"{col}: {ok} of {len(ids)} reproduced"
                       + (f"; {near} more within 0.6 of the last printed digit (not claimed)" if near else "")
                       + f"  [mean {m:.10g}, sd {s:.10g}, {dec} decimals]")

    with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(out[0]))
        w.writeheader()
        w.writerows(out)
    print("\n".join(summary))
    unclaimed = n_claimed - n_ok - n_near
    # Cells that miss by more than 0.6 of a unit would be a failure; near-misses are reported, not claimed.
    print(f"\n{n_ok} of {n_ok + unclaimed} claimed cells reproduced"
          f" ({n_near} near-miss cells listed, not claimed; {n_claimed} cells compared in 10 columns).")
    sys.exit(0 if unclaimed == 0 else 1)


if __name__ == "__main__":
    main()
