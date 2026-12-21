import unittest, json
from ocr_platform.layout import group_words_into_lines, group_lines_into_blocks, detect_columns, classify_block, sort_blocks_reading_order
from ocr_platform.models import Word, BoundingBox, Block, Line
from ocr_platform.exporters import export_document, list_export_formats
from ocr_platform.ocr_engine import text_to_document
from ocr_platform.validation import validate_document, validate_title
class TestLayoutExport(unittest.TestCase):
    def test_group_lines(self):
        words=[Word("a",1,BoundingBox(0,0,10,10)),Word("b",1,BoundingBox(20,0,10,10)),Word("c",1,BoundingBox(0,50,10,10))]
        lines=group_words_into_lines(words); self.assertEqual(len(lines),2); self.assertEqual(lines[0].text,"a b")
    def test_group_blocks(self):
        lines=[Line([Word("a",1,BoundingBox(0,0,10,10))]),Line([Word("b",1,BoundingBox(0,200,10,10))])]
        self.assertEqual(len(group_lines_into_blocks(lines,gap=30)),2)
    def test_detect_columns(self):
        blocks=[Block([Line([Word("a",1,BoundingBox(0,0,10,10))])]),Block([Line([Word("b",1,BoundingBox(900,0,10,10))])])]
        self.assertEqual(detect_columns(blocks,1000),2)
    def test_classify_title(self):
        b=Block([Line([Word("TITLE",1,BoundingBox(0,500,50,10))])]); self.assertEqual(classify_block(b,1000),"title")
    def test_sort_blocks(self):
        a=Block([Line([Word("a",1,BoundingBox(0,100,10,10))])]); b=Block([Line([Word("b",1,BoundingBox(0,0,10,10))])])
        self.assertEqual(sort_blocks_reading_order([a,b])[0],b)
    def setUp(self): self.doc=text_to_document("hello world\n\nsecond para","My Title")
    def test_export_txt(self): self.assertIn("hello",export_document(self.doc,"txt"))
    def test_export_md(self): self.assertIn("# My Title",export_document(self.doc,"md"))
    def test_export_html_escapes(self):
        doc=text_to_document("<script>","T"); self.assertNotIn("<script>",export_document(doc,"html"))
    def test_export_json(self): self.assertEqual(json.loads(export_document(self.doc,"json"))["title"],"My Title")
    def test_export_csv(self): self.assertIn("page,word,confidence",export_document(self.doc,"csv"))
    def test_export_xml(self): self.assertIn("<document",export_document(self.doc,"xml"))
    def test_export_bad(self):
        with self.assertRaises(Exception): export_document(self.doc,"docx")
    def test_formats_listed(self): self.assertIn("md",list_export_formats())
    def test_validate_ok(self): self.assertTrue(validate_document(self.doc).valid)
    def test_validate_title_empty(self): self.assertFalse(validate_title("").valid)
if __name__=="__main__": unittest.main()
