"""OCR pipeline orchestration."""
import time
from .config import OcrConfig, page_dimensions
from .ocr_engine import get_engine
from .language import detect_language
from .postprocess import clean_text
from .confidence import filter_by_confidence
from .validation import validate_document
from .models import OcrResult
from .importers import load_image_bytes, detect_format
from .errors import PipelineError
class OcrPipeline:
    def __init__(self,config=None,engine="plain"):
        self.config=config or OcrConfig(); self.config.validate()
        self.engine=get_engine(engine) if isinstance(engine,str) else engine
        self.steps=[]
    def _finalize(self,doc,started,warnings):
        self.steps=["recognize","language","postprocess","confidence_filter","validate"]
        if self.config.language!="auto": doc.language=self.config.language
        else: doc.language=detect_language(doc.text)
        for page in doc.pages: page.language=doc.language
        # postprocess word text lightly (common fixes via clean_text per word would lose layout; apply to metadata sample)
        doc.metadata["clean_preview"]=clean_text(doc.text,spell=self.config.spell_correct,
            dictionary=set(self.config.dictionary) or None)[:500]
        if self.config.min_confidence>0: filter_by_confidence(doc,self.config.min_confidence)
        if len(doc.pages)>self.config.max_pages: warnings.append("page count exceeds max_pages")
        report=validate_document(doc)
        for issue in report.warnings: warnings.append(f"{issue.field}: {issue.message}")
        duration=(time.perf_counter()-started)*1000
        return OcrResult(doc,self.engine.name,duration,warnings)
    def process_text(self,text,title="Untitled",source=""):
        started=time.perf_counter(); warnings=[]
        if text is None: raise PipelineError("text is required")
        doc=self.engine.recognize_text(text,title,source)
        w,h=page_dimensions(self.config.page_size,self.config.dpi)
        for page in doc.pages:
            if not page.width: page.width=w
            if not page.height: page.height=h
        return self._finalize(doc,started,warnings)
    def process_image(self,image,title="Untitled",source=""):
        started=time.perf_counter(); warnings=[]
        doc=self.engine.recognize_image(image,title,source)
        return self._finalize(doc,started,warnings)
    def process_bytes(self,data,title="Untitled",source=""):
        fmt=detect_format(data)
        if fmt=="text":
            text=data.decode("utf-8",errors="replace") if isinstance(data,bytes) else data
            return self.process_text(text,title,source)
        if fmt in ("pgm","ppm"):
            return self.process_image(load_image_bytes(data),title,source)
        raise PipelineError(f"unsupported input format: {fmt} (stdlib build supports text, PGM, PPM)")
    def process_file(self,path,title=None):
        from pathlib import Path
        p=Path(path); data=p.read_bytes()
        return self.process_bytes(data,title or p.stem,str(p))
