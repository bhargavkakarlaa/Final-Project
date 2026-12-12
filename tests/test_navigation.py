import os
import unittest
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
from simulations.grades_3_5 import GUI_IMPORT_ERROR

@unittest.skipIf(GUI_IMPORT_ERROR is not None, 'PySide6/PyQtGraph unavailable')
class NavigationTests(unittest.TestCase):
    def test_grade_navigation(self):
        from PySide6.QtWidgets import QApplication
        from main import GrowthWindow
        app = QApplication.instance() or QApplication([])
        w = GrowthWindow()
        try:
            self.assertIs(w.stack.currentWidget(), w.menu)
            self.assertFalse(w.grade_buttons['K–2'].isEnabled())
            self.assertFalse(w.grade_buttons['6–8'].isEnabled())
            w.grade_buttons['3–5'].click()
            self.assertIs(w.stack.currentWidget(), w.activity)
            w.back.click()
            self.assertIs(w.stack.currentWidget(), w.menu)
        finally:
            w.close()
            w.deleteLater()
            app.processEvents()
