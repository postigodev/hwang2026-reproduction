args <- commandArgs(TRUE)
stopifnot(length(args) == 1L)
out <- args[1]
dir.create(out, recursive = TRUE, showWarnings = FALSE)
suppressPackageStartupMessages(library(ergm.multi))
fit <- readRDS("M3_890716/fit.rds")
term <- grep("edgecov.kinship_by_id", names(coef(fit)), value = TRUE, fixed = TRUE)
ci <- confint(fit)[term, ]
chain <- fit$sample[[1L]]
diagnostics <- data.frame(coefficient = unname(coef(fit)[term]),
                          se = sqrt(vcov(fit)[term, term]), lower = ci[1], upper = ci[2],
                          or = exp(coef(fit)[term]), or_lower = exp(ci[1]), or_upper = exp(ci[2]),
                          failure = fit$failure, iterations = fit$iterations,
                          step_lengths = paste(signif(fit$steplen.hist, 6), collapse = ","),
                          draws = nrow(chain), kinship_ess = unname(coda::effectiveSize(chain)[term]),
                          kinship_geweke_z = unname(coda::geweke.diag(chain)$z[term]))
write.csv(diagnostics, file.path(out, "kinship-fit.csv"), row.names = FALSE)

# A separating direction has all signed margins >= 0 and at least one > 0.
# Box bounds on the positive/negative parts fix scale while allowing either sign.
m <- ergm::ergmMPLE(fit$formula, output = "matrix")
keep <- m$weights > 0
w <- m$weights[keep]
x <- m$predictor[keep, , drop = FALSE]
y <- m$response[keep]
stopifnot(sum(w) == 3 * 78 * 77, all(y %in% 0:1), ncol(x) == 23L)
scale <- apply(abs(x), 2, max)
signed <- sweep(x, 2L, ifelse(scale == 0, 1, scale), "/") * (2*y - 1)
z <- cbind(signed, -signed)
lp <- lpSolveAPI::make.lp(nrow(z), ncol(z))
for (j in seq_len(ncol(z))) lpSolveAPI::set.column(lp, j, z[, j])
lpSolveAPI::set.constr.type(lp, rep(">=", nrow(z)))
lpSolveAPI::set.bounds(lp, upper = rep(1, ncol(z)))
lpSolveAPI::set.objfn(lp, colMeans(z))
invisible(lpSolveAPI::lp.control(lp, sense = "max"))
status <- solve(lp)
stopifnot(status == 0L)
certificate <- lpSolveAPI::get.variables(lp)
margins <- drop(z %*% certificate)
separation <- data.frame(rows = nrow(x), represented_layer_dyads = sum(w),
                         rank = qr(x)$rank, columns = ncol(x), lp_status = status,
                         max_average_signed_margin = lpSolveAPI::get.objective(lp),
                         min_margin_at_solution = min(margins),
                         tolerance = 1e-7)
write.csv(separation, file.path(out, "separation-screen.csv"), row.names = FALSE)
dyads <- read.csv("M3_890716/dyad-assignments.csv")
overlap <- data.frame(kinship = 0:1)
overlap$layer_dyads <- vapply(overlap$kinship, function(k) 3L * sum(dyads$kinship_aligned == k), numeric(1))
overlap$ties <- vapply(overlap$kinship, function(k) {
  sum(as.matrix(dyads[dyads$kinship_aligned == k, c("cash", "material", "help")]))
}, numeric(1))
overlap$non_ties <- overlap$layer_dyads - overlap$ties
stopifnot(sum(overlap$layer_dyads) == sum(w), sum(overlap$ties) == sum(w*y))
write.csv(overlap, file.path(out, "kinship-overlap.csv"), row.names = FALSE)
