source("examples/households.R")
stopifnot(!check_vertex_alignment(shuffled,ids), identical(aligned,kin),
          identical(align_covariates_by_id(aligned,ids),kin))
bad <- kin
rownames(bad)[2] <- "H1"
for (m in list(bad,unname(kin),kin[-1,],kin[,-1],kin[-1,-1])) {
  stopifnot(inherits(try(align_covariates_by_id(m,ids),silent=TRUE),"try-error"))
}
for (v in list(c(ids[-1],"H7"),c(ids[-1],NA_character_),rev(ids))) {
  if (identical(v,rev(ids))) stopifnot(!check_vertex_alignment(kin,v)) else
    stopifnot(inherits(try(check_vertex_alignment(kin,v),silent=TRUE),"try-error"))
}
