# Reviewer guide

Start with the [report](verification/TECHNICAL_REPORT.pdf) and [audit](AUDIT.md). Sections 1-3 cover household assignment and refits. Sections 4-5 discuss salaried households. Appendices A-C document diagnostics, initialization, precision and questions for review.

Run commands from the repository root. The first three modes do not estimate models or simulate networks.

| Question | Command | Inputs |
|---|---|---|
| Do the observed counts and assignments reproduce? | `python reproduce.py quick` | Pinned author files and R |
| Do the statistical summaries follow from the archived series? | `python reproduce.py evidence` | Python and bundled aggregates only |
| Do M0-M3 change only the intended statistics? | `python reproduce.py design` | Quick checks and recorded R versions |

## Environment

For numerical replay use Python 3.14 and `python -m pip install -r requirements.txt`. The [plot script](audit/plot.py) also requires Arial or Liberation Sans. Run Python without optimization so assertions are active.

For source checks use R 4.3.2 with the [recorded package versions](evidence/patched-r43/packages.csv). Place Rscript on PATH or set RSCRIPT to its absolute path. With a matching library already installed, point R_LIBS_USER to it. To attempt restoration on Windows in an empty library, use PowerShell with R 4.3.2 on PATH.

```powershell
$env:R_LIBS_USER = Join-Path $PWD '.runtime/review-library-r43'
Remove-Item Env:LC_ALL,Env:LC_CTYPE -ErrorAction SilentlyContinue
Rscript --vanilla workflow/environment.R --restore-windows
```

Restoration depends on the continued availability of the archived Windows binaries. The [design check](audit/fit.R) stops on version differences. The separate [later R environment](evidence/patched/packages.csv) documents an earlier comparison.

## Verify the observed motifs

The [input verifier](workflow/verify_upstream.py) retrieves missing or mismatched files into upstream/ and checks all 12 Git blob IDs against the [manifest](upstream-tree.txt). Keep local edits elsewhere. The [counter](reproduce_motifs.py) reads the exclusion from the released script and reverses labor ties. Quick mode compares the resulting counts with [observed.json](observed.json). Panel names use cash, material and help for financial, material and labor support.

## Verify the covariate assignments

The [synthetic test](tests/alignment.R) checks reordered, missing and duplicate labels. The [R check](verification/test_alignment.R) evaluates the released construction and contrasts positional and ID-based statistics. The [Python check](audit/verify_alignment.py) independently looks up each ordered pair. Expect 6,006 pairs and [these aggregate discrepancies](audit/evidence/dyad-summary.csv). Keep upstream/, patched/ and runs/ private. Local outputs can contain household identifiers.

Design mode applies the [labor and input patches](workflow/make_patches.py), evaluates all four formulas and checks 23 statistics and 27 counts before exiting. Inspect the four logs under the printed runs/validation-* path.

## Replay the aggregate evidence

Evidence mode extracts [series.zip](audit/evidence/series.zip) temporarily and compares regenerated CSV cells with archived values using relative tolerance 1e-9 and absolute tolerance 1e-10 for numerical differences. It then regenerates the figures and report in place. It cannot reconstruct the fitted objects or independently validate historical logs.

- M folders hold term summaries for each model and seed. Match the index j in [estimates](audit/evidence/all-estimates.csv) to the [trace panels](verification/estimation-traces.pdf). The line over each sampled statistic is a 100-draw moving average.
- S folders hold the 24 factorial paths. The [window results](audit/evidence/motif-windows.csv) record less, ties and greater counts. Within-layer tests include ties. Cross-layer tests exclude them. See the [initialization correction](AUDIT.md#simulation-initialization).
- V folders hold 16 explicit-start paths at fixed coefficients. Match model-statistic columns to the term index and motifs to the [panel key](audit/evidence/panels.csv). Compare [strict and inclusive tails](audit/evidence/review-tails.csv), [indicator errors](audit/evidence/review-indicators.csv) and [efficiency](audit/evidence/review-efficiency.csv) separately.

The [warning combinations](audit/evidence/review-overlap.csv) count each row once. Of 525 flagged primary windows, 277 failed only the two ESS checks. The [screening code](audit/reasons.py) flags count or selected-tail ESS below 100, fewer than ten tail hits, an interval containing .05 or undefined diagnostics. These screens differ from the later precision targets in Appendix B. A warning alone does not establish nonconvergence.

## Optional full refit

Only run `python reproduce.py full` to request a costly fresh analysis. It performs 12 fits across three seeds, 24 factorial paths and 16 explicit-start paths, followed by diagnostics and summaries. Each invocation uses a new local directory and stops on a failed subprocess. Preserve that directory to investigate failures. The [ledger](audit/evidence/run-ledger.csv) and earlier 1,000-draw comparisons in the [audit](AUDIT.md#monte-carlo-comparisons) are historical records. This command does not recreate those separate pilot runs.

## Report production

[Markdown source](verification/TECHNICAL_REPORT.md) and [PDF renderer](verification/render_report.py) use a single-column layout adapted from John Hammersley's [Basic Academic Journal Article Template](https://www.overleaf.com/latex/templates/basic-academic-journal-article-template/hqyvzjmktytm) and the table conventions of [booktabs](https://ctan.org/pkg/booktabs). The renderer uses ReportLab and requires no TeX installation. See the [AI assistance disclosure](verification/TECHNICAL_REPORT.md#ai-assistance) and [citation information](CITATION.cff).
