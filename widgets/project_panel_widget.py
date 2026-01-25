import shutil
from pathlib import Path

from PySide6.QtCore import QSize
from PySide6.QtGui import QAction, QIcon, Qt
from PySide6.QtWidgets import (
    QFileDialog,
    QHBoxLayout,
    QInputDialog,
    QListWidget,
    QListWidgetItem,
    QMenu,
    QMessageBox,
    QTreeWidget,
    QTreeWidgetItem,
    QWidget,
)

from controller.cad import mesh_file_to_icon


class ProjectPanelWidget(QWidget):
    def __init__(self, assets_root: str, parent=None):
        super().__init__(parent)

        self.assets_root = Path(assets_root)
        self.assets_root.mkdir(parents=True, exist_ok=True)

        self.folder_map = {"__favorites__": []}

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
        self.list_widget.customContextMenuRequested.connect(self.on_list_context_menu)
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
        self.tree.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.tree.customContextMenuRequested.connect(self.on_tree_context_menu)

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
            for rel_path in list(self.folder_map["__favorites__"]):
                full_path = self.assets_root / rel_path
                if not full_path.exists():
                    self.folder_map["__favorites__"].remove(rel_path)
                    continue
                lw = QListWidgetItem(rel_path.as_posix())
                lw.setToolTip(rel_path.as_posix())
                lw.setIcon(mesh_file_to_icon(full_path))
                lw.setData(Qt.ItemDataRole.UserRole, full_path)
                self.list_widget.addItem(lw)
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

    def on_tree_context_menu(self, pos):
        item = self.tree.itemAt(pos)
        if not item or item == self.favorites_root_item:
            return

        path = self.get_item_path(item)
        if not path or path == self.assets_root:
            return

        menu = QMenu(self.window())

        add_folder_action = QAction("Add Folder", self)
        add_folder_action.triggered.connect(lambda: self.add_subfolder(item))
        menu.addAction(add_folder_action)

        add_file_action = QAction("Add File", self)
        add_file_action.triggered.connect(lambda: self.add_file_to_folder(item))
        menu.addAction(add_file_action)

        delete_action = QAction("Delete", self)
        delete_action.triggered.connect(lambda: self.delete_path(path))
        menu.addAction(delete_action)

        menu.exec(self.tree.viewport().mapToGlobal(pos))

    def on_list_context_menu(self, pos):
        item = self.list_widget.itemAt(pos)
        if not item:
            return

        path = item.data(Qt.ItemDataRole.UserRole)
        if not isinstance(path, Path):
            return

        menu = QMenu(self.window())

        if path.is_file() and path.is_relative_to(self.assets_root):
            rel = path.relative_to(self.assets_root)
            if rel not in self.folder_map["__favorites__"]:
                fav_action = QAction("Add to Favorites", self)
                fav_action.triggered.connect(lambda: self.add_file_to_favorites(path))
                menu.addAction(fav_action)

        delete_action = QAction("Delete", self)
        delete_action.triggered.connect(lambda: self.delete_path(path))
        menu.addAction(delete_action)

        menu.exec(self.list_widget.viewport().mapToGlobal(pos))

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

    def delete_path(self, path: Path):
        if path == self.assets_root:
            return

        reply = QMessageBox.question(
            self,
            "Confirm Delete",
            f"Delete '{path.name}'?\nThis cannot be undone.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.Cancel,
        )
        if reply != QMessageBox.StandardButton.Yes:
            return

        if path.is_dir():
            shutil.rmtree(path)
            self.folder_map["__favorites__"] = [
                p
                for p in self.folder_map["__favorites__"]
                if not (self.assets_root / p).is_relative_to(path)
            ]
        else:
            path.unlink()
            rel = path.relative_to(self.assets_root)
            if rel in self.folder_map["__favorites__"]:
                self.folder_map["__favorites__"].remove(rel)

        self.reload()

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

    def add_subfolder(self, parent_item):
        name, ok = QInputDialog.getText(self, "Create Folder", "Folder Name:")
        if not ok or not name.strip():
            return

        parent_path = self.get_item_path(parent_item)
        if not parent_path:
            return

        new_path = parent_path / name.strip()
        if new_path.exists():
            QMessageBox.warning(self, "Exists", "Folder already exists")
            return

        new_path.mkdir(parents=True)
        child_item = QTreeWidgetItem([name.strip()])
        child_item.setIcon(0, QIcon.fromTheme("folder"))
        parent_item.addChild(child_item)
        self.tree.setCurrentItem(child_item)
        self.on_tree_item_clicked(child_item, 0)

    def add_file_to_folder(self, parent_item):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Add File", "", "Mesh Files (*.stl *.obj)"
        )
        if not file_path:
            return

        src = Path(file_path)
        dest_folder = self.get_item_path(parent_item)
        if not dest_folder:
            return

        dest = dest_folder / src.name
        if dest.exists():
            QMessageBox.warning(self, "Exists", "File already exists")
            return

        dest.write_bytes(src.read_bytes())
        self.on_tree_item_clicked(parent_item, 0)

    def add_file_to_favorites(self, file_path):
        rel_path = file_path.relative_to(self.assets_root)
        if rel_path not in self.folder_map["__favorites__"]:
            self.folder_map["__favorites__"].append(rel_path)
        self.tree.setCurrentItem(self.favorites_root_item)
        self.on_tree_item_clicked(self.favorites_root_item, 0)

    def _load_assets_folder(self, folder, parent_item):
        for child in folder.iterdir():
            if child.is_dir():
                item = QTreeWidgetItem([child.name])
                item.setIcon(0, QIcon.fromTheme("folder"))
                parent_item.addChild(item)
                self._load_assets_folder(child, item)
