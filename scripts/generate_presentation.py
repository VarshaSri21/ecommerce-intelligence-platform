from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs" / "ecommerce-intelligence-platform-phase1.pptx"

NAVY = RGBColor(18, 42, 76)
BLUE = RGBColor(38, 106, 200)
TEAL = RGBColor(28, 161, 150)
GRAY = RGBColor(95, 108, 122)
LIGHT = RGBColor(243, 246, 249)
WHITE = RGBColor(255, 255, 255)
DARK = RGBColor(34, 40, 49)
BORDER = RGBColor(214, 221, 230)


SLIDES = [
    {
        "title": "Real-Time E-Commerce Intelligence Platform",
        "subtitle": "End-to-end local-first data engineering project",
        "hero": True,
        "bullets": [
            "Kafka  |  PySpark  |  Delta Lake  |  Dagster  |  MinIO  |  PostgreSQL",
            "Varsha Sri Madhusudhanan",
        ],
    },
    {
        "title": "Project Overview",
        "bullets": [
            "Demonstrates an end-to-end data engineering solution using Kafka, PySpark, Delta Lake, Dagster, MinIO, and PostgreSQL.",
            "Replays raw e-commerce events from Kaggle into a streaming-style pipeline.",
            "Curates Bronze, Silver, and Gold datasets and exposes serving-ready analytics outputs.",
            "Preserves a realistic AWS migration path after local validation.",
        ],
    },
    {
        "title": "Solution Architecture",
        "diagram": ["Kaggle CSV", "Kafka", "Spark + Delta", "PostgreSQL"],
        "bullets": [
            "Source: Kaggle `2019-Nov.csv`",
            "Replay layer: Kafka",
            "Processing layer: Spark on Docker",
            "Storage and serving: MinIO Delta Lake + PostgreSQL",
        ],
    },
    {
        "title": "Source and Ingestion",
        "bullets": [
            "Source dataset: Kaggle multi-category store e-commerce behavior data.",
            "This project uses only `2019-Nov.csv` from the dataset bundle.",
            "A replay service publishes each CSV row into Kafka.",
            "Kafka acts as the event ingestion layer for downstream processing.",
        ],
    },
    {
        "title": "Bronze Layer",
        "bullets": [
            "Bronze captures raw Kafka payloads as append-only Delta data.",
            "Minimal transformation preserves source fidelity.",
            "Supports reproducibility and downstream debugging.",
        ],
    },
    {
        "title": "Silver Layer",
        "bullets": [
            "Parses JSON into typed columns.",
            "Casts `price` correctly and normalizes timestamps.",
            "Derives `event_id` and category hierarchy fields.",
            "Filters supported events and removes duplicates.",
        ],
    },
    {
        "title": "Gold Layer",
        "bullets": [
            "Builds `daily_user_ltv` from purchase activity.",
            "Converts event-level activity into business-facing metrics.",
            "Produces analytics-ready data for the serving layer.",
        ],
    },
    {
        "title": "Serving Layer",
        "bullets": [
            "Loads Gold output into PostgreSQL.",
            "Exposes `analytics.daily_user_ltv` for querying and demo use.",
            "Enables SQL-based analysis and downstream reporting.",
        ],
    },
    {
        "title": "Dagster Orchestration",
        "bullets": [
            "Starts local infra.",
            "Resets Kafka, MinIO, checkpoints, and serving tables.",
            "Seeds metadata and replays 10k rows.",
            "Runs Bronze and Silver in bounded mode.",
            "Builds Gold and loads serving outputs.",
        ],
    },
    {
        "title": "Why Spark Runs in Docker",
        "bullets": [
            "Avoids Windows-specific Hadoop issues.",
            "Makes the runtime reproducible across machines.",
            "Keeps the local setup closer to a production-style Spark environment.",
        ],
    },
    {
        "title": "Validation Results",
        "metrics": [
            ("Bronze rows", "10,000"),
            ("Silver rows", "10,000"),
            ("Purchase events", "102"),
            ("Gold rows", "79"),
            ("Serving rows", "79"),
        ],
    },
    {
        "title": "Data Quality and Checks",
        "bullets": [
            "Dagster asset checks validate Bronze, Silver, Gold, and serving outputs.",
            "Confirms row presence and serving/gold consistency.",
            "Supports a more production-shaped and interview-ready demo.",
        ],
    },
    {
        "title": "AWS Migration Path",
        "metrics": [
            ("MinIO", "S3"),
            ("Kafka", "MSK"),
            ("Spark", "EMR / Glue"),
            ("PostgreSQL", "RDS"),
            ("Dagster", "ECS / Fargate"),
        ],
    },
    {
        "title": "Key Highlights",
        "bullets": [
            "Local-first but cloud-ready architecture.",
            "Streaming plus batch in one project.",
            "Deterministic orchestration with reproducible dev runs.",
            "Strong portfolio story for data engineering interviews.",
        ],
    },
    {
        "title": "Conclusion and Next Steps",
        "bullets": [
            "Phase 1 is complete and validated.",
            "Next steps: more Gold models, dashboard layer, and AWS deployment.",
        ],
    },
    {
        "title": "THANK YOU",
        "hero": True,
        "bullets": ["Questions"],
    },
]


def set_background(slide, color: RGBColor) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_title(slide, title: str, subtitle: str | None = None, *, dark_bg: bool = False) -> None:
    title_box = slide.shapes.add_textbox(Inches(0.7), Inches(0.45), Inches(11.7), Inches(0.9))
    p = title_box.text_frame.paragraphs[0]
    run = p.add_run()
    run.text = title
    run.font.size = Pt(26)
    run.font.bold = True
    run.font.color.rgb = WHITE if dark_bg else NAVY

    if subtitle:
        sub_box = slide.shapes.add_textbox(Inches(0.72), Inches(1.12), Inches(11.2), Inches(0.4))
        p = sub_box.text_frame.paragraphs[0]
        run = p.add_run()
        run.text = subtitle
        run.font.size = Pt(12)
        run.font.color.rgb = WHITE if dark_bg else GRAY


def add_bullets(slide, bullets: list[str], *, dark_bg: bool = False) -> None:
    box = slide.shapes.add_textbox(Inches(0.95), Inches(1.85), Inches(11.1), Inches(4.5))
    tf = box.text_frame
    tf.word_wrap = True
    for idx, bullet in enumerate(bullets):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.text = bullet
        p.level = 0
        p.space_after = Pt(8)
        p.font.size = Pt(20 if not dark_bg else 22)
        p.font.color.rgb = WHITE if dark_bg else DARK


def add_metrics(slide, metrics: list[tuple[str, str]]) -> None:
    left = 0.8
    top = 1.85
    width = 2.35
    height = 1.45
    gap = 0.18
    for idx, (label, value) in enumerate(metrics):
        x = left + (idx % 4) * (width + gap)
        y = top + (idx // 4) * (height + 0.3)
        shape = slide.shapes.add_shape(
            MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(width), Inches(height)
        )
        shape.fill.solid()
        shape.fill.fore_color.rgb = LIGHT
        shape.line.color.rgb = BORDER
        tf = shape.text_frame
        tf.clear()
        p1 = tf.paragraphs[0]
        p1.alignment = PP_ALIGN.CENTER
        r1 = p1.add_run()
        r1.text = value
        r1.font.size = Pt(24)
        r1.font.bold = True
        r1.font.color.rgb = BLUE
        p2 = tf.add_paragraph()
        p2.alignment = PP_ALIGN.CENTER
        r2 = p2.add_run()
        r2.text = label
        r2.font.size = Pt(11)
        r2.font.color.rgb = GRAY


def add_diagram(slide, labels: list[str]) -> None:
    left = 0.8
    top = 1.85
    width = 2.5
    height = 1.0
    gap = 0.4
    colors = [BLUE, TEAL, BLUE, TEAL]
    for idx, label in enumerate(labels):
        x = left + idx * (width + gap)
        shape = slide.shapes.add_shape(
            MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, Inches(x), Inches(top), Inches(width), Inches(height)
        )
        color = colors[idx % len(colors)]
        shape.fill.solid()
        shape.fill.fore_color.rgb = color
        shape.line.color.rgb = color
        tf = shape.text_frame
        tf.clear()
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        run = p.add_run()
        run.text = label
        run.font.size = Pt(17)
        run.font.bold = True
        run.font.color.rgb = WHITE
        if idx < len(labels) - 1:
            arrow = slide.shapes.add_textbox(Inches(x + width + 0.08), Inches(top + 0.2), Inches(0.28), Inches(0.3))
            p = arrow.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER
            run = p.add_run()
            run.text = ">"
            run.font.size = Pt(24)
            run.font.bold = True
            run.font.color.rgb = GRAY


def build_deck() -> Presentation:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    for slide_def in SLIDES:
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        hero = slide_def.get("hero", False)
        if hero:
            set_background(slide, NAVY if slide_def["title"] != "THANK YOU" else BLUE)
        add_title(slide, slide_def["title"], slide_def.get("subtitle"), dark_bg=hero)

        if "diagram" in slide_def:
            add_diagram(slide, slide_def["diagram"])
            if "bullets" in slide_def:
                box = slide.shapes.add_textbox(Inches(0.95), Inches(3.55), Inches(11.1), Inches(2.3))
                tf = box.text_frame
                tf.word_wrap = True
                for idx, bullet in enumerate(slide_def["bullets"]):
                    p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
                    p.text = bullet
                    p.level = 0
                    p.space_after = Pt(6)
                    p.font.size = Pt(18)
                    p.font.color.rgb = DARK
        elif "metrics" in slide_def:
            add_metrics(slide, slide_def["metrics"])
        elif "bullets" in slide_def:
            add_bullets(slide, slide_def["bullets"], dark_bg=hero)

    return prs


def main() -> None:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    prs = build_deck()
    prs.save(OUTPUT)
    print(OUTPUT)


if __name__ == "__main__":
    main()
