"""Lee los eventos históricos publicados por el ejercicio de Redpanda."""
import argparse
import json

from kafka import KafkaConsumer

from productor import TOPICO


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--broker", default="localhost:9092")
    args = parser.parse_args()
    consumidor = KafkaConsumer(TOPICO, bootstrap_servers=args.broker,
                               auto_offset_reset="earliest", consumer_timeout_ms=5000)
    ids = set()
    try:
        for mensaje in consumidor:
            evento = json.loads(mensaje.value.decode("utf-8"))
            if evento["id"] not in ids:
                print(evento)
                ids.add(evento["id"])
    finally:
        consumidor.close()
    print("Cantones-día distintos:", len(ids))


if __name__ == "__main__":
    main()
