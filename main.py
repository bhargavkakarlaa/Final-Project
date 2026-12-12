"""Launch Growth Explorer with a grade-level menu."""
import sys
from PySide6.QtWidgets import QApplication, QMainWindow, QWidget, QStackedWidget, QVBoxLayout, QLabel, QPushButton
from PySide6.QtCore import Qt
from simulations.grades_3_5 import Grades35Widget


class GrowthWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('Growth Explorer')
        self.resize(1200, 820)
        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)
        self.menu = QWidget()
        layout = QVBoxLayout(self.menu)
        layout.setContentsMargins(60, 40, 60, 40)
        layout.setSpacing(16)
        title = QLabel('Growth Explorer')
        title.setStyleSheet('font-size: 34px; font-weight: 700; color: #172554;')
        layout.addWidget(title)
        intro = QLabel('Choose your grade level. Grades 3–5 is available in this individual submission.')
        intro.setWordWrap(True)
        layout.addWidget(intro)
        self.grade_buttons = {}
        for name, enabled in [('K–2', False), ('3–5', True), ('6–8', False)]:
            button = QPushButton(f'Grades {name}' + ('' if enabled else ' — not available in this release'))
            button.setMinimumHeight(64)
            button.setEnabled(enabled)
            button.setStyleSheet('QPushButton {font-size: 19px; background: #1d4ed8; color: white; border-radius: 8px; padding: 10px;} QPushButton:disabled {background: #e2e8f0; color: #475569;}')
            layout.addWidget(button)
            self.grade_buttons[name] = button
        layout.addStretch(1)
        self.stack.addWidget(self.menu)
        self.activity = QWidget()
        activity_layout = QVBoxLayout(self.activity)
        self.back = QPushButton('Back to grade selection')
        activity_layout.addWidget(self.back, alignment=Qt.AlignmentFlag.AlignLeft)
        self.grade = Grades35Widget()
        activity_layout.addWidget(self.grade, 1)
        self.stack.addWidget(self.activity)
        self.grade_buttons['3–5'].clicked.connect(self.open_grade)
        self.back.clicked.connect(self.show_menu)
        self.show_menu()

    def open_grade(self):
        self.stack.setCurrentWidget(self.activity)

    def show_menu(self):
        self.grade.audio.stop()
        self.stack.setCurrentWidget(self.menu)

    def closeEvent(self, event):
        self.grade.audio.stop()
        super().closeEvent(event)


def main():
    app = QApplication(sys.argv)
    app.setApplicationName('Growth Explorer')
    window = GrowthWindow()
    window.show()
    return app.exec()


if __name__ == '__main__':
    sys.exit(main())
