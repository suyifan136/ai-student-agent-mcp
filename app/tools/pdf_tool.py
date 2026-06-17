from typing import Optional
from PyPDF2 import PdfReader


def read_pdf_text(file_path: str, start_page: Optional[int] = None, end_page: Optional[int] = None) -> dict:
    """读取本地 PDF 并返回合并的文本。页码以 1 为基准。"""
    reader = PdfReader(file_path)
    num_pages = len(reader.pages)
    # normalize
    if start_page is None or start_page < 1:
        start_index = 0
    else:
        start_index = max(0, start_page - 1)
    if end_page is None or end_page < 1:
        end_index = num_pages - 1
    else:
        end_index = min(num_pages - 1, end_page - 1)

    texts = []
    for i in range(start_index, end_index + 1):
        page = reader.pages[i]
        try:
            texts.append(page.extract_text() or "")
        except Exception:
            texts.append("")

    return {"file_path": file_path, "pages_read": end_index - start_index + 1, "text": "\n".join(texts)}
