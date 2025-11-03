# File: token.py

from dataclasses import dataclass
from typing import Any
from tokentype import TokenType

@dataclass
class LoxToken:
    """Data class representing a Lox token."""
    type: TokenType
    lexeme: str
    literal: Any
    line: int

    def __str__(self):
        return f"{self.type} {self.lexeme} {self.literal}"