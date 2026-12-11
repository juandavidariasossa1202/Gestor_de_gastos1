import csv
from decimal import Decimal

from gestor_gastos.exportador import ENCABEZADOS_CSV, exportar_movimientos_csv
from gestor_gastos.models import Movimiento


def test_exportar_movimientos_csv_crea_archivo_y_respeta_campos(tmp_path) -> None:
    ruta_salida = tmp_path / "subcarpeta" / "movimientos.csv"
    movimientos = [
        Movimiento(
            id=1,
            fecha_movimiento="2026-12-11",
            tipo="GASTO",
            monto=Decimal("28500.50"),
            moneda="COP",
            categoria="Alimentación",
            subcategoria="Almuerzo",
            metodo_pago="Nequi",
            cuenta_origen="Cuenta_Principal",
            descripcion="Menú del día",
            es_recurrente=False,
        )
    ]

    destino = exportar_movimientos_csv(movimientos, ruta_csv=ruta_salida)

    assert destino == ruta_salida
    assert destino.exists()

    with destino.open("r", newline="", encoding="utf-8-sig") as archivo:
        filas = list(csv.reader(archivo))

    assert filas[0] == ENCABEZADOS_CSV
    assert filas[1] == [
        "1",
        "2026-12-11",
        "GASTO",
        "28500.50",
        "COP",
        "Alimentación",
        "Almuerzo",
        "Nequi",
        "Cuenta_Principal",
        "Menú del día",
        "0",
    ]
