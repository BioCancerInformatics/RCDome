# -*- coding: utf-8 -*-
"""
Fresh Figure 3 - Evidence-first curation adjudication framework.

Six equally sized rectangles (square corners) in a single vertical column on
white. Each box has a bold centered heading and two centered lines (input and
output). Five downward arrows connect consecutive boxes on the central axis,
with italic transition labels to the right of each arrow, kept inside the box
boundary. Box 6 heading: "Evidence-first adjudication under human governance".

Output: A4 portrait at 600 DPI, PDF, PNG, TIFF.
"""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle

TITLE = "Evidence-first curation adjudication framework"
PAGE_WIDTH_MM = 210
PAGE_HEIGHT_MM = 297
DPI = 600

STAGES = [
    ("Retrieval", "source universe", "candidate pairs + provenance", "#ADD4EB"),
    ("Extraction", "candidate pairs", "gene, form, role, direction, verbatim sentence", "#45C3AD"),
    ("Classification", "structured evidence", "mechanistic, role, direction labels", "#F9E7A0"),
    ("Verification", "extracted sentences", "accepted or rejected sentences", "#A9E8C9"),
    ("Arbitration", "disagreeing labels", "independent vote + human verdict", "#F49689"),
    ("Evidence-first adjudication\nunder human governance", "arbitrated labels", "final governed labels", "#E9DEEF"),
]

TRANSITIONS = [
    "verbatim over abstract",
    "supported / not supported / partial",
    "verbatim-grounded\nasymmetric ceiling",
    "out-of-context demonstrated\nnegative defaults",
    "abstract never cancels\nadditive, never overwrite",
]


def render_figure(output_dir: Path, dpi: int = DPI) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)

    page_width_inches = PAGE_WIDTH_MM / 25.4
    page_height_inches = PAGE_HEIGHT_MM / 25.4
    page_width_points = page_width_inches * 72

    text_color = "#203245"
    border_color = "#90B0C6"
    arrow_color = "#7898AE"

    center_x = 0.52
    box_width = 0.528 + 30 / page_width_points
    box_left = center_x - box_width / 2
    box_height = 0.084
    first_top = 0.899
    vertical_spacing = 0.1335
    box_tops = [
        first_top - index * vertical_spacing for index in range(len(STAGES))
    ]

    fig = plt.figure(
        figsize=(page_width_inches, page_height_inches),
        facecolor="white",
    )
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.set_axis_off()

    ax.text(
        center_x, 0.947, TITLE,
        ha="center", va="center",
        fontsize=15, fontweight="bold", color=text_color,
    )

    for top, (heading, input_text, output_text, fill_color) in zip(
        box_tops, STAGES
    ):
        ax.add_patch(
            Rectangle(
                (box_left, top - box_height),
                box_width,
                box_height,
                facecolor=fill_color,
                edgecolor=border_color,
                linewidth=1.5,
                zorder=2,
            )
        )

        two_line_heading = "\n" in heading
        heading_offset = 0.024 if two_line_heading else 0.028
        input_offset = 0.050 if two_line_heading else 0.047
        heading_size = 11.5 if two_line_heading else 13

        ax.text(
            center_x, top - heading_offset, heading,
            ha="center", va="center", linespacing=1.06,
            fontsize=heading_size, fontweight="bold", color=text_color,
        )
        ax.text(
            center_x, top - input_offset, f"in: {input_text}",
            ha="center", va="center", fontsize=9.5, color=text_color,
        )
        ax.text(
            center_x, top - 0.067, f"out: {output_text}",
            ha="center", va="center", fontsize=9.5, color=text_color,
        )

    for index, transition in enumerate(TRANSITIONS):
        arrow_start = box_tops[index] - box_height
        arrow_end = box_tops[index + 1]

        ax.add_patch(
            FancyArrowPatch(
                (center_x, arrow_start),
                (center_x, arrow_end),
                arrowstyle="-|>",
                mutation_scale=13,
                linewidth=1.8,
                color=arrow_color,
                shrinkA=0,
                shrinkB=1,
                zorder=3,
            )
        )
        ax.text(
            center_x + 0.028, (arrow_start + arrow_end) / 2, transition,
            ha="left", va="center", linespacing=1.1,
            fontsize=8.5, fontstyle="italic", color=text_color,
        )

    stem = output_dir / "Figure_3_A4"
    fig.savefig(stem.with_suffix(".pdf"))
    fig.savefig(stem.with_suffix(".png"), dpi=dpi)
    fig.savefig(
        stem.with_suffix(".tiff"),
        dpi=dpi,
        pil_kwargs={"compression": "tiff_lzw"},
    )
    plt.close(fig)


if __name__ == "__main__":
    render_figure(
        Path(
            "D:/Pré-artigo 5-optosis model/Cellular_Spatial_RCD_manuscript/RCDome_manuscript/"
            "Submission FAI/Round R1 reviews/04_figures/Figures_A4"
        )
    )
