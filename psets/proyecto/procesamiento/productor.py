"""Publica una fila histórica de ejemplo de la OBT, sin datos personales."""
import argparse
import csv
import json
from pathlib import Path

from kafka import KafkaProducer

TOPICO = "ecu911-volumen-diario"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--broker", default="localhost:9092")
    parser.add_argument("--entrada", type=Path, default=Path(__file__).resolve().parents[3] /
                        "laboratorios/data/obt_emergencias_muestra_6_meses.csv")
    args = parser.parse_args()
    with args.entrada.open(encoding="utf-8", newline="") as archivo:
        fila = next(csv.DictReader(archivo))
    evento = {
        "id": f"{fila['cod_canton']}/{fila['fecha']}",
        "canton": fila["cod_canton"],
        "fecha": fila["fecha"],
        "emergencias": int(fila["n_emergencias"]),
    }
    productor = KafkaProducer(bootstrap_servers=args.broker)
    try:
        productor.send(TOPICO, key=evento["id"].encode(), value=json.dumps(evento).encode()).get(timeout=10)
        print(json.dumps(evento))
    finally:
        productor.close()


if __name__ == "__main__":
    main()
