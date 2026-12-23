"""Ejecuta las consultas de sql/ sobre las obras."""

from pathlib import Path

import duckdb
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
UMBRAL = 15.0


def _sql(nombre: str) -> str:
    return (RAIZ / "sql" / f"{nombre}.sql").read_text(encoding="utf-8")


def conectar(obras: pd.DataFrame) -> duckdb.DuckDBPyConnection:
    con = duckdb.connect()
    con.register("origen", obras)
    con.execute("CREATE TABLE obras AS SELECT * FROM origen")
    con.execute(_sql("obras_prevision"))
    return con


def alertas(con: duckdb.DuckDBPyConnection, umbral: float = UMBRAL) -> pd.DataFrame:
    return con.execute(_sql("alertas"), {"umbral": umbral}).df()


def por_isla(con: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    return con.execute(_sql("por_isla")).df()


if __name__ == "__main__":
    con = conectar(pd.read_csv(RAIZ / "data" / "obras.csv"))
    pd.options.display.float_format = "{:,.1f}".format
    print("Por isla\n", por_isla(con).to_string(index=False))
    print(f"\nObras con más de un {UMBRAL:.0f} % de desvío previsto\n", alertas(con).to_string(index=False))
