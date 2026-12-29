import unittest
from core.quiz_engine import Question, score_quiz
class QuizTests(unittest.TestCase):
    def test_score(self):
        q=Question(question="2+2?",options=["1","4","3","5"],correct_index=1,explanation="Addition")
        self.assertEqual(score_quiz([1],[q]),1)
        self.assertEqual(score_quiz([0],[q]),0)
        with self.assertRaises(ValueError): score_quiz([None],[q])
