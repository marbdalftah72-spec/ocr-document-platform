"""API-like facade (in-process; no network server required)."""
from .config import OcrConfig
from .pipeline import OcrPipeline
from .persistence import DocumentRepository
from .search_index import InvertedIndex
from .exporters import export_document, list_export_formats
from .ocr_engine import list_engines
from .reporting import document_report, document_report_markdown, batch_report
from .batch import BatchProcessor
from .validation import validate_document, validate_title
from .errors import NotFoundError
class OcrPlatform:
    """High-level facade combining pipeline, persistence, search and export."""
    def __init__(self,db_path=":memory:",config=None,engine="plain"):
        self.config=config or OcrConfig(); self.pipeline=OcrPipeline(self.config,engine)
        self.repository=DocumentRepository(db_path); self.index=InvertedIndex()
        for doc in self.repository.all_documents(): self.index.add_document(doc)
    def ingest_text(self,text,title="Untitled",source=""):
        validate_title(title).raise_if_invalid()
        result=self.pipeline.process_text(text,title,source)
        self.repository.save(result.document); self.index.add_document(result.document)
        return result
    def ingest_bytes(self,data,title="Untitled",source=""):
        result=self.pipeline.process_bytes(data,title,source)
        self.repository.save(result.document); self.index.add_document(result.document)
        return result
    def ingest_file(self,path,title=None):
        result=self.pipeline.process_file(path,title)
        self.repository.save(result.document); self.index.add_document(result.document)
        return result
    def ingest_many(self,items):
        return BatchProcessor(self.pipeline,self.repository,self.index).process_texts(items)
    def get_document(self,document_id): return self.repository.get(document_id)
    def list_documents(self,limit=100,offset=0): return self.repository.list_documents(limit,offset)
    def delete_document(self,document_id):
        deleted=self.repository.delete(document_id)
        if deleted: self.index.remove_document(document_id)
        return deleted
    def search(self,query,mode="and",limit=10): return self.index.search(query,mode,limit)
    def phrase_search(self,phrase,limit=10): return self.index.phrase_search(phrase,limit)
    def export(self,document_id,fmt="txt"): return export_document(self.get_document(document_id),fmt)
    def report(self,document_id): return document_report(self.get_document(document_id))
    def report_markdown(self,document_id): return document_report_markdown(self.get_document(document_id))
    def validate(self,document_id): return validate_document(self.get_document(document_id)).to_dict()
    def stats(self):
        s=self.repository.stats(); s["index"]=self.index.stats(); s["engines"]=list_engines(); s["export_formats"]=list_export_formats()
        return s
    def batch_report(self): return batch_report(self.repository.all_documents())
    def close(self): self.repository.close()
    def __enter__(self): return self
    def __exit__(self,*exc): self.close()
# REST-like route table for documentation / embedding in a web framework
ROUTES=[
 ("POST","/documents","ingest_text / ingest_bytes"),
 ("GET","/documents","list_documents"),
 ("GET","/documents/{id}","get_document"),
 ("DELETE","/documents/{id}","delete_document"),
 ("GET","/documents/{id}/export?format=md","export"),
 ("GET","/documents/{id}/report","report"),
 ("GET","/search?q=...&mode=and","search"),
 ("GET","/stats","stats"),
]
def route_table(): return list(ROUTES)
