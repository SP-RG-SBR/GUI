from PySide6.QtCore import Qt
from PySide6.QtWidgets import QTreeWidget, QTreeWidgetItem, QVBoxLayout, QWidget

from model.project import get_project


class SceneTreeWidget(QWidget):
    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self.tree = QTreeWidget()
        self.tree.setHeaderHidden(True)
        self.tree.setSelectionMode(QTreeWidget.SelectionMode.SingleSelection)
        self.tree.setSelectionBehavior(QTreeWidget.SelectionBehavior.SelectRows)
        self.tree.setUniformRowHeights(True)
        self.tree.setIndentation(16)

        layout.addWidget(self.tree)

    def add_model(self, model_name: str) -> QTreeWidgetItem:
        model_item = QTreeWidgetItem([model_name])
        model_item.setFlags(model_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
        self.tree.addTopLevelItem(model_item)
        model_item.setExpanded(True)
        return model_item

    def add_part(self, model_item: QTreeWidgetItem, part_name: str) -> QTreeWidgetItem:
        part_item = QTreeWidgetItem([part_name])
        part_item.setFlags(part_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
        model_item.addChild(part_item)
        return part_item

    def clear(self):
        self.tree.clear()

    def reload(self):
        self.clear()
        project = get_project()
        for model in project.scene.models:
            parent_item = self.add_model(model.name)
            self.add_part(parent_item, f"UUID: {model.uuid}")
