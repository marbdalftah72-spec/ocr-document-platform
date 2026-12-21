"""SQLite persistence."""
import json, sqlite3
from pathlib import Path
from .models import Document
from .errors import PersistenceError, NotFoundError
class DocumentRepository:
    def __init__(self,db_path=":memory:"):
        self.db_path=str(db_path)
        if self.db_path!=":memory:": Path(self.db_path).parent.mkdir(parents=True,exist_ok=True)
        self.conn=sqlite3.connect(self.db_path); self.conn.row_factory=sqlite3.Row
        self._init_schema()
    def _init_schema(self):
        self.conn.executescript("""
        CREATE TABLE IF NOT EXISTS documents(
          document_id TEXT PRIMARY KEY, title TEXT, language TEXT, source TEXT,
          word_count INTEGER, page_count INTEGER, confidence REAL, created_at TEXT, payload TEXT);
        CREATE TABLE IF NOT EXISTS jobs(
          job_id TEXT PRIMARY KEY, status TEXT, detail TEXT, created_at TEXT);
        CREATE INDEX IF NOT EXISTS idx_documents_title ON documents(title);
        """); self.conn.commit()
    def save(self,doc):
        try:
            self.conn.execute("INSERT OR REPLACE INTO documents VALUES (?,?,?,?,?,?,?,?,?)",
                (doc.document_id,doc.title,doc.language,doc.source,doc.word_count,doc.page_count,doc.confidence,doc.created_at,json.dumps(doc.to_dict(),ensure_ascii=False)))
            self.conn.commit(); return doc.document_id
        except sqlite3.Error as e: raise PersistenceError(str(e)) from e
    def get(self,document_id):
        row=self.conn.execute("SELECT payload FROM documents WHERE document_id=?",(document_id,)).fetchone()
        if not row: raise NotFoundError(f"document not found: {document_id}")
        return Document.from_dict(json.loads(row["payload"]))
    def exists(self,document_id):
        return self.conn.execute("SELECT 1 FROM documents WHERE document_id=?",(document_id,)).fetchone() is not None
    def list_documents(self,limit=100,offset=0):
        rows=self.conn.execute("SELECT document_id,title,language,word_count,page_count,confidence,created_at FROM documents ORDER BY created_at,document_id LIMIT ? OFFSET ?",(limit,offset)).fetchall()
        return [dict(r) for r in rows]
    def delete(self,document_id):
        cur=self.conn.execute("DELETE FROM documents WHERE document_id=?",(document_id,)); self.conn.commit()
        return cur.rowcount>0
    def count(self): return self.conn.execute("SELECT COUNT(*) c FROM documents").fetchone()["c"]
    def search_title(self,term):
        rows=self.conn.execute("SELECT document_id,title FROM documents WHERE title LIKE ? ORDER BY title",(f"%{term}%",)).fetchall()
        return [dict(r) for r in rows]
    def all_documents(self):
        rows=self.conn.execute("SELECT payload FROM documents ORDER BY created_at,document_id").fetchall()
        return [Document.from_dict(json.loads(r["payload"])) for r in rows]
    def record_job(self,job_id,status,detail="",created_at=""):
        self.conn.execute("INSERT OR REPLACE INTO jobs VALUES (?,?,?,?)",(job_id,status,detail,created_at)); self.conn.commit()
    def list_jobs(self):
        return [dict(r) for r in self.conn.execute("SELECT * FROM jobs ORDER BY job_id").fetchall()]
    def stats(self):
        row=self.conn.execute("SELECT COUNT(*) docs, COALESCE(SUM(word_count),0) words, COALESCE(SUM(page_count),0) pages, COALESCE(AVG(confidence),0) avg_conf FROM documents").fetchone()
        return {"documents":row["docs"],"words":row["words"],"pages":row["pages"],"avg_confidence":row["avg_conf"]}
    def close(self): self.conn.close()
    def __enter__(self): return self
    def __exit__(self,*exc): self.close()
