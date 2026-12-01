import re
from .model import CompileError, Token

KEYWORDS = set("var numero texto logico se senao enquanto mostre verdadeiro falso e ou nao".split())
PATTERN = re.compile(
    r'(?P<SPACE>[ \t\r]+)|(?P<NEWLINE>\n)|(?P<COMMENT>//[^\n]*)'
    r'|(?P<NUMBER>[0-9]+(?:\.[0-9]+)?)'
    r'|(?P<STRING>"(?:[^"\\\n\r]|\\["\\nrt])*")'
    r'|(?P<ID>[A-Za-z_][A-Za-z_0-9]*)'
    r'|(?P<OP>==|!=|<=|>=|[+*/%<>=!;:(){},-])'
)


def tokenize(source: str) -> list[Token]:
    """Varredura contígua: nenhum caractere inválido é silenciosamente pulado."""
    tokens = []
    pos, line, column = 0, 1, 1
    while pos < len(source):
        match = PATTERN.match(source, pos)
        if not match:
            raise CompileError("Léxico", Token("INVALID", source[pos], line, column),
                               f"caractere ou texto inválido: {source[pos]!r}")
        kind, value = match.lastgroup, match.group()
        if kind == "NEWLINE":
            line, column = line + 1, 1
        else:
            if kind not in ("SPACE", "COMMENT"):
                if kind == "OP" or (kind == "ID" and value in KEYWORDS):
                    kind = value
                tokens.append(Token(kind, value, line, column))
            column += len(value)
        pos = match.end()
    tokens.append(Token("EOF", "", line, column))
    return tokens
