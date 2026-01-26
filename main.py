import sys

from PySide6.QtWidgets import QApplication, QStyleFactory
from qt_material import apply_stylesheet

from model.project import get_project
from widgets.main_window import MainWindow
from widgets.project_dialog import ProjectDialog


def create_app() -> QApplication:
    """Create the QApplication with dark theme."""
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)

    app.setStyle(QStyleFactory.create("Fusion"))

    extra = {"density_scale": "-2"}
    apply_stylesheet(app, theme="dark_red.xml", extra=extra)

    return app


def main() -> int:
    app = create_app()

    project_dialog = ProjectDialog()
    if not project_dialog.exec():
        return 0

    if get_project() is None:
        return 0

    window = MainWindow()
    window.show()

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
