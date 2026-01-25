from abc import ABC, abstractmethod
from argparse import Namespace


class CommandHandler(ABC):
    def __init__(self, args: Namespace) -> None:
        self.args = args

    @abstractmethod
    def do(self) -> tuple[bool, str]:
        pass

    @abstractmethod
    def undo(self) -> tuple[bool, str]:
        pass
