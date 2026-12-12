source("tools/alignment.R")
ids <- paste0("H",1:6)
kin <- outer(c(1,1,2,2,3,3),c(1,1,2,2,3,3),"==") * 1
diag(kin) <- 0
dimnames(kin) <- list(ids,ids)
shuffled <- kin[c(3,1,2,6,5,4),c(6,2,1,4,3,5)]
aligned <- align_covariates_by_id(shuffled,ids)
print(shuffled)
print(aligned)
cat("H1 to H2 by position:",shuffled[1,2],"by ID:",aligned[1,2],"\n")
