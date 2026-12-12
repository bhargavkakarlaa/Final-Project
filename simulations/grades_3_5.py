"""Grades 3–5: interactive mathematical growth explorer.

Import Grades35Widget into a shared PySide6 app, or run this file directly.
The mathematical functions remain importable for testing without Qt installed.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import sys
import math
import numpy as np


@dataclass(frozen=True)
class FunctionSpec:
    key: str
    family: str
    parameter: int
    color: str
    symbol: str = "o"

    def __post_init__(self):
        ranges = {"linear": (1, 12), "power": (2, 4), "exponential": (2, 6)}
        if self.family not in ranges:
            raise ValueError("Unknown function family.")
        lo, hi = ranges[self.family]
        if (isinstance(self.parameter, bool) or
                not isinstance(self.parameter, (int, np.integer)) or
                not lo <= self.parameter <= hi):
            raise ValueError(f"Choose a whole number from {lo} to {hi}.")

    @property
    def formula(self) -> str:
        p = self.parameter
        if self.family == "linear":
            return f"y = {p}x" if p != 1 else "y = x"
        if self.family == "power":
            return f"y = x{str(p).translate(str.maketrans('234', '²³⁴'))}"
        return f"y = {p}ˣ"

    @property
    def description(self) -> str:
        p = self.parameter
        if self.family == "linear":
            return f"Add {p} each time x goes up by 1."
        if self.family == "power":
            return f"Multiply x by itself using {p} copies of x."
        return f"Start at 1 and multiply by {p} each time x goes up by 1."

    def values(self, x):
        """Calculate exact integer outputs for whole-number inputs 0 through 6."""
        arr = np.asarray(x)
        if (arr.dtype.kind not in "iu" or np.any(arr < 0) or np.any(arr > 6)):
            raise ValueError("Use whole-number x values from 0 to 6.")
        arr = arr.astype(np.int64)
        if self.family == "linear":
            return self.parameter * arr
        if self.family == "power":
            return np.power(arr, self.parameter)
        return np.power(self.parameter, arr)


PRESETS = (
    FunctionSpec("linear", "linear", 2, "#2563EB", "o"),
    FunctionSpec("quadratic", "power", 2, "#C2410C", "s"),
    FunctionSpec("exponential", "exponential", 2, "#15803D", "t"),
    FunctionSpec("linear6", "linear", 6, "#7C3AED", "d"),
    FunctionSpec("cubic", "power", 3, "#BE185D", "+"),
    FunctionSpec("exponential3", "exponential", 3, "#0E7490", "x"),
)


def make_custom(family: str, parameter: int) -> FunctionSpec:
    return FunctionSpec("custom", family, parameter, "#475569", "star")


def block_unit(max_y: int, max_rows: int = 12) -> int:
    """Choose a common, clearly labeled block unit so large stacks fit."""
    if max_y < 0 or max_rows < 1:
        raise ValueError("Block values must be nonnegative and rows positive.")
    if max_y <= max_rows:
        return 1
    required = math.ceil(max_y / max_rows)
    magnitude = 1
    while True:
        for multiplier in (1, 2, 5):
            if multiplier * magnitude >= required:
                return multiplier * magnitude
        magnitude *= 10


def split_blocks(y: int, unit: int) -> tuple[int, int]:
    if y < 0 or unit <= 0:
        raise ValueError("Invalid block count or unit.")
    return divmod(y, unit)


def unique_functions(selected: FunctionSpec, others) -> list[FunctionSpec]:
    """Avoid plotting identical formulas twice (selected function wins)."""
    result = []
    seen = set()
    for spec in (selected, *others):
        identity = (spec.family, spec.parameter)
        if identity not in seen:
            result.append(spec)
            seen.add(identity)
    return result


@dataclass(frozen=True)
class Question:
    prompt: str
    options: tuple[str, ...]
    answer: int
    explanation: str
    hint: str


QUESTIONS = (
    Question("For y = 2x, how much does y increase when x goes up by 1?",
             ("1", "2", "4"), 1,
             "The rule adds 2 every time. That is a steady, linear pattern.",
             "Look at the first few outputs: 0, 2, 4, 6."),
    Question("For y = x², what is y when x = 3?",
             ("6", "12", "9"), 2,
             "Three times three is 9. Squaring means multiplying a number by itself.",
             "Multiply 3 by 3, not by 2."),
    Question("For y = 2ˣ, the outputs are 1, 2, 4, 8. What comes next?",
             ("16", "10", "12"), 0,
             "The next output is 16 because 8 times 2 is 16.",
             "Each output is double the previous output."),
    Question("At x = 2, y = 2x and y = x² meet. What is their shared y value?",
             ("2", "4", "8"), 1,
             "Both rules give 4, so the graphs meet at the point (2, 4).",
             "Calculate 2 times 2 for each rule."),
    Question("At x = 5, which rule makes the tallest block stack?",
             ("y = 2x", "y = x²", "y = 2ˣ"), 2,
             "At x = 5 the outputs are 10, 25 and 32. The exponential rule is largest.",
             "Compare 10, 25 and 32."),
    Question("For the custom rule y = 6x, what is y when x = 4?",
             ("24", "10", "36"), 0,
             "Six groups of four make 24. This is a linear rule.",
             "Multiply 6 by 4."),
    Question("For y = x³, what is y when x = 2?",
             ("6", "8", "9"), 1,
             "Two times two times two equals 8. That is a cube.",
             "Use three copies of 2 and multiply them."),
    Question("For y = 3ˣ, what comes after 1, 3, 9?",
             ("12", "18", "27"), 2,
             "Nine times three is 27. The pattern triples at every step.",
             "Multiply the previous answer, 9, by 3."),
)

AUDIO_TEXTS = {
    "welcome": "Welcome to the growth explorer! Pick a rule and look at the blocks. Change the biggest x value. Then switch to graphs and compare rules. Try the quiz when you are ready.",
    "blocks": "Each stack shows the output for one x value. Read the block key. If a block is partly filled, it represents the leftover amount. Compare the exact numbers above the stacks.",
    "graphs": "The bottom axis is the input x. The side axis is the output y. Each dot shows one input and output pair. Turn on compare rules to see where patterns meet or grow apart.",
    "correct": "Well done! Read the explanation to learn why your answer is correct.",
    "retry": "Not quite. Read the hint and try again. You can explore the blocks or graphs for help.",
    "finish": "Great work completing the growth explorer quiz. Look at your score and try again if you want more practice.",
    **{f"correct_{i}": "Correct! " + q.explanation for i, q in enumerate(QUESTIONS)},
    **{f"retry_{i}": "Try again! " + q.hint for i, q in enumerate(QUESTIONS)},
    **{f"question_{i}": q.prompt.replace("x²", "x squared").replace("x³", "x cubed").replace("2ˣ", "2 to the power of x").replace("3ˣ", "3 to the power of x").replace("2x", "2 times x").replace("6x", "6 times x").replace("=", " equals ") + " Your choices are: " + "; ".join(opt.replace("x²", "x squared").replace("2ˣ", "2 to the power of x").replace("2x", "2 times x").replace("=", " equals ") for opt in q.options) + "." for i, q in enumerate(QUESTIONS)},
}

# Optional import guard lets mathematical tests run even on a headless machine
# where the GUI packages are not installed. A real GUI requires all three libs.
GUI_IMPORT_ERROR = None
try:
    from PySide6.QtCore import Qt, QRectF, QUrl
    from PySide6.QtGui import QColor, QPainter, QPen, QFont
    from PySide6.QtWidgets import (
        QApplication, QWidget, QLabel, QPushButton, QComboBox, QSpinBox,
        QCheckBox, QSlider, QHBoxLayout, QVBoxLayout, QGridLayout, QTabWidget,
        QGroupBox, QRadioButton, QButtonGroup, QSizePolicy,
    )
    import pyqtgraph as pg
except ImportError as exc:
    GUI_IMPORT_ERROR = exc


if GUI_IMPORT_ERROR is None:
    class AudioPrompts:
        """Play bundled offline recordings; audio failure never blocks learning."""
        def __init__(self, parent, status):
            self.status = status
            self.player = None
            self.output = None
            self.speech = None
            try:
                from PySide6.QtMultimedia import QMediaPlayer, QAudioOutput
                self.output = QAudioOutput(parent)
                self.output.setVolume(0.75)
                self.player = QMediaPlayer(parent)
                self.player.setAudioOutput(self.output)
                self.player.errorOccurred.connect(self._error)
            except (ImportError, RuntimeError, OSError):
                pass

        def _error(self, *_):
            self.status.setText("Audio could not play. All instructions are also on screen.")

        def stop(self):
            if self.player is not None:
                self.player.stop()
            if self.speech is not None:
                self.speech.stop()

        def play(self, key):
            self.stop()
            path = Path(__file__).resolve().parent / "audio" / f"{key}.wav"
            if self.player is not None and path.is_file():
                self.status.setText("")
                self.player.setSource(QUrl.fromLocalFile(str(path)))
                self.player.play()
                return
            # Useful when the source file is copied without its audio directory.
            try:
                from PySide6.QtTextToSpeech import QTextToSpeech
                if self.speech is None:
                    self.speech = QTextToSpeech(self.status)
                    self.speech.setRate(-0.15)
                if self.speech.availableVoices():
                    self.status.setText("")
                    self.speech.say(AUDIO_TEXTS[key])
                    return
            except (ImportError, RuntimeError, OSError):
                pass
            self._error()


    class BlockStacks(QWidget):
        """Draw exact counts using a shared unit and proportional partial blocks."""
        def __init__(self, parent=None):
            super().__init__(parent)
            self.spec = PRESETS[0]
            self.x = np.arange(6)
            self.y = self.spec.values(self.x)
            self.setMinimumHeight(300)
            self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
            self.setAccessibleName("Block stacks showing input and output values")

        def set_data(self, spec, x, y):
            self.spec, self.x, self.y = spec, x, y
            self.setAccessibleDescription(
                "; ".join(f"x {a}, y {b}" for a, b in zip(x, y)))
            self.update()

        def paintEvent(self, event):
            painter = QPainter(self)
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            painter.fillRect(self.rect(), QColor("#F8FAFC"))
            painter.setFont(QFont("Arial", 10))
            w, h = self.width(), self.height()
            n = len(self.x)
            if n == 0:
                return
            unit = block_unit(int(np.max(self.y)))
            left, right = 14, 14
            baseline = h - 36
            top = 28
            column = (w - left - right) / n
            size = max(1.0, min(27.0, column * 0.63, (baseline - top) / 12 - 3))
            step = size + 3
            color = QColor(self.spec.color)
            painter.setPen(QPen(QColor("#CBD5E1"), 1))
            painter.drawLine(int(left), int(baseline), int(w-right), int(baseline))
            for i, (x, y) in enumerate(zip(self.x, self.y)):
                center = left + (i + 0.5) * column
                whole, rest = split_blocks(int(y), unit)
                for j in range(whole + bool(rest)):
                    bottom = baseline - j * step - 2
                    rect = QRectF(center - size/2, bottom-size, size, size)
                    painter.setPen(QPen(color.darker(125), 1))
                    painter.setBrush(QColor("#FFFFFF"))
                    painter.drawRoundedRect(rect, 2, 2)
                    if j < whole:
                        painter.setBrush(color)
                        painter.drawRoundedRect(rect, 2, 2)
                    else:
                        fill = rect.height() * rest / unit
                        painter.setPen(Qt.PenStyle.NoPen)
                        painter.setBrush(color)
                        painter.drawRect(QRectF(rect.x()+0.5, rect.bottom()-fill,
                                                max(0, rect.width()-1), fill))
                stack_height = (whole + bool(rest)) * step
                painter.setPen(QColor("#172554"))
                painter.setFont(QFont("Arial", 10, QFont.Weight.Bold))
                painter.drawText(QRectF(center-column/2, baseline-stack_height-25,
                                        column, 22), Qt.AlignmentFlag.AlignCenter,
                                 f"y = {int(y):,}")
                painter.setFont(QFont("Arial", 10))
                painter.drawText(QRectF(center-column/2, baseline+6, column, 25),
                                 Qt.AlignmentFlag.AlignCenter, f"x = {int(x)}")
            painter.end()


    class Grades35Widget(QWidget):
        """Embeddable widget. Never creates its own QApplication on import."""
        def __init__(self, parent=None):
            super().__init__(parent)
            self.setObjectName("grades35")
            self.question_index = 0
            self.first_answers = {}
            self.completed_questions = set()
            self.quiz_finished = False
            self._build_ui()
            self.audio = AudioPrompts(self, self.audio_status)
            self._connect_signals()
            self._update_visuals()
            self._show_question()

        def _build_ui(self):
            self.setStyleSheet("""
                QWidget#grades35 { background: #F1F5F9; color: #172554; }
                QWidget#grades35 QLabel { color: #172554; font-size: 14px; }
                QWidget#grades35 QLabel#pageTitle { font-size: 26px; font-weight: 700; }
                QWidget#grades35 QLabel#sectionTitle { font-size: 19px; font-weight: 700; }
                QWidget#grades35 QLabel#muted { color: #475569; font-size: 13px; }
                QWidget#grades35 QLabel#formula { font-size: 19px; font-weight: 700; color: #1D4ED8; }
                QWidget#grades35 QPushButton { background: #1D4ED8; color: white; border: 0;
                    padding: 8px 13px; border-radius: 7px; font-size: 14px; font-weight: 600; }
                QWidget#grades35 QPushButton:hover { background: #1E40AF; }
                QWidget#grades35 QPushButton:disabled { background: #CBD5E1; color: #475569; }
                QWidget#grades35 QComboBox, QWidget#grades35 QSpinBox { background: white; color: #172554;
                    padding: 5px; border: 1px solid #94A3B8; border-radius: 5px; min-height: 22px; }
                QWidget#grades35 QGroupBox { background: white; border: 1px solid #CBD5E1;
                    border-radius: 8px; margin-top: 13px; padding: 12px; font-weight: 600; color: #172554; }
                QWidget#grades35 QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 4px; }
                QWidget#grades35 QCheckBox, QWidget#grades35 QRadioButton { color: #172554; font-size: 14px; spacing: 6px; }
                QWidget#grades35 QTabWidget::pane { border: 1px solid #CBD5E1; background: white; border-radius: 7px; }
                QWidget#grades35 QTabBar::tab { background: #E2E8F0; color: #172554; padding: 9px 16px; margin-right: 3px; }
                QWidget#grades35 QTabBar::tab:selected { background: #DBEAFE; color: #1D4ED8; font-weight: 700; }
                QWidget#grades35 QPushButton:focus, QWidget#grades35 QComboBox:focus,
                QWidget#grades35 QSpinBox:focus { border: 2px solid #F59E0B; }
            """)
            root = QVBoxLayout(self)
            root.setContentsMargins(18, 14, 18, 14)
            root.setSpacing(9)
            title_row = QHBoxLayout()
            title = QLabel("Growth Explorer  •  Grades 3–5")
            title.setObjectName("pageTitle")
            title_row.addWidget(title, 1)
            self.listen_intro = QPushButton("Hear instructions")
            self.stop_audio = QPushButton("Stop audio")
            title_row.addWidget(self.listen_intro)
            title_row.addWidget(self.stop_audio)
            root.addLayout(title_row)
            subtitle = QLabel("1. Pick a rule.  2. Explore blocks.  3. Compare graphs.  4. Try the quiz!")
            subtitle.setWordWrap(True)
            root.addWidget(subtitle)

            controls = QGroupBox("Choose a rule and an input range")
            controls_layout = QGridLayout(controls)
            controls_layout.addWidget(QLabel("Math rule:"), 0, 0)
            self.function_combo = QComboBox()
            for spec, name in zip(PRESETS, ("Linear", "Square", "Exponential", "Linear", "Cube", "Exponential")):
                self.function_combo.addItem(f"{spec.formula}  ({name})", spec.key)
            self.function_combo.addItem("Build my own rule", "custom")
            self.function_combo.setAccessibleName("Choose a mathematical rule")
            controls_layout.addWidget(self.function_combo, 0, 1)
            self.range_slider = QSlider(Qt.Orientation.Horizontal)
            self.range_slider.setRange(1, 6)
            self.range_slider.setValue(5)
            self.range_slider.setTickPosition(QSlider.TickPosition.TicksBelow)
            self.range_slider.setTickInterval(1)
            self.range_slider.setAccessibleName("Largest input x")
            self.range_label = QLabel("x = 0 to 5")
            controls_layout.addWidget(QLabel("Largest x:"), 0, 2)
            controls_layout.addWidget(self.range_slider, 0, 3)
            controls_layout.addWidget(self.range_label, 0, 4)
            self.custom_panel = QWidget()
            custom_layout = QHBoxLayout(self.custom_panel)
            custom_layout.setContentsMargins(0, 0, 0, 0)
            self.family_combo = QComboBox()
            self.family_combo.addItem("Multiply x by a number", "linear")
            self.family_combo.addItem("Raise x to a power", "power")
            self.family_combo.addItem("Raise a number to x", "exponential")
            self.parameter = QSpinBox()
            self.parameter.setRange(1, 12)
            self.parameter.setValue(6)
            self.parameter.setAccessibleName("Custom whole-number parameter")
            self.parameter_label = QLabel("Multiplier:")
            custom_layout.addWidget(QLabel("Rule type:"))
            custom_layout.addWidget(self.family_combo, 1)
            custom_layout.addWidget(self.parameter_label)
            custom_layout.addWidget(self.parameter)
            controls_layout.addWidget(self.custom_panel, 1, 0, 1, 5)
            self.formula_label = QLabel()
            self.formula_label.setObjectName("formula")
            self.rule_description = QLabel()
            self.rule_description.setWordWrap(True)
            controls_layout.addWidget(self.formula_label, 2, 0, 1, 2)
            controls_layout.addWidget(self.rule_description, 2, 2, 1, 3)
            controls_layout.setColumnStretch(1, 2)
            controls_layout.setColumnStretch(3, 1)
            root.addWidget(controls)

            self.tabs = QTabWidget()
            self.blocks_tab = QWidget()
            bl = QVBoxLayout(self.blocks_tab)
            block_header = QHBoxLayout()
            self.block_key = QLabel()
            self.block_key.setWordWrap(True)
            block_header.addWidget(self.block_key, 1)
            self.listen_blocks = QPushButton("Hear block help")
            block_header.addWidget(self.listen_blocks)
            bl.addLayout(block_header)
            self.blocks = BlockStacks()
            bl.addWidget(self.blocks, 1)
            self.block_tip = QLabel("The number above each stack is its exact output. A zero output has no blocks.")
            self.block_tip.setWordWrap(True)
            self.block_tip.setObjectName("muted")
            bl.addWidget(self.block_tip)
            self.tabs.addTab(self.blocks_tab, "1  Block stacks")

            self.graph_tab = QWidget()
            gl = QVBoxLayout(self.graph_tab)
            graph_header = QHBoxLayout()
            self.compare = QCheckBox("Compare rules")
            self.compare.setChecked(False)
            graph_header.addWidget(self.compare)
            graph_header.addStretch()
            self.reset_graph = QPushButton("Reset graph view")
            self.listen_graph = QPushButton("Hear graph help")
            graph_header.addWidget(self.reset_graph)
            graph_header.addWidget(self.listen_graph)
            gl.addLayout(graph_header)
            self.compare_panel = QWidget()
            compare_layout = QGridLayout(self.compare_panel)
            compare_layout.setContentsMargins(0, 0, 0, 0)
            self.compare_boxes = []
            for i, spec in enumerate(PRESETS):
                cb = QCheckBox(spec.formula)
                cb.setChecked(i < 3)
                cb.setStyleSheet(f"color: {spec.color}; font-weight: 600;")
                compare_layout.addWidget(cb, i // 3, i % 3)
                self.compare_boxes.append(cb)
            gl.addWidget(self.compare_panel)
            self.graph = pg.PlotWidget(background="w")
            self.graph.setMinimumHeight(290)
            self.graph.setAccessibleName("Graph of mathematical growth functions")
            self.plot_item = self.graph.getPlotItem()
            self.plot_item.setLabel("bottom", "x (input)")
            self.plot_item.setLabel("left", "y (output)")
            self.plot_item.showGrid(x=True, y=True, alpha=0.25)
            for axis_name in ("left", "bottom"):
                axis = self.plot_item.getAxis(axis_name)
                axis.setPen(pg.mkPen("#475569"))
                axis.setTextPen(pg.mkPen("#172554"))
            self.legend = self.plot_item.addLegend(offset=(10, 10))
            gl.addWidget(self.graph, 1)
            self.graph_tip = QLabel("The selected rule is always shown. Each dot is an exact whole-number input. Scroll to zoom, drag to pan.")
            self.graph_tip.setWordWrap(True)
            self.graph_tip.setObjectName("muted")
            gl.addWidget(self.graph_tip)
            self.tabs.addTab(self.graph_tab, "2  Graphs")

            self.quiz_tab = QWidget()
            ql = QVBoxLayout(self.quiz_tab)
            ql.setSpacing(12)
            quiz_title = QLabel("Pattern challenge")
            quiz_title.setObjectName("sectionTitle")
            ql.addWidget(quiz_title)
            self.progress = QLabel()
            ql.addWidget(self.progress)
            self.prompt = QLabel()
            self.prompt.setWordWrap(True)
            self.prompt.setObjectName("sectionTitle")
            ql.addWidget(self.prompt)
            self.options = []
            self.answer_group = QButtonGroup(self)
            for i in range(3):
                rb = QRadioButton()
                self.answer_group.addButton(rb, i)
                self.options.append(rb)
                ql.addWidget(rb)
            actions = QHBoxLayout()
            self.check_answer = QPushButton("Check answer")
            self.next_question = QPushButton("Next question")
            self.hear_question = QPushButton("Hear question")
            self.hear_feedback = QPushButton("Hear feedback")
            self.restart_quiz = QPushButton("Start over")
            for button in (self.check_answer, self.next_question, self.hear_question, self.hear_feedback, self.restart_quiz):
                actions.addWidget(button)
            actions.addStretch()
            ql.addLayout(actions)
            self.feedback = QLabel()
            self.feedback.setWordWrap(True)
            self.feedback.setMinimumHeight(60)
            ql.addWidget(self.feedback)
            ql.addStretch(1)
            self.tabs.addTab(self.quiz_tab, "3  Quiz")
            root.addWidget(self.tabs, 1)
            self.audio_status = QLabel("")
            self.audio_status.setWordWrap(True)
            self.audio_status.setObjectName("muted")
            root.addWidget(self.audio_status)

        def _connect_signals(self):
            self.function_combo.currentIndexChanged.connect(self._update_visuals)
            self.range_slider.valueChanged.connect(self._update_visuals)
            self.family_combo.currentIndexChanged.connect(self._family_changed)
            self.parameter.valueChanged.connect(self._update_visuals)
            self.compare.toggled.connect(self._update_visuals)
            for box in self.compare_boxes:
                box.toggled.connect(self._update_visuals)
            self.reset_graph.clicked.connect(self._reset_graph)
            self.listen_intro.clicked.connect(lambda: self.audio.play("welcome"))
            self.stop_audio.clicked.connect(self.audio.stop)
            self.listen_blocks.clicked.connect(lambda: self.audio.play("blocks"))
            self.listen_graph.clicked.connect(lambda: self.audio.play("graphs"))
            self.hear_question.clicked.connect(lambda: self.audio.play(f"question_{self.question_index}"))
            self.hear_feedback.clicked.connect(self._read_feedback)
            self.check_answer.clicked.connect(self._check_answer)
            self.next_question.clicked.connect(self._next_question)
            self.restart_quiz.clicked.connect(self._restart_quiz)
            self.tabs.currentChanged.connect(lambda _: self.audio.stop())

        def _family_changed(self, *_):
            family = self.family_combo.currentData()
            limits = {"linear": (1, 12, 6, "Multiplier:"),
                      "power": (2, 4, 3, "Power:"),
                      "exponential": (2, 6, 3, "Base:")}
            lo, hi, default, label = limits[family]
            self.parameter.blockSignals(True)
            self.parameter.setRange(lo, hi)
            self.parameter.setValue(default)
            self.parameter.blockSignals(False)
            self.parameter_label.setText(label)
            self._update_visuals()

        def selected_function(self):
            key = self.function_combo.currentData()
            if key == "custom":
                return make_custom(self.family_combo.currentData(), self.parameter.value())
            return next((spec for spec in PRESETS if spec.key == key), PRESETS[0])

        def _update_visuals(self, *_):
            spec = self.selected_function()
            self.custom_panel.setVisible(spec.key == "custom")
            self.compare_panel.setVisible(self.compare.isChecked())
            maximum = self.range_slider.value()
            x = np.arange(maximum + 1, dtype=np.int64)
            y = spec.values(x)
            self.range_label.setText(f"x = 0 to {maximum}")
            self.formula_label.setText(spec.formula)
            self.rule_description.setText(spec.description)
            self.blocks.set_data(spec, x, y)
            unit = block_unit(int(y.max()))
            self.block_key.setText(f"Block key: 1 full block = {unit:,} {'unit' if unit == 1 else 'units'}." +
                                   (" A partly filled block shows the leftover amount." if unit > 1 else " Count the blocks!"))
            others = [s for s, box in zip(PRESETS, self.compare_boxes) if box.isChecked()] if self.compare.isChecked() else []
            self.active_functions = unique_functions(spec, others)
            self.plot_item.clear()
            self.legend.clear()
            self.plot_item.getAxis("bottom").setTicks([[(i, str(i)) for i in range(maximum+1)]])
            for item in self.active_functions:
                self.plot_item.plot(x, item.values(x), name=item.formula,
                                    pen=pg.mkPen(item.color, width=2.8),
                                    symbol=item.symbol, symbolSize=9,
                                    symbolBrush=pg.mkBrush(item.color),
                                    symbolPen=pg.mkPen("#FFFFFF", width=1))
            self._reset_graph()

        def _reset_graph(self, *_):
            maximum = self.range_slider.value()
            highest = max(int(s.values(maximum)) for s in self.active_functions)
            self.plot_item.setXRange(-0.25, maximum + 0.25, padding=0)
            self.plot_item.setYRange(-max(0.3, highest * 0.035), highest * 1.12 + 0.2, padding=0)

        def _update_progress(self):
            score = sum(self.first_answers.values())
            self.progress.setText(f"Question {self.question_index+1} of {len(QUESTIONS)}  |  First-try score: {score}/{len(self.first_answers)}" if self.first_answers else
                                  f"Question {self.question_index+1} of {len(QUESTIONS)}  |  First-try score: 0/0")

        def _show_question(self):
            q = QUESTIONS[self.question_index]
            self._update_progress()
            self.prompt.setText(q.prompt)
            self.answer_group.setExclusive(False)
            for rb, option in zip(self.options, q.options):
                rb.setText(option)
                rb.setChecked(False)
                rb.setEnabled(True)
                rb.show()
            self.answer_group.setExclusive(True)
            self.feedback.setStyleSheet("color: #475569; padding: 8px;")
            self.feedback.setText("Choose one answer, then select Check answer. You can explore the other tabs for help.")
            self.check_answer.setEnabled(True)
            self.next_question.setEnabled(False)
            self.next_question.setText("Finish quiz" if self.question_index == len(QUESTIONS)-1 else "Next question")
            self.hear_question.setEnabled(True)
            self.hear_feedback.setEnabled(False)
            self.feedback_audio = None

        def _check_answer(self):
            if self.quiz_finished or self.question_index in self.completed_questions:
                return
            choice = self.answer_group.checkedId()
            if choice < 0:
                self.feedback.setText("Pick one answer first. It is okay to make a guess!")
                self.feedback.setStyleSheet("color: #92400E; padding: 8px;")
                return
            q = QUESTIONS[self.question_index]
            correct = choice == q.answer
            self.first_answers.setdefault(self.question_index, correct)
            self._update_progress()
            self.next_question.setEnabled(True)
            self.hear_feedback.setEnabled(True)
            if correct:
                self.completed_questions.add(self.question_index)
                self.feedback.setStyleSheet("color: #166534; background: #DCFCE7; padding: 8px; border-radius: 6px;")
                self.feedback.setText("Correct! " + q.explanation)
                self.feedback_audio = f"correct_{self.question_index}"
                self.check_answer.setEnabled(False)
                for rb in self.options:
                    rb.setEnabled(False)
            else:
                self.feedback.setStyleSheet("color: #92400E; background: #FEF3C7; padding: 8px; border-radius: 6px;")
                self.feedback.setText("Try again! " + q.hint)
                self.feedback_audio = f"retry_{self.question_index}"

        def _read_feedback(self):
            if self.feedback_audio:
                self.audio.play(self.feedback_audio)

        def _next_question(self):
            if self.quiz_finished or self.question_index not in self.first_answers:
                return
            self.audio.stop()
            if self.question_index + 1 < len(QUESTIONS):
                self.question_index += 1
                self._show_question()
            else:
                self.quiz_finished = True
                score = sum(self.first_answers.values())
                self.progress.setText(f"Quiz complete  |  First-try score: {score}/{len(QUESTIONS)}")
                self.prompt.setText("You finished the pattern challenge!")
                for rb in self.options:
                    rb.hide()
                self.feedback.setStyleSheet("color: #172554; background: #DBEAFE; padding: 8px; border-radius: 6px;")
                self.feedback.setText(f"You got {score} of {len(QUESTIONS)} right on the first try. "
                                      f"You solved {len(self.completed_questions)} of {len(QUESTIONS)} questions correctly overall. "
                                      "Keep exploring, or start over to improve your score!")
                self.check_answer.setEnabled(False)
                self.next_question.setEnabled(False)
                self.hear_question.setEnabled(False)
                self.hear_feedback.setEnabled(True)
                self.feedback_audio = "finish"

        def _restart_quiz(self):
            self.audio.stop()
            self.question_index = 0
            self.first_answers.clear()
            self.completed_questions.clear()
            self.quiz_finished = False
            self._show_question()

        def closeEvent(self, event):
            self.audio.stop()
            super().closeEvent(event)

else:
    class Grades35Widget:
        def __init__(self, *args, **kwargs):
            raise RuntimeError("Install PySide6 and pyqtgraph: python -m pip install -r requirements.txt") from GUI_IMPORT_ERROR


def create_widget(parent=None):
    """Factory for main.py to instantiate this grade-level module."""
    return Grades35Widget(parent)


def main():
    if GUI_IMPORT_ERROR is not None:
        print(f"GUI dependencies unavailable: {GUI_IMPORT_ERROR}\nInstall with: python -m pip install -r requirements.txt", file=sys.stderr)
        return 1
    app = QApplication(sys.argv)
    app.setApplicationName("Growth Explorer – Grades 3–5")
    widget = create_widget()
    widget.setWindowTitle("Growth Explorer | Grades 3–5")
    widget.resize(1050, 780)
    widget.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
