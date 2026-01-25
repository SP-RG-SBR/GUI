from PySide6.QtCore import Qt
from PySide6.QtWidgets import QTreeWidget, QTreeWidgetItem, QVBoxLayout, QWidget


class SceneTreeWidget(QWidget):
    """
    Scene hierarchy widget.

    Structure:
        Model
        ├── Part A
        ├── Part B
        └── Part C
    """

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

        # Temporary example data (safe to remove later)
        self._add_example_data()

    # ------------------------------------------------------------------
    # Public API (you will use these later)
    # ------------------------------------------------------------------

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

    # ------------------------------------------------------------------
    # Example data (for visual sanity)
    # ------------------------------------------------------------------

    def _add_example_data(self):
        aircraft = self.add_model("Aircraft")
        self.add_part(aircraft, "Fuselage")
        self.add_part(aircraft, "Left Wing")
        self.add_part(aircraft, "Right Wing")
        self.add_part(aircraft, "Vertical Stabilizer")

        radar = self.add_model("Radar Target")
        self.add_part(radar, "Reflector Panel")
