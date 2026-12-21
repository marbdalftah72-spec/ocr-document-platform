"""Batch processing."""
from dataclasses import dataclass, field
from .pipeline import OcrPipeline
from .utils import new_id
@dataclass
class BatchItemResult:
    name:str; success:bool; document_id:str=""; error:str=""; words:int=0; confidence:float=0.0
    def to_dict(self): return {"name":self.name,"success":self.success,"document_id":self.document_id,"error":self.error,"words":self.words,"confidence":self.confidence}
@dataclass
class BatchResult:
    batch_id:str=field(default_factory=lambda:new_id("batch")); items:list=field(default_factory=list)
    @property
    def total(self): return len(self.items)
    @property
    def succeeded(self): return sum(1 for i in self.items if i.success)
    @property
    def failed(self): return self.total-self.succeeded
    @property
    def success_rate(self): return self.succeeded/self.total if self.total else 0.0
    def to_dict(self): return {"batch_id":self.batch_id,"total":self.total,"succeeded":self.succeeded,"failed":self.failed,"success_rate":self.success_rate,"items":[i.to_dict() for i in self.items]}
class BatchProcessor:
    def __init__(self,pipeline=None,repository=None,index=None):
        self.pipeline=pipeline or OcrPipeline(); self.repository=repository; self.index=index
    def process_texts(self,items,progress=None):
        """items: iterable of (title, text) or dicts with title/text."""
        result=BatchResult()
        for idx,item in enumerate(items):
            if isinstance(item,dict): title,text=item.get("title","Untitled"),item.get("text","")
            else: title,text=item
            try:
                ocr=self.pipeline.process_text(text,title)
                if self.repository: self.repository.save(ocr.document)
                if self.index: self.index.add_document(ocr.document)
                entry=BatchItemResult(title,True,ocr.document.document_id,"",ocr.document.word_count,ocr.document.confidence)
            except Exception as e:
                entry=BatchItemResult(title,False,"",str(e))
            result.items.append(entry)
            if progress: progress(idx+1,entry)
        return result
    def process_files(self,paths,progress=None):
        result=BatchResult()
        for idx,path in enumerate(paths):
            try:
                ocr=self.pipeline.process_file(path)
                if self.repository: self.repository.save(ocr.document)
                if self.index: self.index.add_document(ocr.document)
                entry=BatchItemResult(str(path),True,ocr.document.document_id,"",ocr.document.word_count,ocr.document.confidence)
            except Exception as e:
                entry=BatchItemResult(str(path),False,"",str(e))
            result.items.append(entry)
            if progress: progress(idx+1,entry)
        return result
