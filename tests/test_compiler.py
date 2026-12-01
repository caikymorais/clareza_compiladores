import contextlib
import io
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from compilar import compile_source
from clareza.model import CompileError


class CompilerTests(unittest.TestCase):
    def run_program(self, source):
        code, *_ = compile_source(source)
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            exec(compile(code, "<gerado>", "exec"), {})
        return output.getvalue()

    def assert_error(self, source, phase):
        with self.assertRaisesRegex(CompileError, phase):
            compile_source(source)

    def test_precedence_and_associativity(self):
        self.assertEqual(self.run_program("mostre(2 + 3 * 4, (2 + 3) * 4, 10 - 3 - 2);"),
                         "14 20 5\n")

    def test_numeric_operators(self):
        self.assertEqual(self.run_program("mostre(-2, 7 / 2, 7 % 2, 01, 1.5 * 2);"),
                         "-2 3.5 1 1 3.0\n")

    def test_boolean_precedence_and_short_circuit(self):
        self.assertEqual(self.run_program(
            "mostre(verdadeiro ou falso e falso, nao falso, falso e (1 / 0 > 0));"),
            "True True False\n")

    def test_strings_comments_and_escapes(self):
        self.assertEqual(self.run_program('// comentário\nmostre("Olá" + "!", "a\\nb");'),
                         "Olá! a\nb\n")

    def test_loop_and_both_branches(self):
        self.assertEqual(self.run_program('''
            var n: numero = 0;
            enquanto (n < 3) {
                se (n == 1) { mostre("um"); } senao { mostre(n); }
                n = n + 1;
            }
        '''), "0\num\n2\n")

    def test_shadowing_and_symbol_table(self):
        source = 'var x: numero = 1; se (verdadeiro) { var x: texto = "local"; mostre(x); } mostre(x);'
        self.assertEqual(self.run_program(source), "local\n1\n")
        symbols = compile_source(source)[3]
        self.assertEqual([(s.name, s.type, s.scope) for s in symbols],
                         [("x", "numero", 0), ("x", "texto", 1)])
        self.assertNotEqual(symbols[0].target, symbols[1].target)

    def test_python_names_do_not_collide(self):
        self.assertEqual(self.run_program('var print: numero = 3; var class: numero = 2; mostre(print + class);'), "5\n")

    def test_empty_program_and_blocks(self):
        self.assertEqual(self.run_program(""), "")
        self.assertEqual(self.run_program("se (falso) {} senao {} enquanto (falso) {}"), "")

    def test_lexical_errors(self):
        for source in ('mostre(@);', 'mostre("aberto);', 'mostre("\\q");'):
            with self.subTest(source=source):
                self.assert_error(source, "Léxico")

    def test_syntax_errors(self):
        for source in ('var x: numero = 2', 'se (verdadeiro) {', 'mostre();',
                       'mostre(1 + );', 'var x: outro = 1;', 'senao {}'):
            with self.subTest(source=source):
                self.assert_error(source, "Sintático")

    def test_semantic_errors(self):
        cases = [
            'mostre(x);', 'var x: numero = x;',
            'var x: numero = 1; var x: numero = 2;',
            'var x: numero = "a";', 'var x: numero = 1; x = falso;',
            'se (1) {}', 'enquanto ("sim") {}',
            'mostre(1 + "a");', 'mostre(verdadeiro + 1);',
            'mostre(1 == "1");', 'mostre(nao 1);', 'mostre(-"a");',
            'mostre(1 e 2);', 'mostre("a" < "b");',
            'se (verdadeiro) { var x: numero = 1; } mostre(x);'
        ]
        for source in cases:
            with self.subTest(source=source):
                self.assert_error(source, "Semântico")

    def test_error_position(self):
        self.assert_error('// teste\nmostre(y);', 'Semântico em 2:8')

    def test_full_example(self):
        source = Path("exemplos/estudos.cla").read_text(encoding="utf-8")
        self.assertEqual(self.run_program(source),
            "Planejamento de estudos\nTotal de horas: 10\nMeta atingida!\n"
            + "".join(f"Dia {n} - horas: 2\n" for n in range(1, 6)))

    def test_cli_success_and_failure(self):
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "resultado.py"
            command = [sys.executable, "compilar.py", "exemplos/estudos.cla", "-o", str(output)]
            result = subprocess.run(command, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue(output.exists())
            before = output.read_bytes()
            command[2] = "exemplos/erro_semantico.cla"
            result = subprocess.run(command, capture_output=True)
            self.assertEqual(result.returncode, 1)
            self.assertEqual(output.read_bytes(), before)
            output.unlink()
            result = subprocess.run(command, capture_output=True)
            self.assertEqual(result.returncode, 1)
            self.assertFalse(output.exists())

    def test_cli_protects_input(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "entrada.cla"
            source.write_text("mostre(1);", encoding="utf-8")
            result = subprocess.run([sys.executable, "compilar.py", str(source), "-o", str(source)],
                                    capture_output=True)
            self.assertEqual(result.returncode, 1)
            self.assertEqual(source.read_text(encoding="utf-8"), "mostre(1);")


if __name__ == "__main__":
    unittest.main()
