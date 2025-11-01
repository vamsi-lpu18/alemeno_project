from pathlib import Path
from pypdf import PdfReader

pdf_path = Path(__file__).parent / "Backend Assignment.pdf"
if not pdf_path.exists():
    print(f"ERROR: {pdf_path} not found")
    raise SystemExit(1)

reader = PdfReader(str(pdf_path))
for i, page in enumerate(reader.pages, start=1):
    text = page.extract_text()
    print("\n--- PAGE", i, "---\n")
    if text:
        print(text)
    else:
        print("[no text extracted]")
