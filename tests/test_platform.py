import unittest, tempfile, os
from ocr_platform import OcrPlatform
from ocr_platform.search_index import InvertedIndex
from ocr_platform.ocr_engine import text_to_document
from ocr_platform.persistence import DocumentRepository
from ocr_platform.reporting import document_report, batch_report
from ocr_platform.batch import BatchProcessor
from ocr_platform.cli import main
class TestPlatform(unittest.TestCase):
    def setUp(self):
        self.p=OcrPlatform()
        self.r1=self.p.ingest_text("the quick brown fox jumps","Animals")
        self.r2=self.p.ingest_text("document platform search and export","Platform")
    def tearDown(self): self.p.close()
    def test_ingest_and_get(self):
        doc=self.p.get_document(self.r1.document.document_id); self.assertEqual(doc.title,"Animals")
    def test_list(self): self.assertEqual(len(self.p.list_documents()),2)
    def test_search_and(self):
        hits=self.p.search("quick fox"); self.assertEqual(len(hits),1); self.assertEqual(hits[0]["title"],"Animals")
    def test_search_or(self): self.assertEqual(len(self.p.search("fox export",mode="or")),2)
    def test_phrase_search(self): self.assertEqual(len(self.p.phrase_search("quick brown")),1)
    def test_export(self): self.assertIn("Animals",self.p.export(self.r1.document.document_id,"md"))
    def test_report(self):
        rep=self.p.report(self.r1.document.document_id); self.assertEqual(rep["words"],5); self.assertIn("grade",rep)
    def test_stats(self):
        s=self.p.stats(); self.assertEqual(s["documents"],2); self.assertIn("index",s)
    def test_delete(self):
        self.assertTrue(self.p.delete_document(self.r1.document.document_id))
        self.assertEqual(len(self.p.list_documents()),1); self.assertEqual(self.p.search("fox"),[])
    def test_validate_api(self): self.assertTrue(self.p.validate(self.r1.document.document_id)["valid"])
    def test_batch(self):
        result=self.p.ingest_many([("A","hello world"),("B","another document here")])
        self.assertEqual(result.succeeded,2); self.assertEqual(result.success_rate,1.0)
    def test_persistence_file(self):
        with tempfile.TemporaryDirectory() as d:
            path=os.path.join(d,"db.sqlite")
            repo=DocumentRepository(path); doc=text_to_document("persist me","P"); repo.save(doc); repo.close()
            repo2=DocumentRepository(path); self.assertEqual(repo2.get(doc.document_id).title,"P"); repo2.close()
    def test_index_remove(self):
        idx=InvertedIndex(); doc=text_to_document("alpha beta","T"); idx.add_document(doc)
        self.assertEqual(len(idx.search("alpha")),1); idx.remove_document(doc.document_id)
        self.assertEqual(idx.search("alpha"),[])
    def test_batch_report(self):
        rep=batch_report([self.r1.document,self.r2.document]); self.assertEqual(rep["documents"],2)
    def test_cli_demo(self): self.assertEqual(main(["demo"]),0)
    def test_cli_stats_memory(self):
        with tempfile.TemporaryDirectory() as d:
            db=os.path.join(d,"x.db"); self.assertEqual(main(["--db",db,"stats"]),0)
if __name__=="__main__": unittest.main()
