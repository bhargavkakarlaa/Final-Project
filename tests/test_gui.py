"""Run on a machine with PySide6 and PyQtGraph installed."""
import os
import unittest
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
from simulations.grades_3_5 import GUI_IMPORT_ERROR, Grades35Widget, QUESTIONS

@unittest.skipIf(GUI_IMPORT_ERROR is not None, 'PySide6/PyQtGraph unavailable')
class GuiSmokeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from PySide6.QtWidgets import QApplication
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.w = Grades35Widget()
        self.w.resize(1050,780)
        self.w.show()
        self.app.processEvents()

    def tearDown(self):
        self.w.close()
        self.w.deleteLater()
        self.app.processEvents()

    def test_explore_and_compare(self):
        self.assertEqual(self.w.tabs.currentIndex(),0)
        self.assertEqual(self.w.blocks.y.tolist(),[0,2,4,6,8,10])
        self.w.function_combo.setCurrentIndex(1)
        self.w.range_slider.setValue(6)
        self.assertEqual(self.w.blocks.y[-1],36)
        self.w.tabs.setCurrentIndex(1)
        self.w.compare.setChecked(True)
        self.assertEqual(len(self.w.active_functions),3)
        self.assertEqual(len(self.w.plot_item.listDataItems()),3)
        self.w.function_combo.setCurrentIndex(6)
        self.w.family_combo.setCurrentIndex(2)
        self.w.parameter.setValue(6)
        self.assertEqual(self.w.blocks.y[-1],46656)
        self.w.reset_graph.click()
        self.app.processEvents()
        self.w.tabs.setCurrentIndex(0)
        self.app.processEvents()
        self.assertFalse(self.w.grab().isNull())

    def test_quiz_scoring_and_reset(self):
        self.w.tabs.setCurrentIndex(2)
        self.w.check_answer.click()
        self.assertIn('Pick one',self.w.feedback.text())
        self.w.options[0].click()
        self.w.check_answer.click()
        self.assertIn('Try again',self.w.feedback.text())
        self.w.options[QUESTIONS[0].answer].click()
        self.w.check_answer.click()
        self.assertIn('Correct',self.w.feedback.text())
        self.assertEqual(sum(self.w.first_answers.values()),0)
        self.w.next_question.click()
        for q in QUESTIONS[1:]:
            self.w.options[q.answer].click()
            self.w.check_answer.click()
            self.w.next_question.click()
        self.assertTrue(self.w.quiz_finished)
        self.assertIn('7/8',self.w.progress.text())
        self.w.restart_quiz.click()
        self.assertEqual(self.w.question_index,0)
        self.assertFalse(self.w.first_answers)

if __name__ == '__main__': unittest.main()
