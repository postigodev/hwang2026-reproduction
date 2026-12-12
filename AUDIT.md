# Audit results

[Technical report](verification/TECHNICAL_REPORT.pdf) · [Reproduce the checks](REVIEW.md) · [Overview](README.md)

## Covariate alignment

The ordered household IDs agree across support layers. Both covariate matrices contain the same ID set. Each has 12 positions in common with the support order. Of 6,006 ordered pairs, 5,874 receive different ordered IDs. Matching by ID changes 5,850 distance values and 908 kinship indicators across those pairs. Different pairs can have equal values.

For the 546 observed layer ties, distance totals change from 55,628.83 to 30,189.12 and kinship totals from 114 to 506. The remaining 21 model statistics and 27 observed motif counts stay fixed. [Layer totals](audit/evidence/alignment-statistics.csv) · [Pair totals](audit/evidence/dyad-summary.csv) · [Observed counts](observed.json)

## Fitted sensitivity analysis

[Per-fit estimates](audit/evidence/all-estimates.csv) · [Stability](audit/evidence/stability.csv) · [Contrasts](audit/evidence/factorial.csv) · [Archive comparison](audit/evidence/archive-check.csv)

M0 uses positional covariates. M1 changes distance, M2 changes kinship and M3 changes both. Within each seed, D_at_K0 is M1 minus M0 and D_at_K1 is M3 minus M2. K_at_D0 is M2 minus M0 and K_at_D1 is M3 minus M1. The interaction is M3 − M2 − M1 + M0. Contrasts are on the coefficient scale. All 46 M0/M3 coefficients at seed 890716 match the earlier numerical archive at its stored precision.

All twelve fits reached two unit steps under Hummel stopping. Among 276 term–fit rows, 146 triggered a screen. Low effective sample size (ESS) alone accounts for 99. Seventeen of the 22 scaled-gradient warnings came from M3 at seed 735191. No separation was detected in the aligned conditional pseudolikelihood design. Existence and global stability of the likelihood optimum remain open.

[Term-level warnings](audit/evidence/review-est.csv) · [Overlapping triggers](audit/evidence/review-overlap.csv) · [Separation screen](verification/results/separation-screen.csv) · [Trace plots](verification/estimation-traces.pdf)

Two earlier post-fit chains for the aligned model gave mean kinship statistics of 507.545 and 504.086 against an observed 506. Agreement on this mean provides a local check. [Model statistics](audit/evidence/aligned/model-statistics.csv)

## Simulation initialization

**Correction to the earlier validation record.** The first factorial simulation script omitted the basis argument. In the tested version, simulate.ergm uses fit$newnetwork when available. All twelve fits had such a network. It differed from the observed adjacency in 709–1,131 cells. Replicates within a fit shared that starting state. The later experiment passed each starting network explicitly. This correction concerns our runs. The authors’ original starting state is unknown.

## Monte Carlo comparisons

Three experiments answer different questions. The probability ranges below are empirical ranges across runs, not confidence intervals.

1. **Historical comparison.** Each series used 1,000 draws per run. The earlier default-control fit differs from the matched Hummel fits. Financial reciprocity among salaried households used inclusive tails. A run with one tie and no larger draw gave 0.002. Another with 21 ties and 52 larger draws gave 0.146. Seeds, spacing and burn-in changed together between blocks.

| Fit | First block | Wider spacing |
|---|---:|---:|
| Default positional, 6 then 4 runs | 0.002-0.260 | 0.136-0.274 |
| M0 Hummel, 4 per block | 0.094-0.466 | 0.126-0.180 |
| M3 Hummel, 4 per block | 0.266-0.368 | 0.330-0.362 |

[Historical chain counts](audit/evidence/chain-statistics.csv) · [Paired comparison](audit/evidence/paired-simulation-comparison.csv) · [Summary](audit/evidence/replicate-summary.csv)

2. **Factorial windows.** Two trajectories per fit gave 24 trajectories with 1,117 draws each. Among 648 primary estimates, 525 triggered at least one precision warning. In the earlier four wide M3 runs, all three highlighted cross-layer probabilities exceeded .05. In the factorial primary windows, two of six M3 material-to-labor estimates were .046875 and .0234375. All six approximate intervals crossed .05. The runs differ in length and seeds. The two observations must be interpreted together.

[All windows](audit/evidence/motif-windows.csv) · [Paired changes](audit/evidence/controlled-comparisons.csv) · [Alert ledger](audit/evidence/review-mc.csv) · [27 panels](audit/evidence/motif-contrasts.csv)

3. **Dispersed starts.** Four trajectories per model used the 890716 coefficients. M0 and M3 exceeded the split R-hat screen for 17 and 2 model statistics, respectively. The selected tail passed numerical precision thresholds in only 4 of 108 model–panel combinations. M3 material-to-labor strict and inclusive probabilities were .0684 and .1128. The published .062 for financial reciprocity remains unexplained.

[Start checks](audit/evidence/review-starts.csv) · [Mixing](audit/evidence/review-mixing.csv) · [Last half](audit/evidence/review-late.csv) · [Indicator uncertainty](audit/evidence/review-indicators.csv) · [Both rules](audit/evidence/review-tails.csv) · [Cost](audit/evidence/review-cost.csv)

## Figures

The figures preserve the original matched comparison. M1 and M2 appear in the report and factorial tables. Figure intervals are fit-specific normal Wald intervals. The simulation figure uses the earlier matched fits and inclusive within-layer tails. [Plot source](audit/plot.py)

| Subject | PNG | Vector | Print |
|---|---|---|---|
| Observed assignments | [PNG](figures/alignment.png) | [SVG](figures/alignment.svg) | [PDF](figures/alignment.pdf) |
| M0 and M3 odds ratios | [PNG](figures/covariates.png) | [SVG](figures/covariates.svg) | [PDF](figures/covariates.pdf) |
| All 23 log coefficients | [PNG](figures/full-model.png) | [SVG](figures/full-model.svg) | [PDF](figures/full-model.pdf) |
| Historical reciprocity simulations | [PNG](figures/reciprocity.png) | [SVG](figures/reciprocity.svg) | [PDF](figures/reciprocity.pdf) |

## Failures and provenance

The original script failed at a labor attribute lookup. The [patch generator](workflow/make_patches.py) replaces three unavailable names and redirects reads to verified local files. A package metadata lookup failed in preflight. The replacement read installed DESCRIPTION files. M0 and M1 at seed 735191 were interrupted at iterations 6 and 4, then restarted with unchanged settings. A later optional method inspection failed after recording the initial network differences. The four-draw smoke test was excluded. R reported package build and igraph deprecation warnings and used lpSolveAPI when Rglpk was unavailable.

The [run ledger](audit/evidence/run-ledger.csv) retains these outcomes. The [earlier fit](audit/evidence/fit-diagnostics.csv) and [estimation-chain](audit/evidence/estimation-chain-diagnostics.csv) tables retain the original matched comparison. Full logs, source records and model objects remain private.
