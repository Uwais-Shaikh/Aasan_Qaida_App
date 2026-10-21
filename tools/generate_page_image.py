"""Render book pages from PDF (Book page N = PDF page N+5) to tools/page_images/page_N.png.
Renders at 200 DPI for high-detail side-by-side verification.
"""
import sys
from pathlib import Path
import pymupdf

ROOT = Path(__file__).resolve().parent.parent
PDF_PATH = Path(r"C:\Users\admin\Downloads\Qaeda Inner Pages.pdf")
IMG_DIR = ROOT / "tools" / "page_images"

def render_book_page(book_page, dpi=200):
    pdf_page_idx = book_page + 5 - 1  # 0-indexed in PyMuPDF (PDF page N+5)
    doc = pymupdf.open(str(PDF_PATH))
    if pdf_page_idx < 0 or pdf_page_idx >= len(doc):
        print(f"Error: Book page {book_page} corresponds to invalid PDF index {pdf_page_idx}")
        return None
    
    IMG_DIR.mkdir(parents=True, exist_ok=True)
    out_file = IMG_DIR / f"page_{book_page}.png"
    
    page = doc[pdf_page_idx]
    pix = page.get_pixmap(dpi=dpi)
    pix.save(str(out_file))
    print(f"Rendered Book Page {book_page} (PDF page {book_page+5}) -> {out_file.name}")
    return out_file

def main():
    if len(sys.argv) > 1:
        pages = [int(p) for p in sys.argv[1:]]
    else:
        # Default render first 15 pages
        pages = list(range(1, 16))
    
    for p in pages:
        render_book_page(p)

if __name__ == "__main__":
    main()
