import sys

from PySide6.QtWidgets import QApplication, QStyleFactory
from qt_material import apply_stylesheet

from widgets.main_window import MainWindow


def create_app() -> QApplication:
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)

    app.setStyle(QStyleFactory.create("Fusion"))

    # Light themes require invert_second
    extra = {"density_scale": "-2"}
    apply_stylesheet(app, theme="dark_red.xml", extra=extra)

    return app


def main() -> int:
    app = create_app()

    window = MainWindow()
    window.show()

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
