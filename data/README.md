# data/README.md

Description of the dataset the agent may use. Read this before touching any file.

## File

`data/raw/sentiment_monthly.csv` — one row per month, **302 rows, 17 columns**, November 1998 to December 2023, no empty cells (but see the May 2003 note below). Never edit this file; write all derived data to `data/derived/`.

## What the data is about

Monthly U.S. data. It links how optimistic different groups of households are about the economy (University of Michigan Survey of Consumers) to the return on the U.S. stock market, together with standard asset-pricing factors and macroeconomic series. All series are aggregates (one number per month); there is no personal data.

## Columns

| Column | Meaning | Units | Source |
|---|---|---|---|
| `dateofsurvey` | First day of the survey month (`YYYY-MM-01`). One row per month, no gaps. | date | University of Michigan |
| `sentiment_bottomthird` | Consumer sentiment of stockholders in the bottom third by value of household stock holdings | index points | University of Michigan Survey of Consumers |
| `sentiment_middlethird` | Same, middle third of stockholders | index points | same |
| `sentiment_topthird` | Same, top third of stockholders (wealthiest) | index points | same |
| `sentiment_nostock` | Consumer sentiment of households that own no stocks | index points | same |
| `rmrf` | Market excess return (value-weighted U.S. market return minus the risk-free rate) in the same calendar month | **percent** per month | Kenneth French Data Library |
| `smb` | Size factor (small minus big) | percent per month | Kenneth French Data Library |
| `hml` | Value factor (high minus low book-to-market) | percent per month | Kenneth French Data Library |
| `umd` | Momentum factor (up minus down) | percent per month | Kenneth French Data Library (separate momentum file) |
| `rf` | One-month risk-free rate | percent per month | Kenneth French Data Library |
| `sent` | Baker-Wurgler investor sentiment index | standardised index (standardised by its authors over their full sample, which starts before 1998; mean in this file about 0.09) | Jeffrey Wurgler, NYU Stern |
| `sent_o` | Baker-Wurgler sentiment index orthogonalised to macroeconomic conditions (industrial production, consumer durables, nondurables and services, employment, NBER recessions), i.e. the part of sentiment not explained by the business cycle | standardised index | Jeffrey Wurgler, NYU Stern |
| `indprod` | Industrial production index | index | FRED, series INDPRO |
| `consdur` | Personal consumption expenditure on durable goods | billions of dollars, seasonally adjusted annual rate | FRED, series PCEDG |
| `consnon` | Personal consumption expenditure on nondurable goods | billions of dollars, seasonally adjusted annual rate | FRED, series PCEND |
| `consserv` | Personal consumption expenditure on services | billions of dollars, seasonally adjusted annual rate | FRED, series PCES |
| `recession` | 1 if the month is an NBER-dated U.S. recession month, else 0 | 0/1 | FRED, series USREC |

## Things to know

- **Units differ across columns.** The factor columns (`rmrf`, `smb`, `hml`, `umd`, `rf`) are in percent, i.e. 1.5 means 1.5%. The sentiment columns are index points, and `sent` / `sent_o` are standardised indices. Coefficients are only comparable once you account for this.
- **`sent` and `sent_o` end in December 2023**, which is why the sample ends there.
- **The series are not stationary by construction.** `indprod`, `consdur`, `consnon` and `consserv` trend upward over the sample (levels, not growth rates).
- **No derived variables are in the file.** Differences between groups (for example top-third minus non-owner sentiment), residuals from regressions, lags and returns on portfolios are not provided; build them yourself and record how.
- 31 of the 302 months are recession months (`recession` = 1).
- **May 2003 (2003-05-01) sentiment is interpolated.** The four sentiment columns were missing for May 2003 in the Michigan source and were filled during the thesis with the mean of April and June 2003. These four values are not survey observations and carry floating-point noise (e.g. 85.19999999999999).
- **`sent_o` equals `sent` exactly in October 2017** (-0.208735). This was not checked against the Wurgler source file and may be a copy error. The value is kept as is.
- When the file was exported, `indprod`, `consdur`, `consnon`, `consserv` were rounded to at most four decimals and `sent`, `sent_o` to six decimals. Most sentiment and consumption values have one decimal. Apart from the May 2003 interpolation, no other cleaning was done.
- `rf` is 0.0 in many months from December 2008 on; in those months `rmrf` equals the raw market return.
