import unittest
from ocr_platform.ocr_engine import get_engine, list_engines, recognize_glyph, TEMPLATES, text_to_document
from ocr_platform.pipeline import OcrPipeline
from ocr_platform.config import OcrConfig, page_dimensions
from ocr_platform.image_preprocess import GrayImage
from ocr_platform.errors import EngineError, ConfigError
class TestEnginePipeline(unittest.TestCase):
    def test_list_engines(self): self.assertIn("plain",list_engines())
    def test_unknown_engine(self):
        with self.assertRaises(EngineError): get_engine("nope")
    def test_plain_text(self):
        doc=get_engine("plain").recognize_text("hello world\n\nsecond para","T")
        self.assertEqual(doc.word_count,4); self.assertEqual(doc.page_count,1)
    def test_form_feed_pages(self):
        doc=text_to_document("page one\fpage two"); self.assertEqual(doc.page_count,2)
    def test_mock_engine(self):
        doc=get_engine("mock").recognize_image(GrayImage([[255]])); self.assertIn("Mock",doc.text)
    def test_template_glyph(self):
        ch,score=recognize_glyph(TEMPLATES["8"]); self.assertEqual(ch,"8"); self.assertAlmostEqual(score,1.0)
    def test_template_image(self):
        # build 3x5 image for digit 1 template scaled x10
        rows=TEMPLATES["1"]; pixels=[]
        for r in rows:
            for _ in range(10):
                row=[]
                for c in r: row+=[0 if c=="#" else 255]*10
                pixels.append(row)
        doc=get_engine("template").recognize_image(GrayImage(pixels)); self.assertEqual(doc.text.strip(),"1")
    def test_pipeline_text_language(self):
        r=OcrPipeline().process_text("the document and the page is for the system","T")
        self.assertEqual(r.document.language,"en"); self.assertGreater(r.document.confidence,0.9)
    def test_pipeline_bytes_pgm(self):
        r=OcrPipeline().process_bytes(b"P2\n2 2\n255\n0 255 255 0\n","Img")
        self.assertEqual(r.document.page_count,1)
    def test_pipeline_rejects_pdf(self):
        with self.assertRaises(Exception): OcrPipeline().process_bytes(b"%PDF-1.7 fake")
    def test_config_validation(self):
        with self.assertRaises(ConfigError): OcrConfig(min_confidence=2).validate()
    def test_page_dimensions(self): self.assertEqual(page_dimensions("A4",300),(2480,3508))
    def test_min_confidence_filter(self):
        r=OcrPipeline(OcrConfig(min_confidence=0.99)).process_text("hello world")
        self.assertEqual(r.document.word_count,0)
if __name__=="__main__": unittest.main()
