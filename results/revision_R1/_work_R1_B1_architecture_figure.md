# R1.B1 — New architecture figure (working spec + code)

**Status:** working artifact for the new framework figure required by R1.B1. The figure number is a
placeholder until all figure callouts are reconciled, so the response refers to it as the "framework
architecture figure" and not by a final number.

## What the figure will show

A horizontal pipeline of the six framework components, each drawn as a labeled box, with arrows
showing the order of execution. Each box carries two short lines: its inputs and its outputs. The
decision rules are printed on the arrows. The figure deliberately omits RCD-specific data flow, which
remains in Figure 1.

Components and their inputs and outputs:

1. Retrieval: input, source universe; output, candidate pairs with provenance.
2. Extraction: input, candidate pairs; output, gene, form, role, direction, verbatim sentence.
3. Classification: input, structured evidence; output, mechanistic, role, direction labels.
4. Verification: input, extracted sentences; output, accepted or rejected sentences.
5. Arbitration: input, disagreeing labels; output, independent vote plus human verdict.
6. Human adjudication: input, arbitrated labels; output, final governed labels.

Decision rules on the arrows:

- Classification only if supported by retrieved evidence.
- Sentence accepted only if found verbatim.
- Disagreement never overwrites original labels.
- No field filled without a source.

## Code that generates the figure

The script below matches Figure 1's source style, which is
`make_figure1_flowchart.R` using R DiagrammeR grViz. It uses the same rounded filled rectangles,
Helvetica font, node and edge colors, and A4 600 DPI TIFF/PDF/PNG output. The figure number is a
placeholder in the output filename.

```r
# framework architecture figure — grViz, matching the Figure-1 style
library(DiagrammeR)
library(DiagrammeRsvg)
library(rsvg)
library(magick)
library(stringi)

wrap_text <- function(text, width = 35) {
  stri_wrap(text, width = width) |> paste(collapse = "\n")
}

labels <- list(
  retrieval      = wrap_text("Retrieval\nin: source universe\nout: candidate pairs + provenance"),
  extraction     = wrap_text("Extraction\nin: candidate pairs\nout: gene, form, role, direction, verbatim sentence"),
  classification = wrap_text("Classification\nin: structured evidence\nout: mechanistic, role, direction labels"),
  verification   = wrap_text("Verification\nin: extracted sentences\nout: accepted or rejected sentences"),
  arbitration    = wrap_text("Arbitration\nin: disagreeing labels\nout: independent vote + human verdict"),
  adjudication   = wrap_text("Human adjudication\nin: arbitrated labels\nout: final governed labels")
)

diagram <- grViz("
digraph framework {
  graph [layout = dot, rankdir = TB, ranksep = 0.7, nodesep = 0.5]
  node [shape = rectangle, style = 'rounded,filled', width = 3.0, height = 1.1, fontsize = 10, fontname = 'Helvetica', color = '#8DB0C9', fontcolor = '#1F3143', penwidth = 1.5]
  edge [color = '#7998AF', penwidth = 2, arrowsize = 0.7]

  retrieval      [label = '@@1', fillcolor = '#AED6F1']
  extraction     [label = '@@2', fillcolor = '#48C9B0']
  classification [label = '@@3', fillcolor = '#F9E79F']
  verification   [label = '@@4', fillcolor = '#ABEBC6']
  arbitration    [label = '@@5', fillcolor = '#F1948A']
  adjudication   [label = '@@6', fillcolor = '#EBDEF0']

  retrieval -> extraction [label = 'verbatim over abstract']
  extraction -> classification [label = 'supported, not supported, or partial']
  classification -> verification [label = 'verbatim-grounded; asymmetric ceiling']
  verification -> arbitration [label = 'out-of-context demonstrated; negative defaults']
  arbitration -> adjudication [label = 'abstract never cancels; additive, never overwrite']
}

[1]: labels$retrieval
[2]: labels$extraction
[3]: labels$classification
[4]: labels$verification
[5]: labels$arbitration
[6]: labels$adjudication
")

svg_code <- DiagrammeRsvg::export_svg(diagram)
svg_raw <- charToRaw(svg_code)
png_file <- "framework_architecture_tmp.png"
rsvg_png(svg_raw, file = png_file, width = 4961, height = 7016)

out <- "D:/Pré-artigo 5-optosis model/Cellular_Spatial_RCD_manuscript/RCDome_manuscript/Submission FAI/Figures_A4/Figure_X_framework_architecture_A4"
img <- image_read(png_file, density = "600x600")
img <- image_flatten(image_background(img, "white"))
image_write(img, path = paste0(out, ".tiff"), format = "tiff", compression = "lzw")
rsvg_pdf(svg_raw, file = paste0(out, ".pdf"), width = 8.27, height = 11.69)
image_write(img, path = paste0(out, ".png"), format = "png", density = "600x600")
```

## Figure legend (drafted in the Figure 1 legend style, number is a placeholder)

Figure [X]. Evidence-first curation adjudication framework. The reusable method comprises six
components shown as a top-to-bottom pipeline. Retrieval gathers candidate gene-form associations
with provenance from the source universe. Extraction reads each candidate against its source and
produces the gene, the form, the role, the direction, and a verbatim evidence sentence.
Classification assigns mechanistic, role, and direction labels from the extracted evidence.
Verification checks that every extracted sentence appears verbatim in its source and rejects any
sentence that does not. Arbitration resolves disagreements between classification layers with an
independent vote and a human curator verdict, preserving the original labels. Human adjudication
applies the final labels under the evidence-first rules. The central rule is that a vote is not a
vote: the final verdict is decided by the evidence, verbatim over abstract, never by who agrees
with whom. The seven rules are verbatim-grounded evidence, a support rubric scored as supported,
not supported, or partial, an asymmetric ceiling under which verbatim evidence can carry the
verdict while abstract-only support is at most partial, a demonstrated out-of-context condition,
negative defaults of not mechanistic and unclear direction, an abstract that never cancels, and an
additive rule that never overwrites the original labels. Boxes are color-coded for visual
distinction, and arrows indicate the order of execution.

## To be decided at implementation

- Final figure number, after all figure callouts are reconciled.
- Whether the style should match the existing R figures or the Python matplotlib style above.
- Exact color and font conventions from the manuscript figure set.
