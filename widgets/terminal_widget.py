from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QTextCursor
from PySide6.QtWidgets import QPlainTextEdit

from typing import override
from commands.command_controller import CommandController
from model.project import get_project


class TerminalWidget(QPlainTextEdit):
    command_executed = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)

        self.current_directory = "~"
        self.prompt_suffix = " $ "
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
        self.set_current_directory(get_project().current_dir)
        self.insert_prompt()
        self.command_executed.connect(self.update)

    # -----------------------------
    # Prompt handling
    # -----------------------------
    def set_current_directory(self, path: str):
        """Set the directory displayed in the prompt."""
        self.current_directory = path

    @property
    def prompt(self) -> str:
        return f"{self.current_directory}{self.prompt_suffix}"

    def insert_prompt(self):
        self.appendPlainText("")
        self.insertPlainText(self.prompt)
        self.moveCursor(QTextCursor.MoveOperation.End)

    # -----------------------------
    # Key handling
    # -----------------------------
    def keyPressEvent(self, event):
        cursor = self.textCursor()

        prompt_len = len(self.prompt)

        # Prevent backspace if at prompt
        if event.key() == Qt.Key.Key_Backspace:
            if cursor.positionInBlock() <= prompt_len:
                return

        # Handle Enter key
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            self.handle_command()
            return

        # History navigation: Up arrow
        if event.key() == Qt.Key.Key_Up:
            if self.history_index == -1:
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
            if cursor.positionInBlock() <= prompt_len:
                return

        # Reset history index if user types
        if event.text():
            self.history_index = -1

        # Prevent clicking/dragging before prompt
        if cursor.positionInBlock() < prompt_len:
            cursor.movePosition(QTextCursor.MoveOperation.EndOfBlock)
            self.setTextCursor(cursor)

        super().keyPressEvent(event)

    # -----------------------------
    # Helpers
    # -----------------------------
    def _get_current_line_input(self):
        cursor = self.textCursor()
        block = cursor.block()
        text = block.text()

        prompt_len = len(self.prompt)
        if len(text) < prompt_len:
            return ""
        return text[prompt_len:]

    def _replace_current_line_input(self, new_text):
        cursor = self.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.StartOfBlock)
        cursor.movePosition(
            QTextCursor.MoveOperation.Right,
            QTextCursor.MoveMode.MoveAnchor,
            len(self.prompt),
        )
        cursor.movePosition(
            QTextCursor.MoveOperation.EndOfBlock,
            QTextCursor.MoveMode.KeepAnchor,
        )
        cursor.removeSelectedText()
        cursor.insertText(new_text)
        self.setTextCursor(cursor)

    @override
    def insertFromMimeData(self, source):
        if source.hasText():
            text = source.text()
            if "\n" in text or "\r" in text:
                lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")

                for i in range(len(lines) - 1):
                    line = lines[i]
                    self.insertPlainText(line)
                    self.handle_command()

                if lines[-1]:
                    self.insertPlainText(lines[-1])
                return

        super().insertFromMimeData(source)

    def handle_command(self):
        command_str = self._get_current_line_input().strip()
        self.moveCursor(QTextCursor.MoveOperation.End)

        if not command_str:
            self.insert_prompt()
            return

        if not self.history or self.history[-1] != command_str:
            self.history.append(command_str)
        self.history_index = -1

        success, result = self.controller.process_command(command_str)

        if not success:
            self.appendPlainText(f"Command failed to execute: {result}")
            self.insert_prompt()
        elif result == "__CLEAR__":
            self.clear()
            self.insert_prompt()
        elif result:
            self.appendPlainText(result)
            self.command_executed.emit()

        self.ensureCursorVisible()

    def update(self) -> None:
        project = get_project()
        self.set_current_directory(project.current_dir)
        self.insert_prompt()
