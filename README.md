# Reproducing data in "Multivariate analysis of determinants and development of a predictive algorithm for successful labor induction in nulliparous women" with a random number generator

**Summary**

- Ten numeric columns of the paper's Supplementary Material 1 (Sheet1, sheet rows 161-1001, 841 rows each: 8,410 cells) are reproduced by R's seeded normal generator, `set.seed(123)` followed by `rnorm()`. 8,364 of the 8,410 cells equal the generated value at the printed precision; the other 46 miss it by 0.50-0.56 of the last printed digit and are not counted as reproduced.
- The recipe is one seed, drawn once, in column order: each column takes the next 1,000 normal draws, scaled with the mean and standard deviation of the same column in the sheet's first 159 data rows (rows 2-160), and draws 1 to 841 of the block fill rows 161-1001.
- The paper presents these data as measurements of a retrospective cohort of 1,000 women. It does not say anywhere that values were simulated or generated; its Data availability statement says the data are available "on reasonable request".
- Other things about the sheet: its outcome column (899 / 101) does not match the paper's 715 / 285 groups, the generated rows hold values the first 159 rows do not (for example negative strain ratios and a cervical length of 0.29 cm), and a logistic model fitted on the sheet gives an AUC of 0.53, against 0.79 in the paper.

## Paper

Neifang Wei, Zhiyun Wang. "Multivariate analysis of determinants and development of a predictive algorithm for successful labor induction in nulliparous women". *BMC Pregnancy and Childbirth* 2025, 25:1207.
DOI: [10.1186/s12884-025-08315-3](https://doi.org/10.1186/s12884-025-08315-3). Europe PMC: [PMC12619178](https://europepmc.org/article/PMC/PMC12619178).

## Table or Dataset

The values are in the paper's only supplementary file, `12884_2025_8315_MOESM1_ESM.xlsx` ("Supplementary Material 1"; the paper gives it no caption or description), one sheet of 1,000 data rows and 21 columns: the outcome ("Natural delivery or cesarean section"), the elastography measures (hardness ratio HR, elastic contrast index ECI, strain values IOS and EOS, their ratio), cervical length, Bishop rating, fetal weight, BMI, age and ten yes/no history columns. `BMC-Pregnancy-and-Childbirth-2025-PMC12619178-10.1186--s12884-025-08315-3-induction-elastography.csv` is a transcription of it with the sheet's own column names and a `sheet_row` column (formula cells hold their cached values).

What the paper says the data are:

- Abstract, Methods: "This retrospective cohort analysis included 1,000 term pregnant nulliparas who underwent labor induction in the Ultrasound Department of the National Traditional Chinese Medicine Hospital in Xiangxi Tujia and Miao Autonomous Prefecture between January 2017 and December 2024."
- Materials and methods, Subjects: "A retrospective cohort analysis was conducted on a total of 1000 cases of first full-term, singleton, cephalic primiparas who underwent induction of labor by oxytocin in the obstetrics department of our hospital from January 2017 to December 2024."
- Materials and methods, Image analysis: "Each pregnant woman was measured 3 times, and the average value was taken."
- Declarations, Ethics approval: "all the data collected are sourced from patients' routine clinical diagnosis and treatment records."
- Data availability: "All data that support the findings of this study are available on reasonable request from the corresponding author."

## Finding

The recipe, as the authors would probably have written it (R; the paper says R 4.1.2 was used for its statistics):

```r
set.seed(123)
cols <- c("HR", "ECI", "IOS", "EOS", "SR", "CL", "Bishop", "FetalWeight", "BMI", "Age")  # sheet columns B..K
for (col in cols) {
  m <- mean(real[[col]]); s <- sd(real[[col]])     # real = sheet rows 2-160 (159 rows), unrounded
  x <- rnorm(1000, m, s)                           # next 1000 draws of the one stream
  sheet[161:1001, col] <- round(x[2:842], digits)  # draws 1..841 (0-based) of the block
}
```

- **Columns and order.** Hardness ratio HR, Elastic Contrast Index (ECI), Strain value IOS, Cervical external strain value EOS, Strain ratio, Cervical length CL, Bishop rating, Fetal weight, BMI and Age use consecutive blocks of 1,000 draws, in the order of the sheet's columns B to K. The screen flagged nine of them; the Bishop rating block (an integer column) follows the same pattern and was found while rebuilding the program.
- **Parameters.** The location and scale of every block are the mean and sample SD (n - 1) of the same column in rows 2-160, unrounded (`checks.py`, check 2). They are not round numbers, which is why the screen's fitted values looked arbitrary. The 159 first rows are not matched by the stream (screen output in `screen/`).
- **Rounding.** Printed to 8 decimals (HR, BMI), 9 decimals (ECI, IOS, Strain ratio), 2 decimals (EOS, CL) or whole numbers (Bishop rating, Fetal weight, Age).
- **Layout.** Sheet row 161 holds draw 1 of each block and row 1001 draw 841. Draw 0 and draws 842-999 of each block appear nowhere in the sheet.
- **Derived columns.** None: in rows 161-1001 the strain ratio is its own draw and is not IOS divided by EOS.
- **Disclosure.** The paper does not say the values were simulated or generated.

Run `python replay.py` (NumPy only; it carries its own copy of R's seeding and normal generator). It prints:

```
8364 of 8364 claimed cells reproduced (46 near-miss cells listed, not claimed; 8410 cells compared in 10 columns).
```

`Rscript replay.R` prints `8364 of 8364 claimed cells reproduced in R (46 near-miss cells listed, not claimed; 8410 cells compared in 10 columns).`

## Published vs generated values

Generated values are shown as printed (rounded to the column's precision); `compare.csv` holds all 8,410 cells with the exact generator output (`<column>_published`, `<column>_generated`, `<column>_diff`). Row 164's strain ratio (0.216692931 published, 0.216692932 when rounded) is one of the 46 near-misses.

<table>
<tr><th rowspan="2">sheet row</th><th colspan="2">Hardness ratio HR</th><th colspan="2">Elastic Contrast Index (ECI)</th><th colspan="2">Strain value IOS of cervical opening</th><th colspan="2">Strain ratio of cervical internal and external opening</th><th colspan="2">Fetal weight</th><th colspan="2">Age</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>161</td><td>46.89480388</td><td>46.89480388</td><td>2.738922634</td><td>2.738922634</td><td>0.387665</td><td>0.387665000</td><td>1.274237558</td><td>1.274237558</td><td>3253</td><td>3253</td><td>27</td><td>27</td></tr>
<tr><td>162</td><td>71.78502068</td><td>71.78502068</td><td>3.798787043</td><td>3.798787043</td><td>0.306959206</td><td>0.306959206</td><td>1.282492911</td><td>1.282492911</td><td>3956</td><td>3956</td><td>27</td><td>27</td></tr>
<tr><td>163</td><td>51.07849003</td><td>51.07849003</td><td>3.680358388</td><td>3.680358388</td><td>0.4894938</td><td>0.489493800</td><td>0.509884951</td><td>0.509884951</td><td>3356</td><td>3356</td><td>26</td><td>26</td></tr>
<tr><td>164</td><td>51.89633464</td><td>51.89633464</td><td>1.173574515</td><td>1.173574515</td><td>0.381154647</td><td>0.381154647</td><td>0.216692931</td><td>0.216692932</td><td>3877</td><td>3877</td><td>37</td><td>37</td></tr>
<tr><td>165</td><td>73.96053769</td><td>73.96053769</td><td>4.896586504</td><td>4.896586504</td><td>0.299321278</td><td>0.299321278</td><td>1.888800381</td><td>1.888800381</td><td>3011</td><td>3011</td><td>26</td><td>26</td></tr>
<tr><td>1000</td><td>39.53132873</td><td>39.53132873</td><td>4.307244954</td><td>4.307244954</td><td>0.231934661</td><td>0.231934661</td><td>0.875233234</td><td>0.875233234</td><td>3282</td><td>3282</td><td>27</td><td>27</td></tr>
<tr><td>1001</td><td>87.45406711</td><td>87.45406711</td><td>2.745472623</td><td>2.745472623</td><td>0.284992439</td><td>0.284992439</td><td>1.422080267</td><td>1.422080267</td><td>2723</td><td>2723</td><td>30</td><td>30</td></tr>
</table>

## Supporting observations (`python checks.py`)

1. **The parameters come from the sheet's own first 159 rows.** Check 2 lists mean and SD of rows 2-160 next to rows 161-1001 (for example HR 50.0974 / 13.9138 in rows 2-160, and the fitted values in the replay are exactly these).
2. **Two kinds of rows.** In rows 2-160, ECI has 14 or more decimals in 51 of 159 cells (for example 3.5366666666666666); in rows 161-1001 no ECI cell has more than 9 decimals and 741 of 841 have exactly 9 (check 3). HR has at most 4 decimals in rows 2-160 and 8 in rows 161-1001.
3. **Strain ratio.** Cells F2:F160 hold the formula `=D/E` (IOS / EOS), and the cached values equal it. In rows 161-1001 the cells are typed numbers; 821 of 841 differ from IOS / EOS by more than 0.01, their correlation with IOS / EOS is 0.003, and 4 are negative (check 4).
4. **Values outside what the first rows contain.** Rows 161-1001 have 9 cervical lengths below 1.0 cm (smallest 0.29 cm; none in rows 2-160), 11 BMIs below 14 (smallest 9.47; rows 2-160 have one BMI of 2.90), and Bishop ratings from 2 to 8 (rows 2-160: 3 to 6) (check 5).
5. **Outcome column.** It is 0 in 899 rows and 1 in 101 rows, and all 101 ones are consecutive rows 901-1001. The paper reports success in 715 (71.5%) and failure in 285 (28.5%) (Results). The sheet does not say which code means what (check 6).
6. **The paper's tables do not match the sheet.** No mean ± SD in Tables 1 and 2 equals the sheet's value for all rows or for either outcome code (for example Table 2 HR 46.9 ± 13.6 and 54.1 ± 10.6, sheet 50.19 ± 13.74). Table 2 gives IOS/EOS as 0.34 ± 0.10 while the sheet's strain ratio averages 1.009. The percentages in Table 1 imply groups of about 113 and 45 women, not 715 and 285 (check 7).
7. **The model is not supported by the sheet.** A logistic regression of the outcome code on Bishop, CL, HR and ECI over all 1,000 rows gives standardised z values between -0.96 and 0.32 and an in-sample AUC of 0.53; the paper reports AUC 0.79 (95% CI 0.71-0.85) (check 11).
8. **Yes/no columns.** In rows 161-1001 these hold 0 to 7 ones each, against 48 ones for progesterone use in rows 2-160 (check 8).

## Not explained

- **46 near-miss cells**: ECI 16, Strain ratio 4 and BMI 26. Each differs from the generated value by 0.50-0.56 of the last printed digit (up to 5.6e-9 for BMI). They match if the mean and SD are changed by about 1e-11 (ECI, Strain ratio) or 1e-10 to 4e-10 (BMI) (check 10); rounding the parameters, or rounding twice, does not remove them. These are the only three columns whose first-row values are stored with 13 to 17 decimals (check 3); the cause is unknown.
- **Why draw 0 and draws 842-999 are not used**, and why the generated rows start at row 161.
- **The yes/no columns** of rows 161-1001 (cervical surgery, cerclage, smoking, progesterone, drug use, uterine development, pregnancy method) are not reproduced by seed 123: no window of its first 40,000 uniform or 20,000 normal draws separates the ones from the zeros (check 9; columns with fewer than 3 ones cannot be tested). The three constant columns (pregnancy history, birth history, premature birth history) carry no information, and the outcome column (one run of 101 ones) was not tested.
- **Rows 2-160.** No generator in the screen's index matches them (169 sequences, no hits, `screen/rows_2_160_numeric_columns.screen.json`). This repository says nothing about where they come from.
- **Tables 1-3 and the sheet** cannot be reconciled (observations 5-7); which data the paper's analysis used is not known.

## Open checks

- An earlier version of the work (thesis, preprint, conference paper) by the authors was not searched for.
- The raw data the Data availability statement offers have not been requested; they would show whether rows 161-1001 exist outside the spreadsheet.
- The cause of the 46 near-misses could be settled with the authors' original code or the unrounded first-row values.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-13).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.

The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

## Technical notes

- R's default `rnorm` ("Inversion") uses two 32-bit Mersenne-Twister words per normal draw, so a 1,000-draw block spans 2,000 words. The screen labels the nine flagged blocks `r_mt:normal:even`, seed 123, stream positions 1-841, 1001-1841, ..., 9001-9841 (0-based normal draws; no uniform draw precedes the first normal).
- `replay.py` rebuilds `set.seed(123)` itself (R's 69069 linear-congruential scrambling of the seed into the 624-word state), takes `random_raw` words from NumPy's MT19937, scales them by 2^-32 and inverts with Wichura's AS241 `qnorm`; its counts equal those of `replay.R`.
- The generated kit in `rngdetect_replay_kit/` replays the nine flagged blocks with the screen's fitted, rounded mean and SD, so it reports 7,346 of 7,568 cells (222 more within one unit of the last printed digit). With the exact mean and SD of rows 2-160, `replay.py` reproduces 8,364 of the 8,410 cells of the ten columns; the 46 left are the near-misses above.
- A cell counts as reproduced when |published - generated| is at most half a unit of the column's last printed digit.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | 12884_2025_8315_MOESM1_ESM.xlsx [Sheet1], column 'Hardness ratio HR' | — (R's generator) | R: `set.seed(123)`, then `rnorm(842, 50.09744968475113, 13.913809788446768)` | 1–841 | 803 of 840 |
| F1B2 | 12884_2025_8315_MOESM1_ESM.xlsx [Sheet1], column 'Elastic Contrast Index (ECI)' | — (R's generator) | R: `set.seed(123)`, then `rnorm(1842, 3.8174338993727557, 1.0370748925889015)` | 1001–1841 | 834 of 841 |
| F1B3 | 12884_2025_8315_MOESM1_ESM.xlsx [Sheet1], column 'Strain value IOS of cervical opening' | — (R's generator) | R: `set.seed(123)`, then `rnorm(2842, 0.36310289960741793, 0.10366472633705448)` | 2001–2841 | 663 of 841 |
| F1B4 | 12884_2025_8315_MOESM1_ESM.xlsx [Sheet1], column 'Strain ratio of cervical internal and external opening' | — (R's generator) | R: `set.seed(123)`, then `rnorm(4842, 1.01733678117, 0.39516315233)` | 4001–4841 | 841 of 841 |
| F1B5 | 12884_2025_8315_MOESM1_ESM.xlsx [Sheet1], column 'Fetal weight' | — (R's generator) | R: `set.seed(123)`, then `rnorm(7842, 3078.43, 461.17)` | 7001–7841 | 841 of 841 |
| F1B6 | 12884_2025_8315_MOESM1_ESM.xlsx [Sheet1], column 'BMI' | — (R's generator) | R: `set.seed(123)`, then `rnorm(8842, 21.38807966765, 3.43688517544)` | 8001–8841 | 841 of 841 |
| F1B7 | 12884_2025_8315_MOESM1_ESM.xlsx [Sheet1], column 'Cervical external strain value EOS' | — (R's generator) | R: `set.seed(123)`, then `rnorm(3842, 0.3805, 0.0982)` | 3001–3841 | 841 of 841 |
| F1B8 | 12884_2025_8315_MOESM1_ESM.xlsx [Sheet1], column 'Cervical length CL' | — (R's generator) | R: `set.seed(123)`, then `rnorm(5842, 2.57836, 0.7017)` | 5001–5841 | 841 of 841 |
| F1B9 | 12884_2025_8315_MOESM1_ESM.xlsx [Sheet1], column 'Age' | — (R's generator) | R: `set.seed(123)`, then `rnorm(9842, 28.718, 3.145)` | 9001–9841 | 841 of 841 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py` and `replay.R`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `BMC-Pregnancy-and-Childbirth-2025-PMC12619178-10.1186--s12884-025-08315-3-induction-elastography.csv` | the sheet, transcribed (1,000 rows, paper's column names, plus `sheet_row`) |
| `replay.py` | regenerates the 8,410 cells with NumPy only; writes `compare.csv`; exits non-zero on a miss |
| `replay.R` | the same recipe in base R |
| `checks.py` | the numbered checks above (needs `replay.py`; reads `sources/` for the formula count if present) |
| `compare.csv` | published, generated and difference for every compared cell |
| `screen/` | detector screen of rows 2-160 (input CSV and JSON result) |
| `requirements.txt` | `numpy` |
| `sources/` | the downloaded supplementary file; not committed |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.R`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
Rscript replay.R
cd rngdetect_replay_kit && python replay.py && Rscript replay.R
```

**Funding stated** (Funding). "This study did not receive funding from any source, commercial or otherwise."
