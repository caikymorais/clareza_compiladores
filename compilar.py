"""Interface de linha de comando e função de compilação reutilizável."""
import argparse
from pathlib import Path
import sys
from clareza.lexer import tokenize
from clareza.parser import Parser
from clareza.semantic import Analyzer
from clareza.codegen import Generator
from clareza.model import CompileError


def compile_source(source):
    tokens = tokenize(source)
    tree = Parser(tokens).parse()
    symbols = Analyzer().check(tree)
    return Generator().generate(tree), tokens, tree, symbols


def main():
    parser = argparse.ArgumentParser(description="Compila Clareza (.cla) para Python (.py)")
    parser.add_argument("entrada", type=Path)
    parser.add_argument("-o", "--saida", type=Path)
    parser.add_argument("--tokens", action="store_true")
    parser.add_argument("--arvore", action="store_true")
    parser.add_argument("--simbolos", action="store_true")
    args = parser.parse_args()
    output = args.saida or args.entrada.with_suffix(".py")
    try:
        if output.resolve() == args.entrada.resolve():
            raise ValueError("a saída não pode sobrescrever o arquivo de entrada")
        code, tokens, tree, symbols = compile_source(args.entrada.read_text(encoding="utf-8-sig"))
        if args.tokens:
            for token in tokens:
                print(f"{token.line}:{token.column}\t{token.kind}\t{token.value!r}")
        if args.arvore:
            print(tree.tree())
        if args.simbolos:
            print("NOME\tTIPO\tESCOPO\tLINHA\tNOME GERADO")
            for s in symbols:
                print(f"{s.name}\t{s.type}\t{s.scope}\t{s.line}\t{s.target}")
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(code, encoding="utf-8")
        print(f"Compilação concluída: {output}")
        return 0
    except (CompileError, OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
