# ─── Gene symbol typography (scientific nomenclature) ──────────────────────
# Centralized, render-time-only formatting. Underlying data files are never
# modified; machine-readable exports remain plain text; search/index keys are
# never formatted.

# Wrap a vector of gene symbols in <i> for display in HTML structured fields
# (tables, labels). The caller guarantees the field IS a gene symbol, so this
# is deterministic and cannot introduce biological false positives.
italicize_gene_field <- function(symbols) {
  if (is.null(symbols) || length(symbols) == 0) return(symbols)
  out <- as.character(symbols)
  esc <- htmltools::htmlEscape(out)
  empty <- is.na(out) | !nzchar(out)
  res <- character(length(out))
  res[!empty] <- paste0("<i>", esc[!empty], "</i>")
  res
}

# Cached HGNC gene-symbol inventory (approved symbols) for the later
# context-aware and post-generation validation passes.
.gene_inventory_cache <- NULL
gene_symbol_inventory <- function() {
  if (!is.null(.gene_inventory_cache)) return(.gene_inventory_cache)
  .gene_inventory_cache <<- tryCatch({
    hf <- "data/hgnc_complete_set.txt"
    if (!file.exists(hf)) return(character(0))
    h <- read.delim(hf, sep = "\t", header = TRUE,
                    stringsAsFactors = FALSE, check.names = FALSE)
    sort(unique(trimws(h$symbol[!is.na(h$symbol) & nzchar(h$symbol)])))
  }, error = function(e) {
    message("gene inventory error: ", conditionMessage(e))
    character(0)
  })
  .gene_inventory_cache
}
