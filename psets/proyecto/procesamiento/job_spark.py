"""Calcula con Spark el mismo acumulado provincial revisado en DuckDB."""
import argparse
from pathlib import Path

from pyspark.sql import SparkSession, functions as F


def main():
    base = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser()
    parser.add_argument("--entrada", type=Path, default=base / "data/processed/emergencias.csv")
    parser.add_argument("--salida", type=Path, default=base / "data/processed/resumen_spark")
    args = parser.parse_args()
    spark = (
        SparkSession.builder.appName("ecu911-volumen-provincial").master("local[2]")
        .config("spark.sql.shuffle.partitions", "2").getOrCreate()
    )
    spark.sparkContext.setLogLevel("ERROR")
    try:
        datos = spark.read.option("header", True).csv(str(args.entrada))
        resumen = datos.groupBy("provincia").agg(
            F.sum(F.col("n_emergencias").cast("long")).alias("emergencias")
        ).orderBy(F.desc("emergencias"), "provincia")
        print("Filas:", datos.count())
        resumen.show(5, truncate=False)
        resumen.write.mode("overwrite").option("header", True).csv(str(args.salida))
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
