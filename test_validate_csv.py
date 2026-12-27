import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from validate_csv import cnpj_error


ROOT = Path(__file__).resolve().parent


def run(file, *options, script="validate_csv.py"):
    return subprocess.run(
        [sys.executable, str(ROOT / script), str(file), *options],
        capture_output=True, text=True,
    )


class ValidateCsvTest(unittest.TestCase):
    def test_valid_and_invalid_examples(self):
        valid = run(ROOT / "examples/valid.csv")
        self.assertEqual(valid.returncode, 0, valid.stderr)
        self.assertIn("3 record(s) checked, 0 with errors", valid.stdout)

        invalid = run(ROOT / "examples/invalid.csv")
        self.assertEqual(invalid.returncode, 1)
        self.assertIn("5 record(s) checked, 5 with errors", invalid.stdout)
        self.assertIn("Line 3: the check digits are wrong", invalid.stderr)
        self.assertNotIn("12ABC34501DE36", invalid.stderr)

    def test_bom_comma_custom_column_and_line_break_in_a_field(self):
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / "export.csv"
            file.write_text(
                'ID,CNPJ,Note\r\n1,"00123456000149","a line, with a comma\r\nand a break"\r\n',
                encoding="utf-8-sig",
            )
            before = file.read_bytes()
            result = run(file, "--column", "CNPJ", "--delimiter", ",")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(file.read_bytes(), before)

    def test_the_first_command_and_options_still_work(self):
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / "export.csv"
            file.write_text("ID,CNPJ\n1,00123456000149\n", encoding="utf-8")
            result = run(file, "--coluna", "CNPJ", "--delimitador", ",", script="validar_csv.py")
            self.assertEqual(result.returncode, 0, result.stderr)

    def test_a_file_that_is_not_usable_does_not_pass(self):
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / "export.csv"
            self.assertEqual(run(file).returncode, 2)
            for content in (b"cnpj;cnpj\n", b"cnpj\n", b'cnpj\n"12ABC34501DE35\n', b"cnpj\n\xff\n"):
                with self.subTest(content=content):
                    file.write_bytes(content)
                    self.assertEqual(run(file).returncode, 2)

    def test_characters_and_mask_are_checked_before_the_mask_is_removed(self):
        self.assertIsNone(cnpj_error(" 12.abc.345/01de-35 "))
        self.assertEqual(cnpj_error("12ABC34501DÉ35"), "the format is not valid")
        self.assertEqual(cnpj_error("12ABC345/01DE35"), "the format is not valid")
        self.assertEqual(cnpj_error("00000000000000"), "all the digits are the same")


if __name__ == "__main__":
    unittest.main()
