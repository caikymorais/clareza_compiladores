from dataclasses import dataclass, field
from typing import Any


@dataclass
class Token:
    kind: str
    value: str
    line: int
    column: int


class CompileError(Exception):
    def __init__(self, phase: str, token: Token, message: str):
        super().__init__(f"{phase} em {token.line}:{token.column}: {message}")


@dataclass
class Node:
    kind: str
    token: Token
    value: Any = None
    children: list = field(default_factory=list)
    # Preenchido pelo semântico para ligar usos à declaração correta.
    symbol: Any = field(default=None, repr=False)

    def tree(self, depth=0):
        label = self.kind + (f" {self.value}" if self.value is not None else "")
        return "\n".join(["  " * depth + label] +
                         [child.tree(depth + 1) for child in self.children])
