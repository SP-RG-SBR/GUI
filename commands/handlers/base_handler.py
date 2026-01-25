from abc import ABC, abstractmethod


class CommandHandler(ABC):
    def __init__(self, args) -> None:
        self.args = args

    @abstractmethod
    def do(self) -> tuple[bool, str]:
        pass

    @abstractmethod
    def undo(self) -> tuple[bool, str]:
        pass
