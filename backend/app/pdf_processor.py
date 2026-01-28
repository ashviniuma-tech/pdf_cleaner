import fitz
from pathlib import Path
from typing import Dict, List, Any
import re


class PDFProcessor:

    def __init__(self, pdf_path: Path):
        self.pdf_path = pdf_path

    def extract(self) -> Dict[str, Any]:
        doc = fitz.open(self.pdf_path)

        data = {
            "pages": [],
            "images_count": 0,
            "tables_count": 0,
            "equations_count": 0
        }

        for i, page in enumerate(doc):
            page_data = self._process_page(page, i)
            data["pages"].append(page_data)
            data["images_count"] += len(page_data["images"])
            data["tables_count"] += len(page_data["tables"])
            data["equations_count"] += len(page_data["equations"])

        doc.close()
        return data

    def _process_page(self, page, index: int) -> Dict[str, Any]:
        text = page.get_text("text")
        blocks = page.get_text("blocks")

        images = page.get_images(full=True)

        tables = self._detect_tables(text)
        equations = self._detect_equations(text)

        return {
            "page_num": index + 1,
            "text": text,
            "images": images,
            "tables": tables,
            "equations": equations
        }

    def _detect_tables(self, text: str) -> List[Dict[str, Any]]:
        lines = text.split("\n")
        rows = []

        for i, line in enumerate(lines):
            if re.search(r"\s{2,}", line):
                rows.append({
                    "line": i,
                    "columns": re.split(r"\s{2,}", line.strip())
                })

        if len(rows) >= 2:
            return [{"rows": rows}]

        return []

    def _detect_equations(self, text: str) -> List[Dict[str, Any]]:
        pattern = r"\$.*?\$|\\\[.*?\\\]|\\\(.*?\\\)|[=<>±∑∫√]"
        return [{"content": m.group()} for m in re.finditer(pattern, text)]
