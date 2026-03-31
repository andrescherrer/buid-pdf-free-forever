#!/usr/bin/env python3
import argparse
import sys
from pathlib import Path

from pypdf import PdfWriter


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Junta varios arquivos PDF em um unico arquivo."
    )
    parser.add_argument(
        "inputs",
        nargs="+",
        help="Lista de PDFs de entrada na ordem desejada.",
    )
    parser.add_argument(
        "-o",
        "--output",
        required=True,
        help="Caminho do PDF de saida.",
    )
    return parser.parse_args()


def merge_pdfs(input_files: list[str], output_file: str) -> None:
    output_path = Path(output_file)
    if output_path.suffix.lower() != ".pdf":
        raise ValueError("O arquivo de saida deve ter extensao .pdf")

    writer = PdfWriter()

    for input_file in input_files:
        input_path = Path(input_file)
        if not input_path.exists():
            raise FileNotFoundError(f"Arquivo nao encontrado: {input_path}")
        if input_path.suffix.lower() != ".pdf":
            raise ValueError(f"Nao eh um PDF valido: {input_path}")
        writer.append(str(input_path))

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("wb") as out_file:
        writer.write(out_file)


def main() -> int:
    args = parse_args()
    try:
        merge_pdfs(args.inputs, args.output)
        print(f"PDF gerado com sucesso: {args.output}")
        return 0
    except (FileNotFoundError, ValueError) as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
