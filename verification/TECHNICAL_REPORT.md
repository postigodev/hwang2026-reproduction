# Household ordering in a multilayer ERGM
*An independent computational reproduction of Hwang et al. (2026)*

Piero Postigo<br>
*Knox College*<br>
https://github.com/postigodev/hwang2026-reproduction<br>
Technical Report<br>
11 December 2026

## Abstract

We examined whether the distance and kinship covariates in a released multilayer exponential-family random graph model refer to the households connected by each support tie. Independent reconstruction recovered all 27 observed reciprocity counts. In the tested implementation, matching matrix rows and columns to household identifiers changed the distance assigned to 504 of 546 directed layer ties and the kinship indicator assigned to 394. Across three estimation seeds, the conditional kinship odds ratio ranged from 1.207 to 1.224 under positional assignment and from 35.539 to 36.137 under joint alignment. The assignments can be verified directly. The numerical estimates remain sensitive to estimation and simulation diagnostics. The original execution records are needed to establish which ordering produced the published results.

## 1. Household identity and the unit of analysis

Hwang et al. (2026) analyzed networks of potential financial, material and labor support in Matlab, Bangladesh. A reciprocal exchange can be counted directly from the observed network. Assessing how unusual that count is requires a reference distribution. In the fitted model, the reference distribution depends in part on which household pairs the model treats as related or geographically close.

The released data yield 78 households after the scripted exclusion. We reconstructed each directed layer from the source lists, including the reversal of labor ties. Counts of within-layer and cross-layer reciprocity agreed with the 27 reference values for Figures 3 and 4. The three status groups overlap. A household pair can also appear in more than one layer.

## 2. Direct check of covariate assignments

All support layers shared a vertex order. The two covariate matrices contained the same set of household identifiers, yet only 12 of 78 positions in each matrix agreed with the support order. In the tested Statnet implementation, the edge covariate term consumed matrix entries by position. Matching dimensions therefore allowed an entry for one pair to contribute to another pair’s statistic.

We compared all 6,006 ordered pairs of distinct households with direct lookups in the source tables. For distance, we averaged records for the undirected pair as in the released construction. We then indexed both matrix axes by the support network’s household identifiers. All aligned values agreed with the independent lookups.

<!-- page -->

## 3. Assignment changes and fitted sensitivity

Different pairs sometimes share the same covariate value. Reordering the matrices changed 5,850 distance values and 908 kinship indicators across all ordered pairs. Table 1 restricts the comparison to observed directed ties. The two discrepancy columns overlap.

Table 1. Observed support ties with a change in assigned value.

| Layer | Directed ties | Distance changed | Kinship changed |
|---|---:|---:|---:|
| Financial | 176 | 166 | 130 |
| Material | 236 | 213 | 171 |
| Labor | 134 | 125 | 93 |
| All layers | 546 | 504 | 394 |

Across these ties, the distance statistic fell from 55,628.83 to 30,189.12 recorded units and the kinship statistic rose from 114 to 506. The other 21 observed model statistics remained unchanged. These checks precede estimation.

The original script stopped at an unavailable labor attribute in our environment. We redirected reads to the pinned files and substituted the available labor attribute names. Each refit used the same patch, 23 terms, three seeds and Hummel stopping rule (Hummel et al., 2012). Supplementary Table 5 of the article reports a kinship odds ratio of 1.213 (95% interval 1.078–1.366). M0 below is our positional refit.

Table 2. Conditional odds ratios across the three estimation seeds.

| Model and alignment | Kinship | Distance per 100 units |
|---|---:|---:|
| M0   Positional | 1.207–1.224 | 0.820–0.827 |
| M1   Distance only | 1.155–1.162 | 0.429–0.434 |
| M2   Kinship only | 41.040–42.173 | 0.880–0.893 |
| M3   Both covariates | 35.539–36.137 | 0.641–0.649 |

*Ranges show variation across seeds. They do not measure sampling uncertainty.*

Reindexing kinship increased its log coefficient by 3.526–3.540 with positional distance and by 3.426–3.443 with aligned distance. The paired difference of differences ranged from −0.113 to −0.087. The change followed kinship alignment in every seed. Distance alignment attenuated it.

At seed 890716, the M0 and M3 kinship odds ratios were 1.207 (95% Wald interval 1.071–1.361) and 35.990 (24.805–52.219). The corresponding distance odds ratios were 0.820 and 0.647. A fresh run recovered all 46 stored coefficients at CSV precision. Each interval concerns one fit. A paired contrast would require its own uncertainty analysis.

<!-- page -->

## 4. Reciprocity among salaried households

We compared six simulation trajectories per specification, two for each fitted coefficient vector. Under joint alignment, all nine salaried-household motif means increased in every paired comparison with M0. Table 3 reports the median of the six simulated means per model. The observed material reciprocity count falls above the M0 median benchmark and below the M3 benchmark.

Table 3. Observed counts and simulated means for salaried households.

| Support layers | Observed | M0 | M1 | M2 | M3 |
|---|---:|---:|---:|---:|---:|
| Financial | 27 | 18.69 | 21.30 | 20.57 | 21.87 |
| Material | 42 | 37.38 | 42.59 | 41.23 | 43.58 |
| Labor | 11 | 4.87 | 5.54 | 5.62 | 5.68 |
| Financial to material | 30 | 20.41 | 23.34 | 23.02 | 24.58 |
| Financial to labor | 20 | 12.20 | 13.74 | 13.61 | 14.12 |
| Material to financial | 27 | 20.76 | 23.35 | 22.83 | 24.21 |
| Material to labor | 25 | 15.69 | 17.67 | 17.59 | 18.06 |
| Labor to financial | 18 | 12.24 | 13.65 | 13.41 | 14.01 |
| Labor to material | 19 | 15.85 | 17.73 | 17.36 | 18.33 |

*The first three rows concern within-layer reciprocity. For cross-layer rows, the first edge starts at the salaried household and the return edge belongs to the second layer.*

The article reports a Monte Carlo probability of 0.062 for salaried financial reciprocity (p. 12). On a separate default-control positional fit, estimates spanned 0.002–0.260 over six runs and 0.136–0.274 over four wider-spaced runs. Burn-in, spacing and seeds differed between blocks. Neither range identifies the procedure behind the published value.

For material-to-labor reciprocity, four earlier wide M3 runs yielded strict-tail probabilities of 0.074–0.100. Two of the six subsequent primary windows yielded 0.046875 and 0.0234375. The other four exceeded 0.05. Approximate Monte Carlo intervals for all six spanned 0.05. These results differ in simulation length and seed. Appendix B gives a third, explicitly initialized comparison.

## 5. Scope of inference

The check establishes a discrepancy in the released construction under the tested software versions. Its consequences for the historical analysis depend on the original vertex mappings, fitted object, simulation controls and draws. The observed support ties survive reconstruction. The available evidence cannot establish that the published analysis used the same ordering or settle the interpretation of an emerging patron–client system.

<!-- page -->

## Appendix A. Estimation and simulation design

The source revision is 054263ef3b75eb6550019e1168788c185f00b6b8. The verifier checked 12 Git blobs. The clean rerun used fresh R processes with 88 installed package versions checked, including R 4.3.2, network 1.19.0, ergm 4.8.1 and ergm.multi 0.2.1.1. We reused these binaries. We did not test installation on a second platform.

### Estimation diagnostics

Seeds 890716, 920317 and 735191 formed paired blocks across M0–M3. All twelve fits reached the Hummel stopping criterion. No coefficient’s range exceeded 0.30 times its median model standard error. Of 276 term–fit combinations, 146 triggered at least one diagnostic screen. Table A1 separates overlapping warnings. The retained chains describe sampled statistics, not the trajectory of parameter estimates.

Table A1. Mutually exclusive diagnostic outcomes across twelve fits.

| Diagnostic combination | Term–fit rows |
|---|---:|
| No warning | 130 |
| Effective sample size alone | 99 |
| Geweke statistic alone | 19 |
| Scaled gradient alone | 1 |
| Effective sample size and gradient | 11 |
| Effective sample size and Geweke statistic | 6 |
| Geweke statistic and gradient | 6 |
| All three | 4 |

We used coda (Plummer et al., 2006) to estimate ESS and compute the diagnostic proposed by Geweke (1992). We flagged effective sample size (ESS) below 100, absolute Geweke z above 2 and absolute gradient divided by the sampled statistic’s standard deviation above 0.10. The gradient screen is a scale check. In M3 at seed 735191, 17 terms exceeded it. Kinship ESS was 44.6, z was 2.59 and the scaled gradient was 0.211. The aligned pseudolikelihood design had rank 23 across 18,018 layer dyads. A linear program found no separating direction at tolerance 10⁻⁷. This check cannot establish global likelihood stability.

### Correction to simulation initialization

The earlier factorial calls omitted the basis argument. In this ERGM version the default uses the fitted object’s stored newnetwork when available. All twelve objects contained one, differing from the observed adjacency in 709–1,131 cells. Earlier documentation incorrectly described observed starts. Replicates shared the stored state within each fit.

The 24 paths each supplied 1,117 draws. Four overlapping windows of 256 draws crossed burn-ins of 131,072 and 524,288 proposals with intervals of 4,096 and 16,384. The longer burn-in and wider interval defined the primary window. Of 648 primary estimates, 525 triggered a precision screen and 392 triggered multiple screens. The windows overlap and cannot be treated as independent replications.

<!-- page -->

## Appendix B. Dispersed starts and tail probabilities

For each model we fixed coefficients at seed 890716. Four independent simulation seeds started from the observed network, an empty network, a random network with triple the observed layer counts and a common complete directed cluster of 20 households in each layer. The construction preserved the layer blocks, vertices and attributes. Starts and seeds are confounded. This check does not diagnose the separate M3 fit at seed 735191.

Each trajectory provided 1,024 draws after 524,288 burn-in proposals, with 4,096 proposals between draws. We stopped after the planned 16 trajectories. The larger of the rank-normalized and folded split R-hat values was compared with 1.01 (Vehtari et al., 2021). Layer sizes ranged from 89 to 314 after burn-in. Agreement across these starts cannot rule out distant modes.

Table B1. Statistics exceeding the between-chain diagnostic threshold.

| Model | Kinship R-hat | Terms / 23 | Structure / 18 | Motifs / 27 |
|---|---:|---:|---:|---:|
| M0 | 1.0906 | 17 | 10 | 27 |
| M1 | 1.0408 | 16 | 9 | 20 |
| M2 | 1.0115 | 8 | 1 | 8 |
| M3 | 1.0097 | 2 | 2 | 13 |

*Structural checks include the three layer edge counts already represented among the model terms. The columns overlap.*

For simulated count X and observed count O, the original within-layer test includes ties in both tails. The cross-layer test uses X below O and X above O. Both double the smaller tail probability and cap the result at one. In M3 material-to-labor reciprocity, 140 of 4,096 draws exceeded 25 and 91 equaled it. The strict estimate was 0.0684 and the inclusive estimate was 0.1128.

We used the larger of the batch-means standard error (Flegal & Jones, 2010), computed from 16 batches of 64 per chain, and the standard error across chain means for each tail indicator. Only 4 of 108 selected tails met the targets of Monte Carlo standard error at most 0.005, ESS at least 400 and at least 20 hits and misses. This screen precedes assessment of mixing. The strict upper-tail error in the example was 0.00551. Doubling that error gives a local approximation that omits tail switching and fit uncertainty.

## AI assistance

OpenAI Codex wrote and ran substantial portions of the R and Python analysis, implemented the alignment checks, refits and simulation diagnostics, calculated and interpreted results, and drafted this report and repository documentation. Piero Postigo set the scope, requested the validation stages and approved the scientific framing and presentation. Scientific Agent Skills (Kassis et al., 2026) informed writing and critical appraisal. Independent methodological review remains necessary.

<!-- page -->

## Appendix C. Computational record

### Efficiency and numerical precision

The efficiency comparison used common trajectory prefixes and retained the last observation in each thinning block. It counted burn-in once per chain and kept the selected tail fixed across schedules. Table C1 gives medians over 108 model–panel combinations. ESS per million proposals describes these shared paths. It does not measure elapsed runtime or identify a generally optimal interval.

Table C1. Effective draws per million proposals, including burn-in.

| Base draws | Interval | Retained per chain | Tail ESS | Count ESS |
|---|---:|---:|---:|---:|
| 512 | 4,096 | 512 | 18.56 | 10.91 |
| 512 | 8,192 | 256 | 17.48 | 10.52 |
| 512 | 16,384 | 128 | 14.63 | 9.99 |
| 1,024 | 4,096 | 1,024 | 17.87 | 10.40 |
| 1,024 | 8,192 | 512 | 18.01 | 9.67 |
| 1,024 | 16,384 | 256 | 16.74 | 9.95 |

### Run history and materials

The initial package metadata check failed and was repeated using installed package descriptions. Two estimation jobs at seed 735191 stopped during a session interruption. M0 and M1 were restarted from the beginning with identical controls. R reported package build and deprecation warnings and used lpSolveAPI when Rglpk was unavailable. A supplementary method inspection stopped after recording the default starting states. The four-draw software test contributed no production draws.

The repository includes the run ledger, aggregate draws, coefficient and diagnostic tables, plots and code. The reviewer guide distinguishes deterministic checks from numerical replay and computationally expensive refitting. Source files can be obtained directly from the pinned author release. Household records, fitted networks and pair-level outputs remain local.

### Questions for methodological review

Which original records would identify the vertex mapping used at estimation? Would independent estimating-equation checks clarify the gradient warnings for M3 at seed 735191? How could additional starting states distinguish slow exploration from separated modes? How should discrete ties, fitted-parameter uncertainty and dependence across panels affect interpretation of the 27 comparisons?

<!-- page -->

## References

Flegal, J. M., & Jones, G. L. (2010). Batch means and spectral variance estimators in Markov chain Monte Carlo. *The Annals of Statistics, 38*(2), 1034–1070. https://doi.org/10.1214/09-AOS735

Geweke, J. (1992). Evaluating the accuracy of sampling-based approaches to the calculation of posterior moments. In J. M. Bernardo, J. O. Berger, A. P. Dawid, & A. F. M. Smith (Eds.), *Bayesian statistics 4: Proceedings of the Fourth Valencia International Meeting* (pp. 169–193). Oxford University Press. https://doi.org/10.1093/oso/9780198522669.003.0010

Hummel, R. M., Hunter, D. R., & Handcock, M. S. (2012). Improving simulation-based algorithms for fitting ERGMs. *Journal of Computational and Graphical Statistics, 21*(4), 920–939. https://doi.org/10.1080/10618600.2012.679224

Hwang, J., MacLaren, N. G., Nolin, D., Cully, S., Alam, N., & Shenk, M. K. (2026). Reciprocal exchanges across multilayered networks show an emerging patron–client system led by salaried households. *Evolutionary Human Sciences, 8*, Article e29. https://doi.org/10.1017/ehs.2026.10061

Kassis, T., Agarwal, V., He, Y., Patel, D., & Brueckner, A. M. (2026). *Scientific agent skills: A library of procedural knowledge for research agents* [Preprint]. arXiv. https://doi.org/10.48550/arXiv.2609.00065

Plummer, M., Best, N., Cowles, K., & Vines, K. (2006). CODA: Convergence diagnosis and output analysis for MCMC. *R News, 6*(1), 7–11. https://cran.r-project.org/doc/Rnews/Rnews_2006-1.pdf

Vehtari, A., Gelman, A., Simpson, D., Carpenter, B., & Bürkner, P.-C. (2021). Rank-normalization, folding, and localization: An improved R-hat for assessing convergence of MCMC. *Bayesian Analysis, 16*(2), 667–718. https://doi.org/10.1214/20-BA1221
