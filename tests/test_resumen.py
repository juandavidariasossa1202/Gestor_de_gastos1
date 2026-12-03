from decimal import Decimal

from gestor_gastos.models import Movimiento
from gestor_gastos.resumen import calcular_resumen


def test_calcular_resumen_con_precision_decimal() -> None:
    movimientos = [
        Movimiento(
            fecha_movimiento="2026-12-03",
            tipo="INGRESO",
            monto="100000.25",
            categoria="Operación",
            metodo_pago="Nequi",
            cuenta_origen="Nequi",
        ),
        Movimiento(
            fecha_movimiento="2026-12-03",
            tipo="GASTO",
            monto="35000.10",
            categoria="Transporte",
            metodo_pago="Efectivo",
            cuenta_origen="Billetera",
        ),
        Movimiento(
            fecha_movimiento="2026-12-03",
            tipo="GASTO",
            monto="15000.05",
            categoria="Alimentación",
            metodo_pago="Nequi",
            cuenta_origen="Nequi",
        ),
    ]

    resumen = calcular_resumen(movimientos)

    assert resumen.total_ingresos == Decimal("100000.25")
    assert resumen.total_gastos == Decimal("50000.15")
    assert resumen.balance_neto == Decimal("50000.10")
