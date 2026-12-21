import unittest
from ocr_platform.models import BoundingBox, Word, Line, Block, Page, Document
from ocr_platform.utils import slugify, levenshtein, similarity, tokenize, chunked, median, percentile
class TestModels(unittest.TestCase):
    def test_bbox_area(self): self.assertEqual(BoundingBox(0,0,10,5).area,50)
    def test_bbox_center(self): self.assertEqual(BoundingBox(0,0,10,10).center,(5,5))
    def test_bbox_iou_same(self): self.assertAlmostEqual(BoundingBox(0,0,10,10).iou(BoundingBox(0,0,10,10)),1.0)
    def test_bbox_iou_none(self): self.assertEqual(BoundingBox(0,0,1,1).iou(BoundingBox(5,5,1,1)),0)
    def test_bbox_merge(self):
        b=BoundingBox(0,0,10,10).merge(BoundingBox(5,5,10,10)); self.assertEqual((b.width,b.height),(15,15))
    def test_bbox_contains(self): self.assertTrue(BoundingBox(0,0,10,10).contains(BoundingBox(1,1,2,2)))
    def test_word_confidence_clamped(self): self.assertEqual(Word("x",2).confidence,1.0)
    def test_line_text(self): self.assertEqual(Line([Word("a"),Word("b")]).text,"a b")
    def test_document_roundtrip(self):
        doc=Document("T",[Page(1,100,100,[Block([Line([Word("hello",0.9)])])])])
        doc2=Document.from_dict(doc.to_dict()); self.assertEqual(doc2.text,"hello"); self.assertEqual(doc2.word_count,1)
    def test_slugify(self): self.assertEqual(slugify("Hello World!"),"hello-world")
    def test_levenshtein(self): self.assertEqual(levenshtein("kitten","sitting"),3)
    def test_similarity(self): self.assertAlmostEqual(similarity("abc","abc"),1.0)
    def test_tokenize(self): self.assertEqual(tokenize("Hello, world 123"),["hello","world","123"])
    def test_chunked(self): self.assertEqual(chunked([1,2,3,4,5],2),[[1,2],[3,4],[5]])
    def test_median_percentile(self): self.assertEqual(median([1,3,2]),2); self.assertEqual(percentile([0,100],50),50)
if __name__=="__main__": unittest.main()
