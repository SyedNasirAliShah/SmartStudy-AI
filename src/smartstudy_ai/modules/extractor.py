import pymupdf
from pptx import Presentation
from utils.logger import get_logger

logger = get_logger(__name__)


def extract_pdf_text(file_path: str) -> list[dict]:

    pages = []
    with pymupdf.open(file_path) as doc:
        for i, page in enumerate(doc, start=1):
            text = page.get_text("text").strip()
            if text:
                pages.append({"page": i, "text": text})
    logger.info(f"Extracted text from {len(pages)} PDF pages.")
    return pages


def extract_pptx_text(file_path: str) -> list[dict]:

    prs = Presentation(file_path)
    slides = []
    for i, slide in enumerate(prs.slides, start=1):
        texts = []
        for shape in slide.shapes:
            if shape.has_text_frame:
                for para in shape.text_frame.paragraphs:
                    line = "".join(run.text for run in para.runs)
                    if line.strip():
                        texts.append(line.strip())
        combined = "\n".join(texts).strip()
        if combined:
            slides.append({"page": i, "text": combined})
    logger.info(f"Extracted text from {len(slides)} PPTX slides.")
    return slides


def extract_text(file_path: str, file_type: str) -> list[dict]:
    if file_type == "pdf":
        return extract_pdf_text(file_path)
    elif file_type == "pptx":
        return extract_pptx_text(file_path)
    else:
        raise ValueError(f"Unsupported file type: {file_type}")