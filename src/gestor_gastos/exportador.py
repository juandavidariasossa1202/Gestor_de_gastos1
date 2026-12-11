import csv
from collections.abc import Iterable
from pathlib import Path

from gestor_gastos.models import Movimiento

ENCABEZADOS_CSV = [
    "id",
    "fecha_movimiento",
    "tipo",
    "monto",
    "moneda",
    "categoria",
    "subcategoria",
    "metodo_pago",
    "cuenta_origen",
    "descripcion",
    "es_recurrente",
]


def exportar_movimientos_csv(
    movimientos: Iterable[Movimiento],
    ruta_csv: str | Path = "data/movimientos.csv",
) -> Path:
    destino = Path(ruta_csv)
    destino.parent.mkdir(parents=True, exist_ok=True)

    with destino.open("w", newline="", encoding="utf-8-sig") as archivo:
        escritor = csv.writer(archivo)
        escritor.writerow(ENCABEZADOS_CSV)

        for mov in movimientos:
            escritor.writerow(
                [
                    mov.id if mov.id is not None else "",
                    mov.fecha_movimiento,
                    mov.tipo,
                    str(mov.monto),
                    mov.moneda,
                    mov.categoria,
                    mov.subcategoria if mov.subcategoria is not None else "",
                    mov.metodo_pago,
                    mov.cuenta_origen,
                    mov.descripcion if mov.descripcion is not None else "",
                    "1" if mov.es_recurrente else "0",
                ]
            )

    return destino
