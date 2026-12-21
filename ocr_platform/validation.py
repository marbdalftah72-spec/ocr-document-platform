"""Validation subsystem."""
from dataclasses import dataclass, field
from .errors import ValidationError
@dataclass
class ValidationIssue:
    field:str; message:str; severity:str="error"
    def to_dict(self): return {"field":self.field,"message":self.message,"severity":self.severity}
@dataclass
class ValidationReport:
    issues:list=field(default_factory=list)
    @property
    def valid(self): return not any(i.severity=="error" for i in self.issues)
    @property
    def errors(self): return [i for i in self.issues if i.severity=="error"]
    @property
    def warnings(self): return [i for i in self.issues if i.severity=="warning"]
    def add(self,field,message,severity="error"): self.issues.append(ValidationIssue(field,message,severity))
    def raise_if_invalid(self):
        if not self.valid: raise ValidationError("; ".join(f"{i.field}: {i.message}" for i in self.errors))
    def to_dict(self): return {"valid":self.valid,"issues":[i.to_dict() for i in self.issues]}
def validate_bbox(bbox,page_width=0,page_height=0):
    r=ValidationReport()
    if bbox.width<0 or bbox.height<0: r.add("bbox","negative dimensions")
    if bbox.x<0 or bbox.y<0: r.add("bbox","negative origin","warning")
    if page_width and bbox.x2>page_width: r.add("bbox","exceeds page width","warning")
    if page_height and bbox.y2>page_height: r.add("bbox","exceeds page height","warning")
    return r
def validate_word(word):
    r=ValidationReport()
    if not word.text or not word.text.strip(): r.add("word.text","empty word")
    if not (0<=word.confidence<=1): r.add("word.confidence","out of range")
    return r
def validate_page(page):
    r=ValidationReport()
    if page.number<=0: r.add("page.number","must be positive")
    if page.rotation not in (0,90,180,270): r.add("page.rotation","must be 0/90/180/270")
    if not page.blocks: r.add("page.blocks","no blocks","warning")
    for b in page.blocks:
        for w in b.words: r.issues.extend(validate_word(w).issues)
    return r
def validate_document(doc,require_text=False):
    r=ValidationReport()
    if not doc.title: r.add("title","title required")
    if not doc.pages: r.add("pages","document has no pages")
    if require_text and not doc.text.strip(): r.add("text","document text is empty")
    numbers=[p.number for p in doc.pages]
    if len(numbers)!=len(set(numbers)): r.add("pages","duplicate page numbers")
    for p in doc.pages: r.issues.extend(validate_page(p).issues)
    if doc.word_count and doc.confidence<0.5: r.add("confidence","low mean confidence","warning")
    return r
def validate_title(title):
    r=ValidationReport()
    if not title or not str(title).strip(): r.add("title","required")
    if title and len(str(title))>300: r.add("title","too long")
    return r
