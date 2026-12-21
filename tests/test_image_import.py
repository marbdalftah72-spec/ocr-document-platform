import unittest
from ocr_platform.image_preprocess import GrayImage, rgb_to_gray, otsu_threshold, binarize, invert, contrast_stretch, crop, resize_nearest, median_filter, ink_ratio, find_text_rows
from ocr_platform.importers import detect_format, parse_pgm, parse_ppm, load_image_bytes
class TestImage(unittest.TestCase):
    def setUp(self): self.img=GrayImage([[0,255],[255,0]])
    def test_rgb_to_gray_white(self): self.assertEqual(rgb_to_gray([[(255,255,255)]]).pixels,[[255]])
    def test_otsu(self): self.assertIn(otsu_threshold(self.img),range(0,255))
    def test_binarize(self): self.assertEqual(binarize(GrayImage([[10,200]]),128).pixels,[[0,255]])
    def test_invert(self): self.assertEqual(invert(GrayImage([[0,255]])).pixels,[[255,0]])
    def test_contrast(self): self.assertEqual(contrast_stretch(GrayImage([[50,100]])).pixels,[[0,255]])
    def test_crop(self): self.assertEqual(crop(self.img,0,0,1,1).pixels,[[0]])
    def test_resize(self):
        r=resize_nearest(self.img,4,4); self.assertEqual((r.width,r.height),(4,4))
    def test_median(self): self.assertEqual(median_filter(GrayImage([[0,0,0],[0,255,0],[0,0,0]])).pixels[1][1],0)
    def test_ink_ratio(self): self.assertAlmostEqual(ink_ratio(self.img),0.5)
    def test_text_rows(self): self.assertEqual(find_text_rows(GrayImage([[255,255],[0,0],[255,255]])),[(1,1)])
    def test_histogram(self): self.assertEqual(sum(self.img.histogram()),4)
    def test_detect_pgm(self): self.assertEqual(detect_format(b"P2\n1 1\n255\n0"),"pgm")
    def test_parse_pgm_ascii(self): self.assertEqual(parse_pgm(b"P2\n2 1\n255\n0 255\n").pixels,[[0,255]])
    def test_parse_pgm_binary(self): self.assertEqual(parse_pgm(b"P5\n2 1\n255\n\x00\xff").pixels,[[0,255]])
    def test_parse_ppm_ascii(self): self.assertEqual(parse_ppm(b"P3\n1 1\n255\n255 255 255\n").pixels,[[255]])
    def test_load_image_bytes(self): self.assertEqual(load_image_bytes(b"P2\n1 1\n255\n7\n").pixels,[[7]])
    def test_detect_pdf(self): self.assertEqual(detect_format(b"%PDF-1.7"),"pdf")
if __name__=="__main__": unittest.main()
