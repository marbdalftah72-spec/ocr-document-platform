"""Command-line interface: python -m ocr_platform ..."""
import argparse, json, sys
from pathlib import Path
from .api import OcrPlatform
from .config import OcrConfig
DEMO_TEXT="""The quick brown fox jumps over the lazy dog.
This document platform extracts text, layout and confidence.

Second paragraph: search, export and reporting are built in.
"""
def build_parser():
    p=argparse.ArgumentParser(prog="ocr-platform",description="OCR Document Platform")
    p.add_argument("--db",default="ocr_platform.db",help="SQLite database path")
    p.add_argument("--engine",default="plain",choices=["plain","mock","template"])
    sub=p.add_subparsers(dest="command")
    d=sub.add_parser("demo",help="run a self-contained demo")
    t=sub.add_parser("ingest-text",help="ingest text from argument or file")
    t.add_argument("--title",default="Untitled"); t.add_argument("--text",default=""); t.add_argument("--file",default="")
    f=sub.add_parser("ingest-file",help="ingest a text/PGM/PPM file"); f.add_argument("path"); f.add_argument("--title",default=None)
    sub.add_parser("list",help="list documents")
    s=sub.add_parser("search",help="search documents"); s.add_argument("query"); s.add_argument("--mode",default="and",choices=["and","or"])
    e=sub.add_parser("export",help="export a document"); e.add_argument("document_id"); e.add_argument("--format",default="md"); e.add_argument("--out",default="")
    r=sub.add_parser("report",help="markdown report"); r.add_argument("document_id")
    sub.add_parser("stats",help="platform statistics")
    return p
def main(argv=None):
    args=build_parser().parse_args(argv)
    cmd=args.command or "demo"
    db=":memory:" if cmd=="demo" and args.db=="ocr_platform.db" else args.db
    platform=OcrPlatform(db_path=db,engine=args.engine)
    try:
        if cmd=="demo":
            result=platform.ingest_text(DEMO_TEXT,"Demo Document")
            doc=result.document
            print(f"Ingested: {doc.document_id} title={doc.title!r} pages={doc.page_count} words={doc.word_count} confidence={doc.confidence:.3f} language={doc.language}")
            print("--- text ---"); print(doc.text)
            print("--- search 'document' ---"); print(json.dumps(platform.search("document"),indent=2))
            print("--- stats ---"); print(json.dumps(platform.stats(),indent=2))
        elif cmd=="ingest-text":
            text=Path(args.file).read_text(encoding="utf-8") if args.file else args.text
            result=platform.ingest_text(text,args.title)
            print(json.dumps({"document_id":result.document.document_id,"words":result.document.word_count,"confidence":result.document.confidence},indent=2))
        elif cmd=="ingest-file":
            result=platform.ingest_file(args.path,args.title)
            print(json.dumps({"document_id":result.document.document_id,"words":result.document.word_count,"confidence":result.document.confidence},indent=2))
        elif cmd=="list":
            print(json.dumps(platform.list_documents(),indent=2))
        elif cmd=="search":
            print(json.dumps(platform.search(args.query,args.mode),indent=2))
        elif cmd=="export":
            content=platform.export(args.document_id,args.format)
            if args.out: Path(args.out).write_text(content,encoding="utf-8"); print(f"wrote {args.out}")
            else: print(content)
        elif cmd=="report":
            print(platform.report_markdown(args.document_id))
        elif cmd=="stats":
            print(json.dumps(platform.stats(),indent=2))
        else:
            build_parser().print_help(); return 2
    finally:
        platform.close()
    return 0
if __name__=="__main__":
    sys.exit(main())
