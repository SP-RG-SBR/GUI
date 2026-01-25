from PySide6.QtCore import Qt
from PySide6.QtGui import QTextCursor
from PySide6.QtWidgets import QPlainTextEdit

from commands.command_controller import CommandController


class TerminalWidget(QPlainTextEdit):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.prompt = ">>> "
        self.controller = CommandController()
        self.history = []
        self.history_index = -1
        self.current_input_buffer = ""

        self.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)

        # Set a monospaced font
        font = self.font()
        font.setFamily("Courier New")
        font.setPointSize(12)
        self.setFont(font)

        self.setStyleSheet("""
            QPlainTextEdit {
                background-color: #1e1e1e;
                color: #d4d4d4;
                border: none;
            }
        """)

        self.appendPlainText("Welcome to SBR Simulation Terminal")
        self.appendPlainText("Type 'help' for available commands.")
        self.insert_prompt()

    def insert_prompt(self):
        self.appendPlainText("")
        self.insertPlainText(self.prompt)
        self.moveCursor(QTextCursor.MoveOperation.End)

    def keyPressEvent(self, event):
        cursor = self.textCursor()

        # Prevent backspace if at prompt
        if event.key() == Qt.Key.Key_Backspace:
            if cursor.positionInBlock() <= len(self.prompt):
                return

        # Handle Enter key
        if event.key() == Qt.Key.Key_Return or event.key() == Qt.Key.Key_Enter:
            self.handle_command()
            return

        # History navigation: Up arrow
        if event.key() == Qt.Key.Key_Up:
            if self.history_index == -1:
                # Store current input before navigating away
                self.current_input_buffer = self._get_current_line_input()

            if self.history_index < len(self.history) - 1:
                self.history_index += 1
                self._replace_current_line_input(
                    self.history[-(self.history_index + 1)]
                )
            return

        # History navigation: Down arrow
        if event.key() == Qt.Key.Key_Down:
            if self.history_index > -1:
                self.history_index -= 1
                if self.history_index == -1:
                    self._replace_current_line_input(self.current_input_buffer)
                else:
                    self._replace_current_line_input(
                        self.history[-(self.history_index + 1)]
                    )
            return

        # Prevent moving cursor before prompt
        if event.key() == Qt.Key.Key_Left:
            if cursor.positionInBlock() <= len(self.prompt):
                return

        # Reset history index if user types
        if not event.text().isspace() and event.text():
            self.history_index = -1

        # Prevent clicking/dragging before prompt (basic protection)
        if cursor.positionInBlock() < len(self.prompt):
            cursor.movePosition(QTextCursor.MoveOperation.EndOfBlock)
            self.setTextCursor(cursor)

        super().keyPressEvent(event)

    def _get_current_line_input(self):
        cursor = self.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.StartOfBlock)
        line_text = self.document().findBlockByNumber(cursor.blockNumber()).text()
        if line_text.startswith(self.prompt):
            return line_text[len(self.prompt) :]
        return ""

    def _replace_current_line_input(self, new_text):
        cursor = self.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.StartOfBlock)
        cursor.movePosition(
            QTextCursor.MoveOperation.Right,
            QTextCursor.MoveMode.MoveAnchor,
            len(self.prompt),
        )
        cursor.movePosition(
            QTextCursor.MoveOperation.EndOfBlock, QTextCursor.MoveMode.KeepAnchor
        )
        cursor.removeSelectedText()
        cursor.insertText(new_text)
        self.setTextCursor(cursor)

    def handle_command(self):
        command_str = self._get_current_line_input().strip()

        # Move cursor to end before printing anything
        self.moveCursor(QTextCursor.MoveOperation.End)

        if not command_str:
            self.insert_prompt()
            return

        # Record history
        if not self.history or self.history[-1] != command_str:
            self.history.append(command_str)
        self.history_index = -1

        # Process via controller
        result = self.controller.process_command(command_str)

        if result == "__CLEAR__":
            self.clear()
        elif result:
            self.appendPlainText(result)

        self.insert_prompt()
        self.ensureCursorVisible()
