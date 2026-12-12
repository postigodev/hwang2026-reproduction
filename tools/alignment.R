validate_dyadic_covariates <- function(x, ids) {
  stopifnot(is.matrix(x), is.numeric(x), all(is.finite(x)), length(ids)>0,
            nrow(x)==length(ids), ncol(x)==length(ids))
  for (v in list(ids, rownames(x), colnames(x))) {
    if (!is.character(v) || anyNA(v) || any(!nzchar(trimws(v))) ||
        anyDuplicated(v) || !setequal(v,ids)) stop("Expected the same unique IDs on both axes")
  }
  invisible(TRUE)
}
check_vertex_alignment <- function(x, ids) {
  validate_dyadic_covariates(x, ids)
  identical(rownames(x), ids) && identical(colnames(x), ids)
}
align_covariates_by_id <- function(x, ids) {
  validate_dyadic_covariates(x, ids)
  x[ids,ids,drop=FALSE]
}
