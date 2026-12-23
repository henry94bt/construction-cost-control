"""Genera obras FICTICIAS. Ninguna empresa, obra ni cifra es real."""

from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
ISLAS = ["Gran Canaria", "Tenerife", "Lanzarote", "Fuerteventura", "La Palma"]
# Tipo de obra y presupuesto habitual, en euros (inventado).
TIPOS = {
    "Vivienda": (3_000_000, 12_000_000),
    "Reforma": (300_000, 2_000_000),
    "Urbanización": (900_000, 3_000_000),
    "Energía": (4_000_000, 18_000_000),
    "Industrial": (700_000, 8_000_000),
}


def generar(n: int = 40, semilla: int = 7) -> pd.DataFrame:
    azar = np.random.default_rng(semilla)
    filas = []
    for i in range(1, n + 1):
        tipo = str(azar.choice(list(TIPOS)))
        presupuesto = round(int(azar.integers(*TIPOS[tipo])), -3)
        terminada = azar.random() < 0.5
        avance = 1.0 if terminada else round(float(azar.uniform(0.15, 0.95)), 2)
        # Casi todas se desvían poco; una de cada ocho, mucho.
        desvio = azar.uniform(0.2, 0.6) if azar.random() < 0.125 else azar.normal(0.02, 0.06)
        filas.append(
            {
                "obra": f"Obra {i:02d}",
                "isla": str(azar.choice(ISLAS)),
                "tipo": tipo,
                "estado": "Finalizada" if terminada else "En curso",
                "presupuesto": presupuesto,
                "avance": avance,
                "gasto": round(presupuesto * avance * (1 + desvio), 2),
            }
        )
    return pd.DataFrame(filas)


if __name__ == "__main__":
    destino = RAIZ / "data" / "obras.csv"
    generar().to_csv(destino, index=False, lineterminator="\n")
    print(f"Escrito {destino}")
