from typing import Dict, List, Any
from pathlib import Path
import re
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.enums import TA_JUSTIFY, TA_LEFT


class DocumentTransformer:

    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()

    def _setup_custom_styles(self):
        self.styles.add(ParagraphStyle(
            name="CustomBody",
            parent=self.styles["Normal"],
            fontSize=11,
            leading=14,
            alignment=TA_JUSTIFY,
            spaceAfter=10
        ))

        self.styles.add(ParagraphStyle(
            name="TableText",
            parent=self.styles["Normal"],
            fontSize=10,
            leading=13,
            alignment=TA_LEFT,
            leftIndent=20,
            spaceAfter=10
        ))

        self.styles.add(ParagraphStyle(
            name="EquationText",
            parent=self.styles["Normal"],
            fontSize=10,
            leading=13,
            alignment=TA_LEFT,
            leftIndent=20,
            spaceAfter=10,
            fontName="Courier"
        ))

    def transform(self, extracted_data: Dict[str, Any]) -> Dict[str, Any]:
        pages = []
        for page in extracted_data["pages"]:
            pages.append(self._transform_page(page))

        return {
            "pages": pages,
            "stats": {
                "images_removed": extracted_data["images_count"],
                "tables_converted": extracted_data["tables_count"],
                "equations_processed": extracted_data["equations_count"]
            }
        }

    def _transform_page(self, page_data: Dict[str, Any]) -> Dict[str, Any]:
        blocks = []

        for _ in page_data["images"]:
            blocks.append({"type": "blank_space", "height": 1.2 * inch})

        for table in page_data["tables"]:
            blocks.append({
                "type": "table_conversion",
                "content": self._convert_table_to_paragraph(table)
            })

        for eq in page_data["equations"]:
            blocks.append({
                "type": "equation_conversion",
                "content": self._convert_equation_to_text(eq)
            })

        blocks.append({
            "type": "text",
            "content": page_data["text"]
        })

        return {
            "page_num": page_data["page_num"],
            "content_blocks": blocks
        }

    def _convert_table_to_paragraph(self, table: Dict[str, Any]) -> str:
        rows = table["rows"]
        if not rows:
            return ""

        headers = rows[0]["columns"]
        text = "Table columns are: " + ", ".join(headers) + ". "

        for i, row in enumerate(rows[1:], start=1):
            parts = []
            for h, v in zip(headers, row["columns"]):
                if h.strip() and v.strip():
                    parts.append(f"{h.strip()} is {v.strip()}")
            if parts:
                text += f"Row {i}: " + ", ".join(parts) + ". "

        return text

    def _convert_equation_to_text(self, equation: Dict[str, Any]) -> str:
        content = equation["content"]

        content = re.sub(r"\$|\\\[|\\\]|\\\(|\\\)", "", content)

        conversions = {
            r"\\frac{([^}]+)}{([^}]+)}": r"\1 divided by \2",
            r"\\sqrt{([^}]+)}": r"square root of \1",
            r"\\sum": "summation",
            r"\\int": "integral",
            r"\\prod": "product",
            r"\\partial": "partial derivative",
            r"\\alpha": "alpha",
            r"\\beta": "beta",
            r"\\gamma": "gamma",
            r"\\delta": "delta",
            r"\\epsilon": "epsilon",
            r"\\theta": "theta",
            r"\\lambda": "lambda",
            r"\\mu": "mu",
            r"\\sigma": "sigma",
            r"\\pi": "pi",
            r"\\leq": "less than or equal to",
            r"\\geq": "greater than or equal to",
            r"\\neq": "not equal to",
            r"\\approx": "approximately equal to",
            r"\\in": "in",
            r"\\subset": "subset of",
            r"\\cup": "union",
            r"\\cap": "intersection",
            r"\^": " raised to the power of ",
            r"_": " subscript "
        }

        for p, rpl in conversions.items():
            content = re.sub(p, rpl, content)

        content = re.sub(r"\s+", " ", content).strip()
        return f"The equation states: {content}"

    def generate_pdf(self, transformed_data: Dict[str, Any], output_path: Path):
        doc = SimpleDocTemplate(
            str(output_path),
            pagesize=letter,
            leftMargin=72,
            rightMargin=72,
            topMargin=72,
            bottomMargin=72
        )

        story = []

        for page in transformed_data["pages"]:
            for block in page["content_blocks"]:

                if block["type"] == "blank_space":
                    story.append(Spacer(1, block["height"]))

                elif block["type"] == "table_conversion":
                    story.append(Paragraph(
                        self._escape(block["content"]),
                        self.styles["TableText"]
                    ))

                elif block["type"] == "equation_conversion":
                    story.append(Paragraph(
                        self._escape(block["content"]),
                        self.styles["EquationText"]
                    ))

                elif block["type"] == "text":
                    for p in block["content"].split("\n\n"):
                        if p.strip():
                            story.append(Paragraph(
                                self._escape(p),
                                self.styles["CustomBody"]
                            ))
                            story.append(Spacer(1, 0.1 * inch))

            story.append(PageBreak())

        doc.build(story)

    def _escape(self, text: str) -> str:
        return (
            text.replace("&", "&amp;")
                .replace("<", "&lt;")
                .replace(">", "&gt;")
                .replace("\\", "\\\\")
        )
