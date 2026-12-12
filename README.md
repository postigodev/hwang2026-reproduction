# Household ordering in a multilayer ERGM

Piero Postigo · Independent computational reproduction of [Hwang et al. (2026)](https://www.cambridge.org/core/journals/evolutionary-human-sciences/article/reciprocal-exchanges-across-multilayered-networks-show-an-emerging-patronclient-system-led-by-salaried-households/B66D749C8205793778BFA6C1AC2877B8)

[Technical report (PDF)](verification/TECHNICAL_REPORT.pdf) · [Report text](verification/TECHNICAL_REPORT.md) · [Evidence and limitations](AUDIT.md) · [Reproduction instructions](REVIEW.md)

The 27 observed reciprocity counts in Figures 3 and 4 reproduce. In the tested implementation, the fitted model reads distance and kinship by matrix position. Only 12 of 78 household positions agree with the support network in each comparison. Matching both matrix axes to household IDs changes the values assigned to many observed ties. The original fit and simulation records would establish whether the published analysis used the same ordering.

## What changed?

Of 546 directed support ties counted across three layers, 504 change distance and 394 change kinship. A tie can contribute to both counts. The check covers all 6,006 ordered pairs of distinct households and requires no model estimation.

![Changed covariate values across observed layer ties](figures/alignment.png)

[Layer totals](audit/evidence/alignment-statistics.csv) · [Independent CSV checks](audit/verify_alignment.py) · [Six-household example](examples/households.R)

## How sensitive were the refits?

Each row spans three estimation seeds. The ranges describe computational variation. The article reports a kinship odds ratio of 1.213 in supplementary Table 5.

| Model | Covariates matched by ID | Kinship odds ratio | Distance odds ratio per 100 units |
|---|---|---:|---:|
| M0 | Neither | 1.207–1.224 | 0.820–0.827 |
| M1 | Distance | 1.155–1.162 | 0.429–0.434 |
| M2 | Kinship | 41.040–42.173 | 0.880–0.893 |
| M3 | Both | 35.539–36.137 | 0.641–0.649 |

The increase in the fitted kinship coefficient followed kinship reindexing in each seed. Ten of twelve kinship estimates triggered at least one diagnostic warning. The magnitude remains conditional on estimation quality.

[All 23 terms](audit/evidence/all-estimates.csv) · [Factorial contrasts](audit/evidence/factorial.csv) · [Estimation traces](verification/estimation-traces.pdf) · [Scientific figures](AUDIT.md#figures)

## What remains unresolved?

In the dispersed-start experiment, four of 108 selected motif tails met the numerical precision targets before mixing checks. No specification passed every model-statistic screen. The simulations cannot settle the published financial reciprocity probability of 0.062 or establish whether the substantive interpretation of patronage changes.

**Initialization correction.** Earlier simulations started from the fitted object's stored network. The later validation explicitly set observed, empty, denser random and clustered starts. [Methods and corrections](AUDIT.md#simulation-initialization)

## Reuse and attribution

The [pinned author release](https://github.com/JoonHwang-psu/MatlabMultinetwork/tree/054263ef3b75eb6550019e1168788c185f00b6b8) supplies the inputs. Downloaded files, dyad-level results and fitted networks remain local. Cite the original study for the data and identify the exact revision of this [independent analysis](CITATION.cff).

OpenAI Codex generated and executed substantial parts of the R and Python implementation, conducted computational checks and statistical analyses, and drafted the documentation and technical report. [Scope of AI assistance](verification/TECHNICAL_REPORT.md#ai-assistance)
