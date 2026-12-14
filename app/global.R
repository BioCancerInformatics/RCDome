# ─── Global: bibliotecas, dados, source ──────────────────────────────────────
library(shiny)
library(readxl)
library(dplyr)
library(DT)
library(httr)
library(jsonlite)
library(visNetwork)
library(shinycssloaders)
library(shinyjs)
library(blastula)
library(tidyr)
library(plotly)

# Garante que .Renviron do projeto seja lido (mesmo sem restart da sessão)
if (file.exists(".Renviron")) readRenviron(".Renviron")
if (!nzchar(Sys.getenv("DEEPSEEK_API_KEY"))) {
  warning("DEEPSEEK_API_KEY não configurada. As funcionalidades de IA (Digital Molecular Board, Elicit, Consensus) ficam indisponíveis. O restante do aplicativo funciona normalmente.")
}

# ─── Anonymous AI usage meter (passive logging; never blocks) ────────────────
# Best-effort append-only log of paid DeepSeek calls. Records module, session
# token, status, and token counts with an estimated USD cost. No identity, no
# question content. Used for budget tuning and the bot audit after publication.
log_ai_usage <- function(module, session_token, status,
                         prompt_tokens = NA, completion_tokens = NA) {
  try({
    pt <- if (is.na(prompt_tokens)) 0 else as.numeric(prompt_tokens)
    ct <- if (is.na(completion_tokens)) 0 else as.numeric(completion_tokens)
    est_usd <- round(pt / 1e6 * 0.27 + ct / 1e6 * 1.10, 6)
    d <- data.frame(
      ts           = format(Sys.time(), "%Y-%m-%d %H:%M:%S"),
      module       = module,
      session      = session_token,
      status       = status,
      prompt_tokens     = pt,
      completion_tokens = ct,
      est_cost_usd = est_usd,
      stringsAsFactors = FALSE
    )
    f <- "data/ai_usage_log.tsv"
    write.table(d, f, sep = "\t", row.names = FALSE,
                col.names = !file.exists(f), append = TRUE, quote = FALSE)
  }, silent = TRUE)
  invisible(NULL)
}

# ─── Anonymous device log (one record per session) ──────────────────────────
log_device <- function(session_token, device) {
  try({
    d <- data.frame(ts = format(Sys.time(), "%Y-%m-%d %H:%M:%S"),
                    session = session_token,
                    device  = device,
                    stringsAsFactors = FALSE)
    f <- "data/device_log.tsv"
    write.table(d, f, sep = "\t", row.names = FALSE,
                col.names = !file.exists(f), append = TRUE, quote = FALSE)
  }, silent = TRUE)
  invisible(NULL)
}

# Ensure data directories exist

# Serve RCD module static files (match reference app paths)
addResourcePath("rcd_logos", "data/RCD modulo/logo RCDs/thumbs")
addResourcePath("rcd_figs",  "data/RCD modulo/figuras RCDs")
addResourcePath("rcd_videos", "data/RCD modulo/videos")
addResourcePath("rcd_mod",   "data/RCD modulo")
addResourcePath("devs", "data/about/Desenvolvedores")
addResourcePath("see_also", "data/about/see also")

# Source helpers and API wrappers (non-reactive)
source("R/utils.R")
source("R/pathways.R")     # get_pathways_for_gene() — from the matrix
source("R/rcd_modal.R")    # show_rcd_modal — shared RCD pop-up
source("R/disc_html_build.R") # build_disc_html() — Discrepancy Radar pre-render
source("R/validate_data_files.R")
source("nomenclature.R")   # gene-symbol typography (render-time only)

# Pre-flight data validation — fail fast if any bundled asset is missing/invalid.
# Proactive: the error is caught + fixed at startup/build time, never shown to the user.
v <- validate_data_files()
if (!v$ok) {
  stop(paste("RCDome data validation failed:
", paste0("- ", v$issues, collapse = "
")))
}

# Source Shiny modules
source("modules/mod_gene_catalog.R")
source("modules/mod_discrepancy.R")
source("modules/mod_timeline.R")
source("modules/mod_tour.R")
source("modules/mod_network.R")
source("modules/mod_rcd_grid.R")
source("modules/mod_rcd_entities.R")
source("modules/mod_od.R")
source("modules/mod_od_compare.R")
source("modules/mod_board_qa.R")
source("modules/mod_board.R")
source("modules/mod_downloads.R")

# Load gene reference data (from omic directory) — with RDS cache
# Fingerprint v2: sourced from the V028 matrix (the truth).
v24_file <- "data/unified_gene_rcd_matrix_V028.rds"
v24_mtime <- file.info(v24_file)$mtime
fingerprint_cache_file <- "data/fingerprint_cache.rds"
fingerprint_cache_version <- 7L
expected_canonical_pathways <- 53L

# ── Gene table (V028 matrix — the truth) ─────────────────────────────────────
message("Loading genes from V028 matrix...")
# Evidence Trail reactive values are now created PER-SESSION in server.R
# (fixes the cross-session leak — see INVESTIGATION_evidence_trail_autoopen_2026-10-26.md)

genes_df <- tryCatch({
  df <- readRDS(v24_file)
  df$name                   <- as.character(df$gene_symbol)
  df$Pathway_Categorization <- trimws(as.character(df$rcd_form_canonical))
  df$rcd_form_original      <- trimws(as.character(df$rcd_form))
  df$description            <- NA_character_
  df$otheraliases           <- NA_character_
  df
}, error = function(e) {
  warning("Could not load V028 matrix: ", conditionMessage(e))
  data.frame(
    name = character(0), Pathway_Categorization = character(0),
    rcd_form_original = character(0), stringsAsFactors = FALSE
  )
})

# ── Discrepancy Radar precomputed frames ────────────────────────────────────────
# Pre-loaded at startup (same lazy-load pattern as genes_df) so the radar opens
# as fast as the Gene Catalog, with no per-module RDS read. The module still
# falls back to the on-disk RDS if these globals are absent.
disc_df_global <- tryCatch(readRDS("data/adjudication/disc_df.rds"), error = function(e) data.frame())
disc_html_global <- tryCatch(readRDS("data/adjudication/disc_html.rds"), error = function(e) data.frame())

# ── RCDome Decoder (53 operational definitions — the curation truth) ─────────
decoder_file <- "data/RCDome_Decoder_53.csv"
decoder_df <- tryCatch({
  read.csv(decoder_file, stringsAsFactors = FALSE, check.names = FALSE)
}, error = function(e) {
  warning("Could not load RCDome Decoder: ", conditionMessage(e))
  data.frame(rcd_form = character(0), stringsAsFactors = FALSE)
})
message("Decoder loaded: ", nrow(decoder_df), " entities, ", ncol(decoder_df), " fields.")

# ── Derived summary counts (single source of truth: the matrix, unique pairs) ──
# Fixes H23/H24/H25/H48: no hard-coded counters in the UI.
rcd_counts <- tryCatch({
  g <- genes_df
  uniq <- !duplicated(paste(g$gene_symbol, g$rcd_form_canonical))
  g <- g[uniq, , drop = FALSE]
  list(
    n_genes = length(unique(g$gene_symbol)),
    n_pairs = nrow(g),
    mech_yes = sum(g$cot_mechanistic == "YES", na.rm = TRUE),
    role_exec = sum(g$cot_role == "EXECUTOR", na.rm = TRUE),
    role_reg = sum(g$cot_role == "REGULATOR", na.rm = TRUE),
    ef_mech = sum(g$final_mechanistic_v22 == "YES", na.rm = TRUE),
    ef_exec = sum(g$final_role_v22 == "EXECUTOR", na.rm = TRUE),
    ef_reg = sum(g$final_role_v22 == "REGULATOR", na.rm = TRUE),
    compiled_exec = sum(g$rcd_gene_type == "EXECUTOR", na.rm = TRUE),
    compiled_reg = sum(g$rcd_gene_type == "REGULATOR", na.rm = TRUE)
  )
}, error = function(e) list(n_genes = 0, n_pairs = 0, mech_yes = 0, role_exec = 0, role_reg = 0, ef_mech = 0, ef_exec = 0, ef_reg = 0, compiled_exec = 0, compiled_reg = 0))

# ─── Global search index (gene symbols + aliases + entity forms) ─────────────
# Lazy-loaded (reads the 16.9 MB HGNC table on first use). Every term resolves
# to a canonical target: "gene:SYMBOL" or "entity:CANONICAL". Derived from the
# V028 matrix + HGNC only — no hand-authored mappings.
.search_choices_cache <- NULL
get_search_choices <- function() {
  if (!is.null(.search_choices_cache)) return(.search_choices_cache)
  .search_choices_cache <<- tryCatch({
    cache_file <- "data/search_choices.rds"
    if (file.exists(cache_file)) {
      readRDS(cache_file)
    } else {
      g <- genes_df
      syms <- sort(unique(g$gene_symbol))
      gene_choices <- setNames(paste0("gene:", syms), syms)

      ents <- sort(unique(g$rcd_form_canonical))
      ent_choices <- setNames(paste0("entity:", ents), ents)

      fm <- unique(g[, c("rcd_form", "rcd_form_canonical")])
      # Conflated (source-dependent) forms map to >1 canonical entity; give each
      # a disambiguated label so the one-to-many relationship is preserved.
      conflated <- names(which(table(fm$rcd_form) > 1))
      form_label <- fm$rcd_form
      if (length(conflated)) {
        is_conf <- (fm$rcd_form %in% conflated) & (fm$rcd_form != fm$rcd_form_canonical)
        form_label[is_conf] <- paste0(fm$rcd_form[is_conf], " (", fm$rcd_form_canonical[is_conf], ")")
      }
      # Non-canonical forms get a UNIQUE value (entity:canonical|form) so they
      # never collide with the canonical entity in the selectize value-keyed store.
      non_self <- fm$rcd_form != fm$rcd_form_canonical
      form_vals <- ifelse(non_self,
                          paste0("entity:", fm$rcd_form_canonical, "|", fm$rcd_form),
                          paste0("entity:", fm$rcd_form_canonical))
      form_choices <- setNames(form_vals, form_label)

      alias_choices <- character(0)
      hf <- "data/hgnc_complete_set.txt"
      if (file.exists(hf)) {
        h <- read.delim(hf, sep = "\t", header = TRUE,
                        stringsAsFactors = FALSE, check.names = FALSE)
        h <- h[h$symbol %in% syms, , drop = FALSE]
        add_alias <- function(col) {
          keep <- !is.na(h[[col]]) & nzchar(h[[col]])
          parts <- strsplit(h[[col]][keep], "|", fixed = TRUE)
          lens <- lengths(parts)
          alias <- trimws(unlist(parts, use.names = FALSE))
          canon <- rep(h$symbol[keep], times = lens)
          # Unique value per term (canonical|alias) so aliases never collide with
          # the canonical symbol in the selectize value-keyed store.
          setNames(paste0("gene:", canon, "|", alias), alias)
        }
        alias_choices <- c(add_alias("alias_symbol"), add_alias("prev_symbol"))
      }

      out <- c(gene_choices, alias_choices, ent_choices, form_choices)
      # Deduplicate by name+value so one-to-many (conflated) entries survive.
      out <- out[!duplicated(paste(names(out), unname(out), sep = "\u001f"))]
      out
    }
  }, error = function(e) {
    message("RCDome search index error: ", conditionMessage(e))
    setNames(character(0), character(0))
  })
  .search_choices_cache
}

# ── HGNC gene metadata (name, location, HGNC id, Entrez id) ──────────────────
# Used by the Network gene pop-up for external links + the gene name summary.
# Lazy-loaded: the 16.9 MB HGNC table is read on first use, not at startup.
.hgnc_map_cache <- NULL
get_hgnc_map <- function() {
  if (!is.null(.hgnc_map_cache)) return(.hgnc_map_cache)
  .hgnc_map_cache <<- tryCatch({
    hf <- read.delim("data/hgnc_complete_set.txt", stringsAsFactors = FALSE,
                     quote = "", check.names = FALSE)
    hf[, c("symbol", "name", "location", "hgnc_id", "entrez_id")]
  }, error = function(e) {
    data.frame(symbol = character(0), name = character(0), location = character(0),
               hgnc_id = character(0), entrez_id = character(0),
               stringsAsFactors = FALSE)
  })
  .hgnc_map_cache
}

# Universe used by the Fingerprint. This intentionally comes from the canonical
# annotation column, not from the subset that happens to have Exclusive genes.
canonical_pathways <- sort(unique(trimws(genes_df$Pathway_Categorization)))
canonical_pathways <- canonical_pathways[!is.na(canonical_pathways) & nzchar(canonical_pathways)]

# ─── Entity alias map (non-canonical RCD designation -> canonical entity) ────
# Derived from the V028 matrix rcd_form -> rcd_form_canonical columns only.
get_entity_alias_map <- function() {
  canon <- sort(unique(genes_df$rcd_form_canonical))
  fm <- unique(genes_df[, c("rcd_form", "rcd_form_canonical")])
  is_alias <- !(fm$rcd_form %in% canon)
  setNames(fm$rcd_form_canonical[is_alias], fm$rcd_form[is_alias])
}

# Alias choices for selectize widgets: value = alias NAME (unique), so alias
# options never collide with canonical values in the client's value-keyed store.
# Observers resolve the alias name to its canonical entity via resolve_entity_aliases().
get_entity_alias_choices <- function() {
  al <- get_entity_alias_map()
  setNames(names(al), names(al))
}

# Resolve a character vector of entity selections: non-canonical alias names are
# mapped to their canonical entity; canonical names pass through unchanged.
resolve_entity_aliases <- function(x) {
  if (is.null(x) || length(x) == 0) return(x)
  al <- get_entity_alias_map()
  idx <- match(x, names(al))
  out <- as.character(x)
  hit <- !is.na(idx)
  out[hit] <- unname(al[idx[hit]])
  out
}

if (length(canonical_pathways) != expected_canonical_pathways) {
  warning(
    "Fingerprint expected ", expected_canonical_pathways,
    " RCD-related pathways, but rcd_form_canonical currently contains ",
    length(canonical_pathways), ". All pathways present in that canonical column will be shown."
  )
}

# Unique references (databases + article PMIDs) cited for a set of genes.
split_refs <- function(x) {
  x <- as.character(x)
  x <- x[!is.na(x) & nzchar(trimws(x))]
  if (length(x) == 0) return(character(0))
  unique(trimws(unlist(strsplit(x, ";", fixed = TRUE))))
}

# PMIDs only: keep numeric identifiers, drop sentinels (NOT_RECOVERED, etc.).
split_pmids <- function(x) {
  x <- split_refs(x)
  x[grepl("^[0-9]+$", x)]
}

# ── Fingerprint cache ─────────────────────────────────────────────────────────
fingerprint_cache_valid <- file.exists(fingerprint_cache_file) &&
  !is.na(v24_mtime) &&
  file.info(fingerprint_cache_file)$mtime > v24_mtime

if (fingerprint_cache_valid) {
  cached_fp <- tryCatch(readRDS(fingerprint_cache_file), error = function(e) NULL)
  fingerprint_cache_valid <-
    is.data.frame(cached_fp) &&
    identical(attr(cached_fp, "fingerprint_cache_version"), fingerprint_cache_version) &&
    all(c("pathway", "total", "Exclusive", "Shared", "databases", "references") %in% names(cached_fp)) &&
    setequal(as.character(cached_fp$pathway), canonical_pathways)
}

if (fingerprint_cache_valid) {
  message("Loading fingerprint from cache...")
  fingerprint_df <- cached_fp
} else {
  message("Building fingerprint cache (vectorized)...")

  fingerprint_df <- tryCatch({
    # One row per unique gene × RCD-related pathway association.
    gene_pathway_pairs <- genes_df %>%
      transmute(
        gene = trimws(as.character(name)),
        pathway = trimws(as.character(Pathway_Categorization))
      ) %>%
      filter(!is.na(gene), nzchar(gene), !is.na(pathway), nzchar(pathway)) %>%
      distinct(gene, pathway)

    # A gene is Exclusive when it occurs in exactly one RCD-related pathway;
    # otherwise it is Shared.
    gene_membership <- gene_pathway_pairs %>%
      count(gene, name = "n_pathways")

    fp_counts <- gene_pathway_pairs %>%
      left_join(gene_membership, by = "gene") %>%
      group_by(pathway) %>%
      summarise(
        Exclusive = sum(n_pathways == 1L),
        Shared    = sum(n_pathways > 1L),
        total     = n_distinct(gene),
        .groups   = "drop"
      )

    # Unique databases and article PMIDs per RCD-related pathway.
    refs_per_pathway <- genes_df %>%
      filter(!is.na(Pathway_Categorization), nzchar(trimws(Pathway_Categorization))) %>%
      group_by(pathway = trimws(as.character(Pathway_Categorization))) %>%
      summarise(
        databases  = length(unique(split_refs(source_databases))),
        references = length(unique(c(
          split_pmids(pmid_list),
          split_pmids(epmc_pmids),
          split_pmids(llm_pmids),
          split_pmids(elicit_pmids)
        ))),
        .groups = "drop"
      )

    # Left join against the complete canonical universe so pathways with zero
    # Exclusive or zero Shared genes are never dropped from the initial plot.
    fp <- data.frame(
      pathway = canonical_pathways,
      stringsAsFactors = FALSE
    ) %>%
      left_join(fp_counts, by = "pathway") %>%
      left_join(refs_per_pathway, by = "pathway") %>%
      mutate(
        Exclusive  = tidyr::replace_na(as.integer(Exclusive), 0L),
        Shared     = tidyr::replace_na(as.integer(Shared), 0L),
        total      = tidyr::replace_na(as.integer(total), 0L),
        databases  = tidyr::replace_na(as.integer(databases), 0L),
        references = tidyr::replace_na(as.integer(references), 0L)
      ) %>%
      arrange(desc(total), pathway) %>%
      as.data.frame()

    attr(fp, "fingerprint_cache_version") <- fingerprint_cache_version
    fp
  }, error = function(e) {
    warning("Could not compute Pathway Fingerprint: ", conditionMessage(e))
    fp <- data.frame(
      pathway = canonical_pathways,
      total = integer(length(canonical_pathways)),
      Exclusive = integer(length(canonical_pathways)),
      Shared = integer(length(canonical_pathways)),
      databases = integer(length(canonical_pathways)),
      references = integer(length(canonical_pathways)),
      stringsAsFactors = FALSE
    )
    attr(fp, "fingerprint_cache_version") <- fingerprint_cache_version
    fp
  })

  saveRDS(fingerprint_df, fingerprint_cache_file)
  message("Fingerprint cache saved.")
}

# ─── Official public URL (single source of truth) ─────────────────────────
RCDOME_PUBLIC_URL <- "https://rcdome.org/"

# ─── Cite RCDome — single source of bibliographic truth ────────────────────
# Update ONLY here once the manuscript is published (journal, year, volume, pages, DOI).
CITATION <- list(
  title     = "RCDome: A Multi-Database Human Gene Atlas of Regulated Cell Death",
  vancouver = "Rodrigues de Souza E, dos Santos Lopes V, Almeida Cordeiro Nogueira H, Medina-Acosta E",
  status      = "Preprint at bioRxiv",
  year        = "2026",
  journal     = "bioRxiv",
  volume    = "",
  pages     = "",
  doi         = "10.64898/2026.10.29.761548",
  article_url = "https://www.biorxiv.org/content/10.64898/2026.10.29.761548v1",
  zenodo_doi  = "10.5281/zenodo.25048951",
  zenodo_concept_doi = "10.5281/zenodo.24090833",
  website   = RCDOME_PUBLIC_URL,
  github    = "https://github.com/BioCancerInformatics/RCDome",
  dataset   = "RCDome unified gene\u2013RCD association matrix (Dataset S1)"
)
CITATION_MANUSCRIPT <- paste0(CITATION$vancouver, ". ", CITATION$title, ". ", CITATION$status, ". ", CITATION$year, ". doi: ", CITATION$doi, ". Available at: ", CITATION$article_url, ".")
CITATION_HTML <- paste0(
  CITATION$vancouver, ". ", CITATION$title, ". ", CITATION$status, ". ", CITATION$year, ". doi: ",
  '<a href="https://doi.org/', CITATION$doi, '" target="_blank" rel="noopener">', CITATION$doi, '</a>',
  ". Available at: ",
  '<a href="', CITATION$article_url, '" target="_blank" rel="noopener">', CITATION$article_url, '</a>', "."
)
CITATION_BIBTEX <- sprintf(
  "@article{rodriguesdesouza_rcdome,\n  title   = {%s},\n  author  = {Rodrigues de Souza, Emanuell and dos Santos Lopes, Victor and Almeida Cordeiro Nogueira, Higor and Medina-Acosta, Enrique},\n  year    = {%s},\n  journal = {%s},\n  doi     = {%s},\n  url     = {%s}\n}",
  CITATION$title, CITATION$year, CITATION$journal, CITATION$doi, CITATION$article_url)
CITATION_RIS <- paste0(
  "TY  - EJOUR\n",
  "TI  - ", CITATION$title, "\n",
  "AU  - Rodrigues de Souza, Emanuell\n",
  "AU  - dos Santos Lopes, Victor\n",
  "AU  - Almeida Cordeiro Nogueira, Higor\n",
  "AU  - Medina-Acosta, Enrique\n",
  "JO  - ", CITATION$journal, "\n",
  "PY  - ", CITATION$year, "\n",
  "DO  - ", CITATION$doi, "\n",
  "N1  - ", CITATION$status, "\n",
  "UR  - ", CITATION$article_url, "\n",
  "ER  - ")
