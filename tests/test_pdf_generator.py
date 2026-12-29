import unittest
from core.pdf_generator import make_pdf
class PDFTests(unittest.TestCase):
    def test_pdf(self):
        self.assertTrue(make_pdf("Study notes").startswith(b"%PDF"))
