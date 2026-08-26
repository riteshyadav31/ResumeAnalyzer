from __future__ import annotations

import fitz


def extract_text_from_pdf(file_path: str) -> str:
    try:
        document = fitz.open(file_path)
    except Exception as exc:
        raise ValueError("Invalid PDF file") from exc

    extracted_pages: list[str] = []

    try:
        for page in document:
            text = page.get_text("text")
            if text and text.strip():
                extracted_pages.append(text.strip())
    finally:
        document.close()

    combined_text = "\n".join(extracted_pages).strip()

    if not combined_text:
        raise ValueError("Could not extract text from the resume")

    return combined_text
