#!/usr/bin/env python3
"""Prepara, valida e descreve o dataset usado pelo projeto.

Se ``data/data.csv`` não existir e um ZIP for informado (ou estiver no caminho
padrão), o dataset tabular é construído por ``prepare_rr_dataset.py``.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from prepare_rr_dataset import build_dataset
from src.read_data import read_data as load_data


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", default="data/data.csv", help="CSV tabular de entrada/saída")
    parser.add_argument(
        "--zip",
        default="data/raw/rri_data.zip",
        help="ZIP opcional com os CSVs de intervalos RR",
    )
    parser.add_argument("--sep", default=",", help="Separador do CSV tabular")
    args = parser.parse_args()

    data_path = Path(args.data)
    zip_path = Path(args.zip)
    if not data_path.exists():
        if not zip_path.exists():
            parser.error(
                f"{data_path} não existe. Informe um ZIP com --zip ou coloque os dados "
                f"em {zip_path}. Dados brutos não são versionados neste repositório."
            )
        data_path.parent.mkdir(parents=True, exist_ok=True)
        frame = build_dataset(zip_path, data_path)
        print(f"Dataset tabular criado em: {data_path} ({frame.shape[0]} registros)")

    dataset = load_data(data_path, sep=args.sep)
    print(f"Dataset: {dataset['name']}")
    print(f"Linhas completas: {dataset['n_complete_rows']}")
    print(f"Classes: {dataset['class_distribution']}")
    print(f"Features: {list(dataset['feature_names'])}")
    print("Validação concluída com sucesso.")


if __name__ == "__main__":
    main()
