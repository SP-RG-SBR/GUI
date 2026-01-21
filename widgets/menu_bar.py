from PySide6.QtGui import QAction, QKeySequence
from PySide6.QtWidgets import QMenu, QMenuBar


class AppMenuBar(QMenuBar):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)

        self.file_menu = self._create_file_menu()
        self.edit_menu = self._create_edit_menu()
        self.view_menu = self._create_view_menu()
        self.help_menu = self._create_help_menu()

    def _create_file_menu(self) -> QMenu:
        menu = self.addMenu("File")

        menu.addAction(QAction("New", self, shortcut=QKeySequence.New))
        menu.addAction(QAction("Open", self, shortcut=QKeySequence.Open))
        menu.addAction(QAction("Save", self, shortcut=QKeySequence.Save))
        menu.addSeparator()
        menu.addAction(QAction("Exit", self, shortcut=QKeySequence.Quit))

        return menu

    def _create_edit_menu(self) -> QMenu:
        menu = self.addMenu("Edit")

        menu.addAction(QAction("Undo", self, shortcut=QKeySequence.Undo))
        menu.addAction(QAction("Redo", self, shortcut=QKeySequence.Redo))
        menu.addSeparator()
        menu.addAction(QAction("Cut", self, shortcut=QKeySequence.Cut))
        menu.addAction(QAction("Copy", self, shortcut=QKeySequence.Copy))
        menu.addAction(QAction("Paste", self, shortcut=QKeySequence.Paste))

        return menu

    def _create_view_menu(self) -> QMenu:
        return self.addMenu("View")

    def _create_help_menu(self) -> QMenu:
        menu = self.addMenu("Help")
        menu.addAction(QAction("About", self))
        return menu
