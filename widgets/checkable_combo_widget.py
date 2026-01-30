from PySide6.QtCore import Qt
from PySide6.QtGui import QStandardItemModel
from PySide6.QtWidgets import (
    QComboBox,
)


class CheckableComboBox(QComboBox):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.view().viewport().installEventFilter(self)
        self.setModel(QStandardItemModel(self))
        self._changed = False

    def hidePopup(self):
        if not self._changed:
            super().hidePopup()
        self._changed = False

    def eventFilter(self, widget, event):
        if (
            widget == self.view().viewport()
            and event.type() == event.Type.MouseButtonRelease
        ):
            index = self.view().indexAt(event.pos())
            item = self.model().itemFromIndex(index)
            if item.checkState() == Qt.CheckState.Checked:
                item.setCheckState(Qt.CheckState.Unchecked)
            else:
                item.setCheckState(Qt.CheckState.Checked)
            self._changed = True
            return True
        return super().eventFilter(widget, event)

    def addItems(self, texts):
        for text in texts:
            self.addItem(text)

    def addItem(self, text, data=None):
        super().addItem(text, data)
        item = self.model().item(self.count() - 1, 0)
        item.setFlags(Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsUserCheckable)
        item.setCheckState(Qt.CheckState.Unchecked)

    def current_data(self):
        res = []
        for i in range(self.count()):
            item = self.model().item(i, 0)
            if item.checkState() == Qt.CheckState.Checked:
                res.append(item.text())
        return res

    def paintEvent(self, event):
        items = self.current_data()
        if not items:
            self.setEditText("Select Polarization...")
        else:
            self.setEditText(", ".join(items))
        super().paintEvent(event)
