import json
from .model import CompileError, Node

# Maior número = maior precedência. Operadores binários são associativos à esquerda.
PRECEDENCE = {"ou": 1, "e": 2, "==": 3, "!=": 3,
              "<": 4, "<=": 4, ">": 4, ">=": 4,
              "+": 5, "-": 5, "*": 6, "/": 6, "%": 6}


class Parser:
    """Descida recursiva para comandos; precedência crescente para expressões."""
    def __init__(self, tokens):
        self.tokens, self.index = tokens, 0

    @property
    def current(self):
        return self.tokens[self.index]

    def take(self, kind=None):
        token = self.current
        if kind is not None and token.kind != kind:
            raise CompileError("Sintático", token,
                               f"esperado {kind!r}; encontrado {token.value or 'fim do arquivo'!r}")
        self.index += 1
        return token

    def parse(self):
        root = Node("program", self.current)
        while self.current.kind != "EOF":
            root.children.append(self.statement())
        return root

    def block(self):
        node = Node("block", self.take("{"))
        while self.current.kind not in ("}", "EOF"):
            node.children.append(self.statement())
        self.take("}")
        return node

    def statement(self):
        token = self.current
        if token.kind == "var":
            self.take()
            name = self.take("ID")
            self.take(":")
            type_token = self.current
            if type_token.kind not in ("numero", "texto", "logico"):
                raise CompileError("Sintático", type_token, "esperado tipo numero, texto ou logico")
            self.take()
            self.take("=")
            node = Node("declare", name, type_token.kind, [self.expression()])
            self.take(";")
            return node
        if token.kind == "ID":
            self.take()
            self.take("=")
            node = Node("assign", token, children=[self.expression()])
            self.take(";")
            return node
        if token.kind == "mostre":
            self.take()
            self.take("(")
            args = [self.expression()]
            while self.current.kind == ",":
                self.take()
                args.append(self.expression())
            self.take(")")
            self.take(";")
            return Node("print", token, children=args)
        if token.kind in ("se", "enquanto"):
            self.take()
            self.take("(")
            condition = self.expression()
            self.take(")")
            body = self.block()
            node = Node("if" if token.kind == "se" else "while", token,
                        children=[condition, body])
            if token.kind == "se" and self.current.kind == "senao":
                self.take()
                node.children.append(self.block())
            return node
        raise CompileError("Sintático", token, "esperado declaração, atribuição, mostre, se ou enquanto")

    def expression(self, minimum=1):
        token = self.take()
        if token.kind in ("-", "nao"):
            left = Node("unary", token, token.kind, [self.expression(7)])
        elif token.kind == "(":
            left = self.expression()
            self.take(")")
        elif token.kind == "NUMBER":
            left = Node("number", token, token.value)
        elif token.kind == "STRING":
            # JSON decodifica somente os escapes permitidos pelo léxico.
            try:
                left = Node("string", token, json.loads(token.value))
            except ValueError:
                raise CompileError("Léxico", token, "texto contém caractere de controle inválido")
        elif token.kind in ("verdadeiro", "falso"):
            left = Node("bool", token, token.kind == "verdadeiro")
        elif token.kind == "ID":
            left = Node("name", token, token.value)
        else:
            raise CompileError("Sintático", token, "esperada expressão")
        while PRECEDENCE.get(self.current.kind, 0) >= minimum:
            op = self.take()
            right = self.expression(PRECEDENCE[op.kind] + 1)
            left = Node("binary", op, op.kind, [left, right])
        return left
