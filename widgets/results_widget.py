from PySide6.QtWidgets import QFrame, QVBoxLayout, QWidget


class ResultsWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.frame = QFrame()
        self.frame.setFrameShape(QFrame.Shape.StyledPanel)
        self.frame.setFrameShadow(QFrame.Shadow.Raised)
        self.frame.setLineWidth(1)

        self.wrapper_layout = QVBoxLayout()
        self.wrapper_layout.setContentsMargins(4, 4, 4, 4)
        self.wrapper_layout.addWidget(self.frame)

        self.setLayout(self.wrapper_layout)
