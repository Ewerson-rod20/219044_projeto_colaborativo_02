#!/usr/bin/env python3
"""Resume resultados dos modelos e gera tabelas, gráficos e relatório Markdown."""

from __future__ import annotations

import argparse
from pathlib import Path

from generate_report import create_report, load


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default="results/model_results.json", help="JSON produzido por run_models.py")
    parser.add_argument("--output", default="reports/model_performance_report.md", help="Relatório Markdown de saída")
    args = parser.parse_args()

    input_path = Path(args.input)
    if not input_path.exists():
        parser.error(f"arquivo de resultados não encontrado: {input_path}")
    create_report(load(input_path), input_path, Path(args.output))
    print(f"Relatório salvo em: {args.output}")


if __name__ == "__main__":
    main()
