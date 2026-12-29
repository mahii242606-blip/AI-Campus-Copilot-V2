import unittest
from core.ai_engine import client
class AITests(unittest.TestCase):
    def test_missing_key(self):
        with self.assertRaises(ValueError): client("")
