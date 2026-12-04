# RCDome pipeline flowchart — REVISED (H3): DeepSeek node expanded into six phase boxes
# with stri_wrap text wrapping, matching the canonical generate_rcdome_flowchart.R style
library(DiagrammeR)
library(DiagrammeRsvg)
library(rsvg)
library(magick)
library(stringi)

wrap_text <- function(text, width = 35) {
  stri_wrap(text, width = width) |> paste(collapse = "\n")
}

# Read the truth matrix so the consolidation counts never go stale
mat <- read.csv("D:/Pré-artigo 5-optosis model/Cellular_Spatial_RCD_manuscript/RCDome_manuscript/RCDome_distribution/data/unified_gene_rcd_matrix_V028.csv", check.names = FALSE, encoding = "UTF-8")
n_rows <- nrow(mat)
n_genes <- length(unique(mat$gene_symbol))
n_entities <- length(unique(mat$rcd_form_canonical))
n_cols <- ncol(mat)

labels <- list(
  sources       = wrap_text("20 databases and resources (FerrDB v3, RCDdb, iPCD, LncRCD, iLIR, HADb, HAMdb, ATD, AMT-DB, ncFO, KEGG, Reactome, GO, MSigDB, WikiPathways, NCBI Gene, Rodrigues 2025, XDeathDB, Elicit Phase 3, Elicit Alert)"),
  channels      = wrap_text("Five evidence channels (A-D at compile, E at validation): A PubMed Boolean (recall), B curated databases (precision), C AI-assisted screening, D manual curation (arbiter), E Elicit Phase 3 systematic review"),
  consolidation = wrap_text(paste0("Consolidation: ", n_entities, " canonicalized RCD-related entities (62 name strings), ", format(n_rows, big.mark = ","), " rows, ", format(n_genes, big.mark = ","), " genes")),
  validation    = wrap_text("INDEPENDENT VALIDATION"),
  phase2a       = wrap_text("Phase 2A: two-call validation -> evidence_tier (ET1-ET4), mechanistic_class (7 classes)"),
  phase2b       = wrap_text("Phase 2B: deep RAG -> deep_confidence, deep_evidence_score, deep_best_sentence, deep_best_role, deep_best_direction"),
  phase2c       = wrap_text("Phase 2C: PMID recovery -> epmc_hits, epmc_status, epmc_pmids, phase2c_mechanistic_class"),
  phase2d       = wrap_text("Phase 2D: NCBI + DeepSeek novel-pair validation"),
  phase2e       = wrap_text("Phase 2E: Europe PMC + DeepSeek full-text recovery"),
  phase2f       = wrap_text("Phase 2F: chain-of-thought -> cot_role, cot_direction, cot_mechanistic, cot_evidence"),
  elicit        = wrap_text("Elicit (Phase 3): AI-assisted extraction, role + direction"),
  consensus     = wrap_text("Consensus (Phase 2G): evidence-channel classification, neutral query"),
  matrix        = wrap_text(paste0("Consolidated matrix: ", format(n_rows, big.mark = ","), " rows x ", n_cols, " columns")),
  app           = wrap_text("RCDome web application (Home dome, Explore RCDome, Operational Definitions, Compare Definitions, RCD entities, Gene Catalog, Discrepancy Radar, Discovery Timeline, 3D RCDome, Digital Molecular RCD Board, Network)")
)

diagram <- grViz("
digraph workflow {
  graph [layout = dot, rankdir = TB, ranksep = 0.8, nodesep = 0.6]
  node [shape = rectangle, style = 'rounded,filled', width = 2.8, height = 0.9, fontsize = 10, fontname = 'Helvetica', color = '#8DB0C9', fontcolor = '#1F3143', penwidth = 1.5]
  edge [color = '#7998AF', penwidth = 2, arrowsize = 0.7]

  sources       [label = '@@1', fillcolor = '#AED6F1']
  channels      [label = '@@2', fillcolor = '#48C9B0']
  consolidation [label = '@@3', fillcolor = '#F9E79F']
  validation    [label = '@@4', fillcolor = '#EBDEF0', fontcolor = '#D32F2F']
  phase2a       [label = '@@5', fillcolor = '#ABEBC6']
  phase2b       [label = '@@6', fillcolor = '#ABEBC6']
  phase2c       [label = '@@7', fillcolor = '#ABEBC6']
  phase2d       [label = '@@8', fillcolor = '#ABEBC6']
  phase2e       [label = '@@9', fillcolor = '#ABEBC6']
  phase2f       [label = '@@10', fillcolor = '#ABEBC6']
  elicit        [label = '@@11', fillcolor = '#F1948A']
  consensus     [label = '@@12', fillcolor = '#EB984E']
  matrix        [label = '@@13', fillcolor = '#FCBB18']
  app           [label = '@@14', fillcolor = '#D32F2F', fontcolor = 'white']

  sources -> channels -> consolidation -> validation
  validation -> {phase2a elicit consensus}
  phase2a -> phase2b -> phase2c -> phase2d -> phase2e -> phase2f
  {phase2f elicit consensus} -> matrix -> app
}

[1]: labels$sources
[2]: labels$channels
[3]: labels$consolidation
[4]: labels$validation
[5]: labels$phase2a
[6]: labels$phase2b
[7]: labels$phase2c
[8]: labels$phase2d
[9]: labels$phase2e
[10]: labels$phase2f
[11]: labels$elicit
[12]: labels$consensus
[13]: labels$matrix
[14]: labels$app
")

svg_code <- DiagrammeRsvg::export_svg(diagram)
svg_raw <- charToRaw(svg_code)

png_file <- "workflow_rcdome_tmp_revised.png"
rsvg_png(svg_raw, file = png_file, width = 4961, height = 7016)

out <- "D:/Pré-artigo 5-optosis model/Cellular_Spatial_RCD_manuscript/RCDome_manuscript/Submission FAI/Round R1 reviews/Figure_1_pipeline_revised"
img <- image_read(png_file, density = "600x600")
image_write(img, path = paste0(out, ".tiff"), format = "tiff", compression = "lzw")
rsvg_pdf(svg_raw, file = paste0(out, ".pdf"), width = 8.27, height = 11.69)
image_write(image_convert(img, format = "png"), path = paste0(out, ".png"))

cat("saved Figure_1_pipeline_revised.tiff/.pdf/.png\n")
