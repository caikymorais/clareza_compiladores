class Generator:
    """Gera Python a partir da AST validada, sem interpretar a entrada."""
    def expression(self, node):
        if node.kind == "number":
            # Retira zeros iniciais, proibidos em inteiros Python.
            return repr(float(node.value)) if "." in node.value else str(int(node.value))
        if node.kind in ("string", "bool"):
            return repr(node.value)
        if node.kind == "name":
            return node.symbol.target
        if node.kind == "unary":
            op = "not " if node.value == "nao" else "-"
            return f"({op}{self.expression(node.children[0])})"
        op = {"e": "and", "ou": "or"}.get(node.value, node.value)
        return f"({self.expression(node.children[0])} {op} {self.expression(node.children[1])})"

    def statement(self, node, depth=0):
        pad = "    " * depth
        if node.kind in ("program", "block"):
            lines = []
            for child in node.children:
                lines.extend(self.statement(child, depth))
            return lines or [pad + "pass"]
        if node.kind in ("declare", "assign"):
            return [pad + node.symbol.target + " = " + self.expression(node.children[0])]
        if node.kind == "print":
            return [pad + "print(" + ", ".join(self.expression(c) for c in node.children) + ")"]
        keyword = "if" if node.kind == "if" else "while"
        lines = [pad + keyword + " " + self.expression(node.children[0]) + ":"]
        lines.extend(self.statement(node.children[1], depth + 1))
        if len(node.children) == 3:
            lines.append(pad + "else:")
            lines.extend(self.statement(node.children[2], depth + 1))
        return lines

    def generate(self, root):
        return "# Código gerado pelo compilador Clareza.\n" + "\n".join(self.statement(root)) + "\n"
