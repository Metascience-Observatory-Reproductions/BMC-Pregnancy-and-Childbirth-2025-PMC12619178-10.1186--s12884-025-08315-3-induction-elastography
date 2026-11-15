# Same recipe as replay.py, in base R (the paper says R 4.1.2 was used for the statistics).
# Regenerates sheet rows 161-1001 of ten columns of Supplementary Material 1 (12884_2025_8315_MOESM1_ESM.xlsx)
# from set.seed(123) and rnorm(), with each column's mean and SD taken from sheet rows 2-160 of the same column.
# Prints one line per column and a final line "N of N claimed cells reproduced ...". Exits non-zero on a miss.

data_file <- "BMC-Pregnancy-and-Childbirth-2025-PMC12619178-10.1186--s12884-025-08315-3-induction-elastography.csv"
d <- read.csv(data_file, check.names = FALSE, stringsAsFactors = FALSE, encoding = "UTF-8")
cols <- c("Hardness ratio HR", "Elastic Contrast Index (ECI)", "Strain value IOS of cervical opening",
          "Cervical external strain value EOS", "Strain ratio of cervical internal and external opening",
          "Cervical length CL", "Bishop rating", "Fetal weight", "BMI", "Age")
dec <- c(8, 9, 9, 2, 9, 2, 0, 0, 8, 0)

real <- d[d$sheet_row >= 2 & d$sheet_row <= 160, ]      # 159 rows: supply the mean and SD
gen  <- d[d$sheet_row >= 161 & d$sheet_row <= 1001, ]   # 841 rows: filled from the stream

set.seed(123)
ok <- 0; near <- 0; n <- 0
for (k in seq_along(cols)) {
  x <- rnorm(1000)                                      # block k: stream positions 1000*(k-1) .. 1000*k-1
  m <- mean(real[[cols[k]]]); s <- sd(real[[cols[k]]])
  g <- m + s * x[2:842]                                 # draws 1..841 of the block (0-based)
  pub <- gen[[cols[k]]]
  half <- 0.5 * 10^(-dec[k])
  miss <- abs(pub - g)
  hit <- miss <= half * (1 + 1e-9)
  nr <- !hit & miss <= half * 1.2
  cat(sprintf("%s: %d of %d reproduced%s\n", cols[k], sum(hit), length(hit),
              if (sum(nr) > 0) sprintf("; %d more within 0.6 of the last printed digit (not claimed)", sum(nr)) else ""))
  ok <- ok + sum(hit); near <- near + sum(nr); n <- n + length(hit)
}
unclaimed <- n - ok - near
cat(sprintf("\n%d of %d claimed cells reproduced in R (%d near-miss cells listed, not claimed; %d cells compared in 10 columns).\n",
            ok, ok + unclaimed, near, n))
quit(status = if (unclaimed == 0 && ok > 0) 0 else 1)
