from PySide6.QtWidgets import QTabWidget, QVBoxLayout, QWidget

from widgets.results_widget import ResultsWidget
from widgets.visualizer_widget import VisualizerWidget


class CentralWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(0, 0, 0, 0)
        self._layout.setSpacing(0)
        self.setLayout(self._layout)

        self.visualizer_widget = VisualizerWidget(self)
        self.results_widget = ResultsWidget(self)

        self.tab_widget = QTabWidget()
        self.tab_widget.addTab(self.visualizer_widget, "Visualizer")
        self.tab_widget.addTab(self.results_widget, "Results")

        self._layout.addWidget(self.tab_widget)

    def update(self):
        self.visualizer_widget.reload()
