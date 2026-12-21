"""OCR engines. Stdlib-only: plain-text, mock and template engines.

A production deployment would plug a real engine behind BaseEngine; the
platform, pipeline, layout, export and persistence layers are engine-agnostic.
"""
import re
from .models import Document, Page, Block, Line, Word, BoundingBox
from .errors import EngineError
from .image_preprocess import GrayImage, binarize, find_text_rows, ink_ratio

def _words_for_line(text,y,page_number,confidence=0.97):
    words=[]; x=72
    for token in text.split():
        w=max(24,len(token)*11)
        words.append(Word(token,confidence,BoundingBox(x,y,w,22),page_number)); x+=w+10
    return words
def text_to_document(text,title="Untitled",source="",confidence=0.97,width=2480,height=3508):
    # form-feed separates pages
    raw_pages=(text or "").split("\f")
    pages=[]
    for idx,raw in enumerate(raw_pages,1):
        blocks=[]; current_lines=[]; y=96
        for para in re.split(r"\n\s*\n",raw.strip()) if raw.strip() else []:
            lines=[]
            for line_text in para.splitlines():
                if line_text.strip():
                    lines.append(Line(_words_for_line(line_text.strip(),y,idx,confidence))); y+=34
            if lines: blocks.append(Block(lines)); y+=24
        pages.append(Page(idx,width,height,blocks))
    if not pages: pages=[Page(1,width,height,[])]
    return Document(title=title,pages=pages,source=source)

class BaseEngine:
    name="base"
    def recognize_text(self,text,title="Untitled",source=""):
        raise NotImplementedError
    def recognize_image(self,image,title="Untitled",source=""):
        raise NotImplementedError
class PlainTextEngine(BaseEngine):
    name="plain"
    def recognize_text(self,text,title="Untitled",source=""):
        return text_to_document(text,title,source,0.98)
    def recognize_image(self,image,title="Untitled",source=""):
        # Without glyph models, report ink regions as placeholder lines with low confidence.
        binary=binarize(image); rows=find_text_rows(binary)
        lines=[]
        for i,(y0,y1) in enumerate(rows):
            lines.append(Line([Word(f"[line-{i+1}]",0.35,BoundingBox(0,y0,image.width,max(1,y1-y0+1)),1)]))
        page=Page(1,image.width,image.height,[Block(lines)] if lines else [])
        doc=Document(title=title,pages=[page],source=source,metadata={"ink_ratio":round(ink_ratio(binary),4),"engine_note":"plain engine: ink regions only"})
        return doc
class MockEngine(BaseEngine):
    name="mock"
    def __init__(self,fixed_text="Mock OCR result page one.\n\nSecond paragraph here."):
        self.fixed_text=fixed_text
    def recognize_text(self,text,title="Untitled",source=""):
        return text_to_document(text or self.fixed_text,title,source,0.90)
    def recognize_image(self,image,title="Untitled",source=""):
        return text_to_document(self.fixed_text,title,source,0.90,image.width,image.height)

# 3x5 digit templates
TEMPLATES={
 "0":["###","# #","# #","# #","###"],"1":[" # ","## "," # "," # ","###"],
 "2":["###","  #","###","#  ","###"],"3":["###","  #"," ##","  #","###"],
 "4":["# #","# #","###","  #","  #"],"5":["###","#  ","###","  #","###"],
 "6":["###","#  ","###","# #","###"],"7":["###","  #"," # "," # "," # "],
 "8":["###","# #","###","# #","###"],"9":["###","# #","###","  #","###"],
 "A":[" # ","# #","###","# #","# #"],"H":["# #","# #","###","# #","# #"],
 "I":["###"," # "," # "," # ","###"],"O":[" # ","# #","# #","# #"," # "],
}
def bitmap_similarity(a,b):
    total=match=0
    for ra,rb in zip(a,b):
        for ca,cb in zip(ra,rb):
            total+=1; match+= (ca=="#")==(cb=="#")
    return match/total if total else 0.0
def recognize_glyph(rows):
    best=None; best_score=-1
    for ch,tmpl in TEMPLATES.items():
        s=bitmap_similarity(rows,tmpl)
        if s>best_score: best_score=s; best=ch
    return best,best_score
class TemplateEngine(BaseEngine):
    name="template"
    def recognize_text(self,text,title="Untitled",source=""):
        return text_to_document(text,title,source,0.92)
    def recognize_image(self,image,title="Untitled",source=""):
        # Recognize a single glyph scaled to 3x5 by nearest sampling.
        small_rows=[]
        for y in range(5):
            row=""
            for x in range(3):
                sy=min(image.height-1,int((y+0.5)*image.height/5)) if image.height else 0
                sx=min(image.width-1,int((x+0.5)*image.width/3)) if image.width else 0
                row+="#" if image.pixels[sy][sx]<=128 else " "
            small_rows.append(row)
        ch,score=recognize_glyph(small_rows)
        doc=text_to_document(ch,title,source,score,image.width,image.height)
        doc.metadata["glyph"]=ch; doc.metadata["glyph_score"]=score
        return doc

ENGINES={"plain":PlainTextEngine,"mock":MockEngine,"template":TemplateEngine}
def get_engine(name="plain"):
    cls=ENGINES.get((name or "plain").lower())
    if not cls: raise EngineError(f"unknown engine: {name}")
    return cls()
def list_engines(): return sorted(ENGINES)
