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

# Cached HGNC gene-alias map (alias/prev symbol -> canonical symbol), restricted
# to genes present in the V028 matrix. Used to resolve non-canonical gene
# designations (e.g., MTABC3 -> ABCB6) in the Q&A matcher.
.gene_alias_map_cache <- NULL
get_gene_alias_map <- function() {
  if (!is.null(.gene_alias_map_cache)) return(.gene_alias_map_cache)
  .gene_alias_map_cache <<- tryCatch({
    hf <- "data/hgnc_complete_set.txt"
    if (!file.exists(hf)) return(setNames(character(0), character(0)))
    syms <- if (exists("genes_df", inherits = TRUE)) unique(genes_df$gene_symbol) else character(0)
    h <- read.delim(hf, sep = "\t", header = TRUE,
                    stringsAsFactors = FALSE, check.names = FALSE)
    h <- h[h$symbol %in% syms, , drop = FALSE]
    add <- function(col) {
      keep <- !is.na(h[[col]]) & nzchar(h[[col]])
      parts <- strsplit(h[[col]][keep], "|", fixed = TRUE)
      lens <- lengths(parts)
      alias <- trimws(unlist(parts, use.names = FALSE))
      canon <- rep(h$symbol[keep], times = lens)
      setNames(canon, alias)
    }
    c(add("alias_symbol"), add("prev_symbol"))
  }, error = function(e) {
    message("gene alias map error: ", conditionMessage(e))
    setNames(character(0), character(0))
  })
  .gene_alias_map_cache
}

# Resolve a character vector of gene tokens: non-canonical alias/prev symbols are
# mapped to their canonical HGNC symbol; canonical tokens pass through unchanged.
resolve_gene_aliases <- function(tokens) {
  al <- get_gene_alias_map()
  if (length(al) == 0 || is.null(tokens) || length(tokens) == 0) return(tokens)
  idx <- match(toupper(tokens), toupper(names(al)))
  out <- as.character(tokens)
  hit <- !is.na(idx)
  out[hit] <- unname(al[idx[hit]])
  out
}

# Gene choices for selectize widgets (centralized). Canonical symbols use their
# own value (plain); aliases use a unique "gene:CANONICAL|ALIAS" value so they
# never collide with a canonical symbol in the value-keyed selectize store.
# Restricted to a caller-supplied gene universe (defaults to the whole V028
# compilation) so a dropdown only offers aliases whose canonical gene is present.
get_gene_alias_choices <- function(genes = NULL) {
  al <- get_gene_alias_map()
  if (length(al) == 0) return(setNames(character(0), character(0)))
  canon_set <- if (is.null(genes)) unique(genes_df$gene_symbol) else unique(as.character(genes))
  keep <- unname(al) %in% canon_set
  al <- al[keep]
  if (length(al) == 0) return(setNames(character(0), character(0)))
  setNames(paste0("gene:", unname(al), "|", names(al)), names(al))
}

# Resolve gene selection values to canonical HGNC symbols (centralized):
#   "gene:CANONICAL|ALIAS" -> CANONICAL
#   plain symbol           -> itself
resolve_gene_selection <- function(vals) {
  if (is.null(vals) || length(vals) == 0) return(vals)
  out <- as.character(vals)
  prefixed <- grepl("^gene:[^|]+\\|[^|]+$", out)
  if (any(prefixed)) {
    out[prefixed] <- sub("\\|.*$", "", sub("^gene:", "", out[prefixed]))
  }
  out
}

# Convert Markdown emphasis in ALREADY-ESCAPED text to HTML:
#   **bold** -> <strong>bold</strong>  (defensive; the prompt forbids bold)
#   *italic* -> <i>italic</i>          (gene symbols, per the prompt)
# Call this AFTER htmltools::htmlEscape() so the wrapped content stays safe.
render_llm_emphasis <- function(escaped_text) {
  if (is.null(escaped_text) || !nzchar(escaped_text)) return(escaped_text)
  txt <- gsub("\\*\\*([^*]+?)\\*\\*", "<strong>\\1</strong>", escaped_text, perl = TRUE)
  txt <- gsub("\\*([^*]+?)\\*", "<i>\\1</i>", txt, perl = TRUE)
  txt
}

# Light post-generation audit: return gene symbols that appear as plain tokens
# but are NOT wrapped in single asterisks (*gene*). Conservative flag only —
# never auto-fixes.
audit_gene_italics <- function(text) {
  if (is.null(text) || !nzchar(text)) return(character(0))
  inv <- gene_symbol_inventory()
  if (length(inv) == 0) return(character(0))
  toks <- unique(unlist(strsplit(text, "[^A-Za-z0-9-]+", perl = TRUE)))
  toks <- toks[nzchar(toks)]
  hits <- intersect(toks, inv)
  if (length(hits) == 0) return(character(0))
  hits[!vapply(hits, function(g) grepl(paste0("*", g, "*"), text, fixed = TRUE), logical(1))]
}

# Cached hash sets for fast gene-symbol lookups (built once, reused).
.gene_set_cache <- NULL
.gene_prot_set_cache <- NULL

get_gene_set <- function() {
  if (!is.null(.gene_set_cache)) return(.gene_set_cache)
  inv <- gene_symbol_inventory()
  env <- new.env(hash = TRUE, parent = emptyenv())
  for (g in inv) assign(g, TRUE, envir = env)
  .gene_set_cache <<- env
  env
}

get_gene_prot_set <- function() {
  if (!is.null(.gene_prot_set_cache)) return(.gene_prot_set_cache)
  protein_next <- c("protein", "proteins", "enzyme", "enzymes", "activity",
                    "activities", "levels", "level", "family", "families",
                    "complex", "complexes", "inflammasome", "inflammasomes",
                    "subunit", "subunits", "caspase", "caspases", "protease",
                    "proteases")
  env <- new.env(hash = TRUE, parent = emptyenv())
  for (p in protein_next) assign(p, TRUE, envir = env)
  .gene_prot_set_cache <<- env
  env
}

# Context-aware gene italicization for curated free text (entity descriptions,
# decoder). Deterministic and conservative:
#   - a bare uppercase HGNC gene symbol defaults to GENE -> wrapped in <i>
#   - overridden to plain when followed by a protein/family marker word
# Operates on plain text only; does not touch existing *...* emphasis markers.
italicize_gene_text <- function(text) {
  if (is.null(text) || !nzchar(text)) return(text)
  gene_set <- get_gene_set()
  if (is.null(gene_set)) return(text)
  prot_set <- get_gene_prot_set()

  m <- gregexpr("[A-Za-z][A-Za-z0-9-]*", text, perl = TRUE)[[1]]
  if (length(m) == 0 || m[1] == -1) return(text)
  toks <- regmatches(text, list(m))[[1]]
  mlens <- attr(m, "match.length")

  mark <- logical(length(toks))
  for (i in seq_along(toks)) {
    g <- toks[i]
    if (!exists(g, envir = gene_set, inherits = FALSE)) next
    nxt <- if (i < length(toks)) tolower(gsub("[^A-Za-z]", "", toks[i + 1])) else ""
    if (nzchar(nxt) && exists(nxt, envir = prot_set, inherits = FALSE)) next
    mark[i] <- TRUE
  }

  if (!any(mark)) return(text)
  out <- text
  idx <- which(mark)
  for (i in rev(idx)) {
    s <- m[i]
    e <- s + mlens[i] - 1
    out <- paste0(substr(out, 1, s - 1), "<i>", toks[i], "</i>",
                  substr(out, e + 1, nchar(out)))
  }
  out
}

# ─── Standardized non-canonicalized RCD designation notification ─────────────
# Single source of truth for the blue informational card. Consumes the
# authoritative nomenclature mapping (get_entity_alias_map / resolve_entity_aliases)
# via its `canonical` argument; no hardcoded synonyms. The canonical entity
# name(s) are rendered as hyperlinks that navigate to the RCD Entity Deep Dive
# page (server.R observes this top-level input and switches to the RCD Entities tab).
DEEP_DIVE_NAV_INPUT <- "navigate_deep_dive"

build_noncanonical_notification <- function(entered, canonical) {
  entered <- as.character(entered)[1]
  if (is.null(canonical) || length(canonical) == 0) canonical <- character(0)
  canonical <- unique(as.character(canonical))
  canonical <- canonical[!is.na(canonical) & nzchar(canonical)]

  canon_link <- function(c) {
    tags$a(
      href = "#",
      onclick = sprintf(
        "Shiny.setInputValue('%s', '%s', {priority:'event'}); return false;",
        DEEP_DIVE_NAV_INPUT, gsub("'", "\\'", c, fixed = TRUE)
      ),
      style = "color:#1d4ed8; text-decoration:underline; font-weight:700;",
      c
    )
  }

  if (length(canonical) == 0) {
    body <- tagList("An operational definition is available for ", tags$strong(entered), ".")
  } else if (length(canonical) == 1) {
    body <- tagList(
      "An operational definition is available for ", tags$strong(entered),
      ", which maps to the canonicalized RCD-related entity ", canon_link(canonical[[1]]), "."
    )
  } else {
    links <- lapply(canonical, canon_link)
    parts <- list()
    for (i in seq_along(links)) {
      if (i > 1) parts[[length(parts) + 1]] <- if (i == length(links)) " and " else ", "
      parts[[length(parts) + 1]] <- links[[i]]
    }
    body <- tagList(
      "An operational definition is available for ", tags$strong(entered),
      ", which maps to the canonicalized RCD-related entities ", parts, "."
    )
  }

  tags$div(
    style = "margin:6px 0; padding:12px 14px; background:#eff6ff; border:1px solid #93c5fd; border-radius:8px; color:#1d4ed8; font-size:14px;",
    tags$strong("Recognized non-canonicalized RCD designation. "),
    body
  )
}
