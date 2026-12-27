"""Check the format and the check digits of the CNPJs in a local CSV file."""

import argparse
import csv
import re
import sys
from pathlib import Path


CNPJ_WITHOUT_MASK = re.compile(r"[0-9A-Za-z]{12}[0-9]{2}")
CNPJ_WITH_MASK = re.compile(
    r"[0-9A-Za-z]{2}\.[0-9A-Za-z]{3}\.[0-9A-Za-z]{3}/[0-9A-Za-z]{4}-[0-9]{2}"
)
MASK = str.maketrans("", "", "./-")


def normalize(cnpj):
    cnpj = cnpj.strip()
    if CNPJ_WITHOUT_MASK.fullmatch(cnpj) or CNPJ_WITH_MASK.fullmatch(cnpj):
        return cnpj.translate(MASK).upper()
    return None


def check_digit(base):
    total = sum(
        (ord(character) - 48) * (2 + i % 8)
        for i, character in enumerate(reversed(base))
    )
    remainder = total % 11
    return str(0 if remainder < 2 else 11 - remainder)


def cnpj_error(value):
    if not value.strip():
        return "the CNPJ is empty"
    cnpj = normalize(value)
    if cnpj is None:
        return "the format is not valid"
    if len(set(cnpj)) == 1:
        return "all the digits are the same"
    base = cnpj[:12]
    first = check_digit(base)
    second = check_digit(base + first)
    if cnpj[12:] != first + second:
        return "the check digits are wrong"
    return None


def check_csv(path, column, delimiter):
    errors = total = 0
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.reader(file, delimiter=delimiter, strict=True)
        header = next(reader, [])
        if header.count(column) != 1:
            raise ValueError(f'the column "{column}" must appear once in the header')
        index = header.index(column)
        for row in reader:
            if not row:
                continue
            total += 1
            if len(row) != len(header):
                error = "the number of fields is different from the header"
            else:
                error = cnpj_error(row[index])
            if error:
                errors += 1
                print(f"Line {reader.line_num}: {error}.", file=sys.stderr)
    if not total:
        raise ValueError("the CSV file has no records")
    return total, errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path, help="CSV file in UTF-8")
    # The Portuguese names are the first ones that this tool had. They still work.
    parser.add_argument(
        "--column", "--coluna", default="cnpj", help="name of the CNPJ column (default: cnpj)"
    )
    parser.add_argument(
        "--delimiter", "--delimitador", choices=[",", ";"], default=";",
        help="field separator (default: semicolon)",
    )
    args = parser.parse_args()
    try:
        total, errors = check_csv(args.csv, args.column, args.delimiter)
    except UnicodeError:
        print("Error: the file must be in UTF-8.", file=sys.stderr)
        return 2
    except csv.Error:
        print("Error: the CSV file is broken, or a field is too long.", file=sys.stderr)
        return 2
    except OSError:
        print("Error: could not read the file.", file=sys.stderr)
        return 2
    except ValueError as error:
        print(f"Error: {error}.", file=sys.stderr)
        return 2
    print(f"{total} record(s) checked, {errors} with errors.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
