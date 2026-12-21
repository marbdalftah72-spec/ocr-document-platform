"""Exporters: text, markdown, HTML, JSON, CSV, XML."""
import csv, html, io, json
from xml.sax.saxutils import escape
from .errors import ExportError
def to_text(doc): return doc.text+"\n" if doc.text else ""
def to_markdown(doc):
    out=[f"# {doc.title}","",f"- Pages: {doc.page_count}",f"- Words: {doc.word_count}",f"- Confidence: {doc.confidence:.3f}",f"- Language: {doc.language}",""]
    for page in doc.pages:
        out.append(f"## Page {page.number}"); out.append("")
        for block in page.blocks:
            out.append(block.text); out.append("")
    return "\n".join(out).rstrip()+"\n"
def to_html(doc):
    body=[]
    for page in doc.pages:
        body.append(f"<section class='page' data-page='{page.number}'>")
        for block in page.blocks:
            tag="h2" if block.block_type.value=="title" else "p"
            body.append(f"<{tag}>{html.escape(block.text).replace(chr(10),'<br>')}</{tag}>")
        body.append("</section>")
    return ("<!DOCTYPE html>\n<html lang='en'><head><meta charset='utf-8'>"
            f"<title>{html.escape(doc.title)}</title></head><body><h1>{html.escape(doc.title)}</h1>"
            +"\n".join(body)+"</body></html>\n")
def to_json(doc,indent=2): return json.dumps(doc.to_dict(),ensure_ascii=False,indent=indent)+"\n"
def to_csv_words(doc):
    buf=io.StringIO(); writer=csv.writer(buf)
    writer.writerow(["page","word","confidence","x","y","width","height"])
    for w in doc.words:
        writer.writerow([w.page_number,w.text,f"{w.confidence:.4f}",w.bbox.x,w.bbox.y,w.bbox.width,w.bbox.height])
    return buf.getvalue()
def to_xml(doc):
    out=["<?xml version='1.0' encoding='UTF-8'?>",f"<document id='{escape(doc.document_id)}' title='{escape(doc.title)}'>"]
    for page in doc.pages:
        out.append(f"  <page number='{page.number}'>")
        for block in page.blocks:
            out.append(f"    <block type='{block.block_type.value}'>")
            for line in block.lines:
                out.append(f"      <line>{escape(line.text)}</line>")
            out.append("    </block>")
        out.append("  </page>")
    out.append("</document>")
    return "\n".join(out)+"\n"
EXPORTERS={"txt":to_text,"text":to_text,"md":to_markdown,"markdown":to_markdown,"html":to_html,"json":to_json,"csv":to_csv_words,"xml":to_xml}
def export_document(doc,fmt="txt"):
    fn=EXPORTERS.get((fmt or "txt").lower())
    if not fn: raise ExportError(f"unsupported export format: {fmt}")
    return fn(doc)
def list_export_formats(): return sorted(set(EXPORTERS))
