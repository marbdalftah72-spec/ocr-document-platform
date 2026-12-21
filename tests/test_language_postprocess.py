import unittest
from ocr_platform.language import detect_language, detect_script, is_rtl_language
from ocr_platform.postprocess import normalize_text, dehyphenate, fix_common_ocr_errors, spell_correct, remove_duplicate_lines, extract_emails, extract_urls, extract_dates, clean_text
from ocr_platform.confidence import quality_grade, calibrate, confidence_histogram
from ocr_platform.ocr_engine import text_to_document
class TestLangPost(unittest.TestCase):
    def test_english(self): self.assertEqual(detect_language("the and of to in is for"),"en")
    def test_spanish(self): self.assertEqual(detect_language("el la de en y los del las una por"),"es")
    def test_french(self): self.assertEqual(detect_language("le la de des et en un une du est pour"),"fr")
    def test_arabic_script(self): self.assertEqual(detect_script("مرحبا بالعالم"),"arabic"); self.assertEqual(detect_language("مرحبا بالعالم"),"ar")
    def test_rtl(self): self.assertTrue(is_rtl_language("ar")); self.assertFalse(is_rtl_language("en"))
    def test_normalize(self): self.assertEqual(normalize_text("a\u00a0 b"),"a b")
    def test_dehyphenate(self): self.assertEqual(dehyphenate("docu-\nment"),"document")
    def test_fix_ocr(self): self.assertIn("the",fix_common_ocr_errors("teh"))
    def test_spell(self): self.assertEqual(spell_correct("documnet"),"document")
    def test_dedupe_lines(self): self.assertEqual(remove_duplicate_lines("a\na\nb"),"a\nb")
    def test_extract_email(self): self.assertEqual(extract_emails("mail a@b.com end"),["a@b.com"])
    def test_extract_url(self): self.assertEqual(extract_urls("see https://example.com/x end"),["https://example.com/x"])
    def test_extract_date(self): self.assertIn("2026-12-20",extract_dates("on 2026-12-20 ok"))
    def test_clean(self): self.assertTrue(clean_text("  hello   world "))
    def test_grade(self): self.assertEqual(quality_grade(0.99),"A"); self.assertEqual(quality_grade(0.1),"F")
    def test_calibrate(self): self.assertTrue(0<calibrate(0.5)<1)
    def test_histogram(self): self.assertEqual(sum(confidence_histogram(text_to_document("a b c"))),3)
if __name__=="__main__": unittest.main()
