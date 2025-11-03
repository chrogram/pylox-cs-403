from abc import ABC, abstractmethod
from typing import List

class LoxCallable(ABC):
    @abstractmethod
    def arity(self) -> int:
        """Returns the number of arguments the callable expects."""
        pass

    @abstractmethod
    def call(self, interpreter, arguments: List[object]) -> object:
        """Executes the callable's logic."""
        pass