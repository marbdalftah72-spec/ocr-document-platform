"""Core domain models."""
from dataclasses import dataclass, field, asdict
from enum import Enum
from .utils import new_id, utc_now, clamp, mean

class BlockType(str,Enum):
    TEXT="text"; TITLE="title"; TABLE="table"; IMAGE="image"; HEADER="header"; FOOTER="footer"; CAPTION="caption"
class DocumentStatus(str,Enum):
    PENDING="pending"; PROCESSING="processing"; COMPLETED="completed"; FAILED="failed"

@dataclass
class BoundingBox:
    x: float=0; y: float=0; width: float=0; height: float=0
    @property
    def x2(self): return self.x+self.width
    @property
    def y2(self): return self.y+self.height
    @property
    def area(self): return max(0,self.width)*max(0,self.height)
    @property
    def center(self): return (self.x+self.width/2, self.y+self.height/2)
    def contains(self,other):
        return self.x<=other.x and self.y<=other.y and self.x2>=other.x2 and self.y2>=other.y2
    def contains_point(self,x,y): return self.x<=x<=self.x2 and self.y<=y<=self.y2
    def intersects(self,other):
        return not (self.x2<other.x or other.x2<self.x or self.y2<other.y or other.y2<self.y)
    def intersection_area(self,other):
        w=max(0,min(self.x2,other.x2)-max(self.x,other.x)); h=max(0,min(self.y2,other.y2)-max(self.y,other.y)); return w*h
    def iou(self,other):
        inter=self.intersection_area(other); union=self.area+other.area-inter
        return inter/union if union else 0.0
    def merge(self,other):
        x=min(self.x,other.x); y=min(self.y,other.y)
        return BoundingBox(x,y,max(self.x2,other.x2)-x,max(self.y2,other.y2)-y)
    def expand(self,pad):
        return BoundingBox(self.x-pad,self.y-pad,self.width+2*pad,self.height+2*pad)
    def to_dict(self): return asdict(self)
    @classmethod
    def from_dict(cls,d): return cls(**{k:d.get(k,0) for k in ("x","y","width","height")}) if d else cls()

@dataclass
class Word:
    text: str; confidence: float=1.0; bbox: BoundingBox=field(default_factory=BoundingBox); page_number:int=1
    def __post_init__(self): self.confidence=clamp(float(self.confidence))
    def to_dict(self): return {"text":self.text,"confidence":self.confidence,"bbox":self.bbox.to_dict(),"page_number":self.page_number}
    @classmethod
    def from_dict(cls,d): return cls(d.get("text",""),d.get("confidence",1.0),BoundingBox.from_dict(d.get("bbox")),d.get("page_number",1))

@dataclass
class Line:
    words: list=field(default_factory=list)
    @property
    def text(self): return " ".join(w.text for w in self.words)
    @property
    def confidence(self): return mean([w.confidence for w in self.words]) if self.words else 0.0
    @property
    def bbox(self):
        if not self.words: return BoundingBox()
        b=self.words[0].bbox
        for w in self.words[1:]: b=b.merge(w.bbox)
        return b
    def to_dict(self): return {"words":[w.to_dict() for w in self.words],"text":self.text}
    @classmethod
    def from_dict(cls,d): return cls([Word.from_dict(w) for w in d.get("words",[])])

@dataclass
class Block:
    lines: list=field(default_factory=list); block_type: BlockType=BlockType.TEXT; block_id:str=field(default_factory=lambda:new_id("block"))
    @property
    def text(self): return "\n".join(l.text for l in self.lines)
    @property
    def words(self): return [w for l in self.lines for w in l.words]
    @property
    def confidence(self): return mean([w.confidence for w in self.words]) if self.words else 0.0
    @property
    def bbox(self):
        if not self.lines: return BoundingBox()
        b=self.lines[0].bbox
        for l in self.lines[1:]: b=b.merge(l.bbox)
        return b
    def to_dict(self): return {"block_id":self.block_id,"block_type":self.block_type.value,"lines":[l.to_dict() for l in self.lines],"text":self.text}
    @classmethod
    def from_dict(cls,d): return cls([Line.from_dict(x) for x in d.get("lines",[])],BlockType(d.get("block_type","text")),d.get("block_id") or new_id("block"))

@dataclass
class Page:
    number:int=1; width:int=0; height:int=0; blocks:list=field(default_factory=list); language:str="unknown"; rotation:int=0
    @property
    def text(self): return "\n\n".join(b.text for b in self.blocks if b.text)
    @property
    def words(self): return [w for b in self.blocks for w in b.words]
    @property
    def confidence(self): return mean([w.confidence for w in self.words]) if self.words else 0.0
    @property
    def word_count(self): return len(self.words)
    def to_dict(self): return {"number":self.number,"width":self.width,"height":self.height,"language":self.language,"rotation":self.rotation,"blocks":[b.to_dict() for b in self.blocks],"text":self.text}
    @classmethod
    def from_dict(cls,d): return cls(d.get("number",1),d.get("width",0),d.get("height",0),[Block.from_dict(b) for b in d.get("blocks",[])],d.get("language","unknown"),d.get("rotation",0))

@dataclass
class Document:
    title:str="Untitled"; pages:list=field(default_factory=list); document_id:str=field(default_factory=lambda:new_id("doc"))
    source:str=""; language:str="unknown"; status:DocumentStatus=DocumentStatus.COMPLETED
    metadata:dict=field(default_factory=dict); created_at:str=field(default_factory=utc_now)
    @property
    def text(self): return "\n\n".join(p.text for p in self.pages if p.text)
    @property
    def words(self): return [w for p in self.pages for w in p.words]
    @property
    def word_count(self): return len(self.words)
    @property
    def page_count(self): return len(self.pages)
    @property
    def confidence(self): return mean([w.confidence for w in self.words]) if self.words else 0.0
    @property
    def char_count(self): return len(self.text)
    def add_page(self,page): self.pages.append(page); return page
    def to_dict(self):
        return {"document_id":self.document_id,"title":self.title,"source":self.source,"language":self.language,
        "status":self.status.value,"metadata":self.metadata,"created_at":self.created_at,
        "pages":[p.to_dict() for p in self.pages],"text":self.text,"word_count":self.word_count,"confidence":self.confidence}
    @classmethod
    def from_dict(cls,d):
        return cls(d.get("title","Untitled"),[Page.from_dict(p) for p in d.get("pages",[])],d.get("document_id") or new_id("doc"),
        d.get("source",""),d.get("language","unknown"),DocumentStatus(d.get("status","completed")),d.get("metadata",{}),d.get("created_at") or utc_now())

@dataclass
class OcrResult:
    document: Document; engine:str="plain"; duration_ms:float=0; warnings:list=field(default_factory=list)
    @property
    def text(self): return self.document.text
    @property
    def confidence(self): return self.document.confidence
    def to_dict(self): return {"engine":self.engine,"duration_ms":self.duration_ms,"warnings":self.warnings,"document":self.document.to_dict()}
