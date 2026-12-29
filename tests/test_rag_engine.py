import unittest
from core.rag_engine import Index
class RagTests(unittest.TestCase):
    def test_empty(self):
        with self.assertRaises(ValueError): Index([])
