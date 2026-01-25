from pathlib import Path

from PySide6.QtCore import QSize
from PySide6.QtGui import QIcon, Qt
from PySide6.QtWidgets import (
    QHBoxLayout,
    QListWidget,
    QListWidgetItem,
    QTreeWidget,
    QTreeWidgetItem,
    QWidget,
)

from controller.cad import mesh_file_to_icon
from model.project import get_project


class ProjectPanelWidget(QWidget):
    def __init__(self, assets_root: str, parent=None):
        super().__init__(parent)

        self.assets_root = Path(assets_root)
        self.assets_root.mkdir(parents=True, exist_ok=True)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.tree = QTreeWidget()
        self.tree.setHeaderHidden(True)
        self.tree.setIndentation(12)
        layout.addWidget(self.tree, 1)

        self.list_widget = QListWidget()
        self.list_widget.setSelectionMode(QListWidget.SelectionMode.SingleSelection)
        self.list_widget.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.list_widget.itemDoubleClicked.connect(self.on_list_double_clicked)
        layout.addWidget(self.list_widget, 2)

        self.list_widget.setViewMode(QListWidget.ViewMode.IconMode)
        self.list_widget.setIconSize(QSize(50, 50))
        self.list_widget.setGridSize(QSize(70, 80))
        self.list_widget.setResizeMode(QListWidget.ResizeMode.Adjust)
        self.list_widget.setMovement(QListWidget.Movement.Static)
        self.list_widget.setWordWrap(True)
        self.list_widget.setSpacing(8)

        self.favorites_root_item = QTreeWidgetItem(["Favorites"])
        self.favorites_root_item.setIcon(0, QIcon.fromTheme("folder"))
        self.tree.addTopLevelItem(self.favorites_root_item)

        self.assets_root_item = QTreeWidgetItem(["Assets"])
        self.assets_root_item.setIcon(0, QIcon.fromTheme("folder"))
        self.tree.addTopLevelItem(self.assets_root_item)

        self._load_assets_folder(self.assets_root, self.assets_root_item)

        self.tree.itemClicked.connect(self.on_tree_item_clicked)

        self.tree.setCurrentItem(self.assets_root_item)
        self.on_tree_item_clicked(self.assets_root_item, 0)

    def get_item_path(self, item):
        parts = []
        while item and item.parent():
            parts.insert(0, item.text(0))
            item = item.parent()
        if item == self.assets_root_item:
            return self.assets_root.joinpath(*parts)
        return None

    def on_tree_item_clicked(self, item, column):
        self.list_widget.clear()

        if item == self.favorites_root_item:
            self._load_favorites()
            return

        folder_path = self.get_item_path(item)
        if not folder_path or not folder_path.exists():
            return

        for child in folder_path.iterdir():
            if child.is_dir():
                lw = QListWidgetItem(child.name)
                lw.setIcon(QIcon.fromTheme("folder"))
            elif child.suffix.lower() in [".obj", ".stl"]:
                lw = QListWidgetItem(child.name)
                lw.setIcon(mesh_file_to_icon(child))
            else:
                continue

            lw.setToolTip(child.name)
            lw.setData(Qt.ItemDataRole.UserRole, child)
            self.list_widget.addItem(lw)

    def on_list_double_clicked(self, item):
        path = item.data(Qt.ItemDataRole.UserRole)
        if not isinstance(path, Path) or not path.is_dir():
            return

        rel = path.relative_to(self.assets_root)
        current = self.assets_root_item
        for part in rel.parts:
            for i in range(current.childCount()):
                child = current.child(i)
                if child.text(0) == part:
                    current = child
                    break

        self.tree.setCurrentItem(current)
        self.on_tree_item_clicked(current, 0)

    def reload(self):
        self.tree.clear()

        self.favorites_root_item = QTreeWidgetItem(["Favorites"])
        self.favorites_root_item.setIcon(0, QIcon.fromTheme("folder"))
        self.tree.addTopLevelItem(self.favorites_root_item)

        self.assets_root_item = QTreeWidgetItem(["Assets"])
        self.assets_root_item.setIcon(0, QIcon.fromTheme("folder"))
        self.tree.addTopLevelItem(self.assets_root_item)

        self._load_assets_folder(self.assets_root, self.assets_root_item)

        self.tree.setCurrentItem(self.assets_root_item)
        self.on_tree_item_clicked(self.assets_root_item, 0)

    def _load_assets_folder(self, folder, parent_item):
        for child in folder.iterdir():
            if child.is_dir():
                item = QTreeWidgetItem([child.name])
                item.setIcon(0, QIcon.fromTheme("folder"))
                parent_item.addChild(item)
                self._load_assets_folder(child, item)

    def _load_favorites(self):
        self.list_widget.clear()
        project = get_project()

        for asset in project.assets:
            if not asset.is_favorite:
                continue

            asset_path = Path(project.project_dir) / asset.file_path
            if not asset_path.exists():
                continue

            rel_path = asset_path.relative_to(self.assets_root)

            item = QListWidgetItem(rel_path.as_posix())
            item.setToolTip(rel_path.as_posix())
            item.setIcon(mesh_file_to_icon(asset_path))
            item.setData(Qt.ItemDataRole.UserRole, asset_path)

            self.list_widget.addItem(item)
