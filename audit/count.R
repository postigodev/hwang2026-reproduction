parts <- strsplit(panels$panel, ".", fixed = TRUE)
keys <- c("cash", "material", "help")
group <- c(land = "land", sal = "salaried", stat = "status")
layer <- network::get.vertex.attribute(fit$network, ".LayerName")
id <- network::network.vertex.names(fit$network)
households <- id[layer == "cash"]
pos <- match(id, households)
marked <- lapply(group, function(attr) {
  x <- network::get.vertex.attribute(fit$network, attr)
  stopifnot(all(x == x[layer == "cash"][pos]))
  x[layer == "cash"] == 1L
})
count <- function(net) {
  stopifnot(identical(network::network.vertex.names(net), id))
  edges <- network::as.edgelist(net)
  key <- layer[edges[, 1]]
  stopifnot(all(key == layer[edges[, 2]]))
  adj <- lapply(setNames(keys, keys), function(k) {
    e <- edges[key == k, , drop = FALSE]
    m <- matrix(FALSE, length(households), length(households))
    m[cbind(pos[e[, 1]], pos[e[, 2]])] <- TRUE
    m
  })
  vapply(parts, function(p) {
    within <- p[3] == "recip"
    sum(adj[[p[1]]] & t(adj[[if (within) p[1] else p[2]]]) & marked[[if (within) p[2] else p[3]]])
  }, numeric(1))
}
