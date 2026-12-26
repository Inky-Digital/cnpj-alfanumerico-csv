# Alphanumeric CNPJ validator for CSV files

[Português](README.pt-BR.md)

A CNPJ is the tax ID of a Brazilian company. It used to have only digits. The new format also accepts letters, for example `12ABC34501DE35`.

This can break ERP imports and exports. A system may reject the letters, remove leading zeros, or turn the value into scientific notation. This command-line tool finds these problems in a CSV file.

## How to run

You need Python 3.9 or newer. There is nothing else to install.

```sh
git clone https://github.com/Inky-Digital/cnpj-alfanumerico-csv.git
cd cnpj-alfanumerico-csv
python3 validar_csv.py exemplos/cadastros-validos.csv
```

The program messages are in Portuguese:

```text
3 registro(s) conferido(s), 0 com erro.
```

This means "3 records checked, 0 with errors". To see the errors, run it with the invalid example:

```sh
python3 validar_csv.py exemplos/cadastros-com-erros.csv
```

### Options

| Option | Default | Description |
| --- | --- | --- |
| `--coluna` | `cnpj` | Name of the CNPJ column |
| `--delimitador` | `;` | Field separator: `;` or `,` |

### Exit codes

| Code | Meaning |
| --- | --- |
| `0` | All records are valid |
| `1` | At least one record is invalid |
| `2` | The file or the options are not usable |

## How it works

1. Read the CSV file as UTF-8, with or without BOM.
2. Check the format, with or without the full mask (`12.ABC.345/01DE-35`).
3. Calculate the two check digits (modulo 11) and compare them with the value.
4. Print the line number and the reason for each error.

The original file is never changed.

## Testing an ERP import and export

1. Import `exemplos/cadastros-validos.csv` into a test environment. Keep the CNPJ column as text.
2. Export the records and run the validator on the new file.
3. Compare each CNPJ with the original value. A different CNPJ can also have valid check digits.
4. Import `exemplos/cadastros-com-erros.csv` and check that the system reports the errors.

## Tests

```sh
python3 -m unittest -v
```

The tests cover valid and invalid files, BOM, custom columns, line breaks inside a field, broken CSV files, and masks.

## Decisions

- **Standard library only.** The tool runs on any machine with Python, without an install step.
- **CNPJ values are not printed.** Errors show only the line number and the reason, so company data does not go to logs.
- **Different exit codes for bad data and bad files.** A script or a CI job can handle each case.

## Limitations

- It checks the format and the check digits. It does not check if the company exists or is active.
- It reads only UTF-8 files, separated by `;` or `,`.
- The messages and the options are in Portuguese.

## References

- [Official calculation guide from Receita Federal (Portuguese)](https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/documentos-tecnicos/cnpj/manual-dv-cnpj.pdf/view)
- [Guide to test alphanumeric CNPJ in CSV imports (Portuguese)](https://inkydigital.com.br/blog/cnpj-alfanumerico-csv)

## License

[MIT](LICENSE)
