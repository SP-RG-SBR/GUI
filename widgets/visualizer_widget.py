from PySide6.QtWidgets import QVBoxLayout, QWidget

from widgets.pyvista_visualizer import PyVistaVisualizer


class VisualizerWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.frame = PyVistaVisualizer()

        self.wrapper_layout = QVBoxLayout()
        self.wrapper_layout.setContentsMargins(4, 4, 4, 4)
        self.wrapper_layout.addWidget(self.frame)

        self.setLayout(self.wrapper_layout)

    def reload(self):
        self.frame.reload()
