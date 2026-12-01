from dataclasses import dataclass
from .model import CompileError


@dataclass
class Symbol:
    name: str
    type: str
    scope: int
    line: int
    target: str


class Analyzer:
    def __init__(self):
        self.scopes = [{}]
        self.scope_ids = [0]
        self.next_scope = 1
        self.symbols = []

    def error(self, node, message):
        raise CompileError("Semântico", node.token, message)

    def resolve(self, node):
        for scope in reversed(self.scopes):
            if node.token.value in scope:
                node.symbol = scope[node.token.value]
                return node.symbol
        self.error(node, f"variável {node.token.value!r} não declarada")

    def check(self, node):
        if node.kind in ("program", "block"):
            if node.kind == "block":
                self.scopes.append({})
                self.scope_ids.append(self.next_scope)
                self.next_scope += 1
            for child in node.children:
                self.check(child)
            if node.kind == "block":
                self.scopes.pop()
                self.scope_ids.pop()
        elif node.kind == "declare":
            name = node.token.value
            if name in self.scopes[-1]:
                self.error(node, f"variável {name!r} já declarada neste escopo")
            actual = self.expression(node.children[0])
            if actual != node.value:
                self.error(node, f"{name!r} exige {node.value}, recebeu {actual}")
            symbol = Symbol(name, node.value, self.scope_ids[-1], node.token.line,
                            f"v_{len(self.symbols)}_{name}")
            self.scopes[-1][name] = symbol
            self.symbols.append(symbol)
            node.symbol = symbol
        elif node.kind == "assign":
            symbol = self.resolve(node)
            actual = self.expression(node.children[0])
            if actual != symbol.type:
                self.error(node, f"{symbol.name!r} exige {symbol.type}, recebeu {actual}")
        elif node.kind == "print":
            for child in node.children:
                self.expression(child)
        elif node.kind in ("if", "while"):
            if self.expression(node.children[0]) != "logico":
                self.error(node, "condição precisa ser do tipo logico")
            for child in node.children[1:]:
                self.check(child)
        return self.symbols

    def expression(self, node):
        literals = {"number": "numero", "string": "texto", "bool": "logico"}
        if node.kind in literals:
            return literals[node.kind]
        if node.kind == "name":
            return self.resolve(node).type
        if node.kind == "unary":
            required = "numero" if node.value == "-" else "logico"
            if self.expression(node.children[0]) != required:
                self.error(node, f"operador {node.value!r} exige {required}")
            return required
        left, right = [self.expression(child) for child in node.children]
        op = node.value
        if op == "+" and left == right == "texto":
            return "texto"
        if op in ("+", "-", "*", "/", "%") and left == right == "numero":
            return "numero"
        if op in ("<", "<=", ">", ">=") and left == right == "numero":
            return "logico"
        if op in ("==", "!=") and left == right:
            return "logico"
        if op in ("e", "ou") and left == right == "logico":
            return "logico"
        self.error(node, f"operador {op!r} incompatível com {left} e {right}")
