"""Run: python examples/demo.py"""
import sys, pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from ocr_platform import OcrPlatform
with OcrPlatform() as p:
    r=p.ingest_text("The document platform extracts text and layout.\n\nSearch and export are built in.","Demo")
    print(r.document.text); print(p.search("document")); print(p.report_markdown(r.document.document_id))
