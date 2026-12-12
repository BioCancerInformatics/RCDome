# ─── Module: Data & Downloads ─────────────────────────────────────────────
# Self-contained download hub for the primary RCDome data and archives.
# Additive only: it does not remove or alter any existing download place.

dl_card <- function(button_id, title, desc, size, fmt) {
  div(style = "background:#ffffff; border:1px solid #e7e5e4; border-radius:12px; padding:18px 20px; display:flex; align-items:center; justify-content:space-between; gap:16px; flex-wrap:wrap; margin-bottom:12px;",
    div(
      div(style = "font-weight:700; font-size:16px; color:#1c1917;", title),
      div(style = "color:#57534e; font-size:13px; margin-top:4px;", desc),
      div(style = "color:#a8a29e; font-size:12px; margin-top:4px;", paste0(fmt, " · ", size))
    ),
    downloadButton(button_id, paste0("Download ", fmt), class = "btn btn-sm",
                   style = "background:#FF9800; color:#0b1020; border:none; font-weight:700;")
  )
}

dl_link <- function(title, href, desc) {
  div(style = "background:#ffffff; border:1px solid #e7e5e4; border-radius:12px; padding:18px 20px; display:flex; align-items:center; justify-content:space-between; gap:16px; flex-wrap:wrap; margin-bottom:12px;",
    div(
      div(style = "font-weight:700; font-size:16px; color:#1c1917;", title),
      div(style = "color:#57534e; font-size:13px; margin-top:4px;", desc)
    ),
    tags$a(href = href, target = "_blank", rel = "noopener", "Open",
           style = "color:#1d4ed8; font-weight:700; font-size:14px; text-decoration:none;")
  )
}

mod_downloads_ui <- function(id) {
  ns <- NS(id)
  div(class = "wrap", style = "max-width: 1100px; margin: 0 auto; padding: 20px;",
    tags$div(style = "background:#0b1020; color:#e7e5e4; border-radius:12px; padding:28px 26px; margin-bottom:24px;",
      tags$h1("Data & Downloads", style = "font-size:35px; margin:0;"),
      tags$p("RCDome primary data and archives, for re-use and citation.",
             style = "color:#d6d3d1; margin:6px 0 0; font-size:15px;")
    ),
    dl_card(ns("dl_matrix_csv"), "Dataset S1 — unified gene\u2013RCD matrix (CSV)",
            "The evidence-first V028 matrix: 22,473 rows \u00d7 100 columns of gene\u2013RCD associations.",
            "71.1 MB", "CSV"),
    dl_card(ns("dl_matrix_rds"), "Dataset S1 — unified gene\u2013RCD matrix (RDS)",
            "R binary format for direct import with readRDS().",
            "12.4 MB", "RDS"),
    dl_card(ns("dl_decoder"), "RCDome Decoder 53 (CSV)",
            "Operational definitions and ontology for the 53 RCD-related entities.",
            "55 KB", "CSV"),
    tags$div(style = "margin-top:28px;",
      tags$h3("Archives & source", style = "margin-top:0; color:#1c1917;"),
      dl_link("Zenodo archive (v2.0)", "https://doi.org/10.5281/zenodo.25048951",
              "Versioned snapshot: code, Dataset S1, and raw LLM outputs."),
      dl_link("GitHub repository", "https://github.com/BioCancerInformatics/RCDome",
              "Source code, extraction pipeline, and documentation.")
    ),
    tags$p("Cite RCDome via the Cite tab. Data files are provided under the repository terms.",
           style = "color:#57534e; font-size:13px; margin-top:16px;")
  )
}

mod_downloads_server <- function(id) {
  moduleServer(id, function(input, output, session) {
    output$dl_matrix_csv <- downloadHandler(
      filename = function() "unified_gene_rcd_matrix_V028.csv",
      content = function(file) file.copy("data/unified_gene_rcd_matrix_V028.csv", file)
    )
    output$dl_matrix_rds <- downloadHandler(
      filename = function() "unified_gene_rcd_matrix_V028.rds",
      content = function(file) file.copy("data/unified_gene_rcd_matrix_V028.rds", file)
    )
    output$dl_decoder <- downloadHandler(
      filename = function() "RCDome_Decoder_53.csv",
      content = function(file) file.copy("data/RCDome_Decoder_53.csv", file)
    )
  })
}
