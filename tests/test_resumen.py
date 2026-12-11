from decimal import Decimal

from gestor_gastos.models import Movimiento
from gestor_gastos.resumen import calcular_resumen


def test_calcular_resumen_con_precision_decimal() -> None:
    movimientos = [
        Movimiento(
            fecha_movimiento="2026-12-03",
            tipo="INGRESO",
            monto=Decimal("100000.25"),
            categoria="Operación",
            metodo_pago="Nequi",
            cuenta_origen="Nequi",
        ),
        Movimiento(
            fecha_movimiento="2026-12-03",
            tipo="GASTO",
            monto=Decimal("35000.10"),
            categoria="Transporte",
            metodo_pago="Efectivo",
            cuenta_origen="Billetera",
        ),
        Movimiento(
            fecha_movimiento="2026-12-03",
            tipo="GASTO",
            monto=Decimal("15000.05"),
            categoria="Alimentación",
            metodo_pago="Nequi",
            cuenta_origen="Nequi",
        ),
    ]

    resumen = calcular_resumen(movimientos)

    assert resumen.total_ingresos == Decimal("100000.25")
    assert resumen.total_gastos == Decimal("50000.15")
    assert resumen.balance_neto == Decimal("50000.10")


def test_calcular_resumen_desglosa_y_ordena_por_categoria() -> None:
    movimientos = [
        Movimiento(
            fecha_movimiento="2026-12-01",
            tipo="GASTO",
            monto=Decimal("18000"),
            categoria="Transporte",
            metodo_pago="Efectivo",
            cuenta_origen="Billetera",
        ),
        Movimiento(
            fecha_movimiento="2026-12-02",
            tipo="GASTO",
            monto=Decimal("42000"),
            categoria="Alimentación",
            metodo_pago="Nequi",
            cuenta_origen="Cuenta_Principal",
        ),
        Movimiento(
            fecha_movimiento="2026-12-03",
            tipo="GASTO",
            monto=Decimal("12000"),
            categoria="Transporte",
            metodo_pago="Efectivo",
            cuenta_origen="Billetera",
        ),
        Movimiento(
            fecha_movimiento="2026-12-04",
            tipo="INGRESO",
            monto=Decimal("190000"),
            categoria="Operación",
            metodo_pago="Transferencia",
            cuenta_origen="Bancolombia",
        ),
    ]

    resumen = calcular_resumen(movimientos)

    assert resumen.gastos_por_categoria == {
        "Alimentación": Decimal("42000"),
        "Transporte": Decimal("30000"),
    }
    assert resumen.ingresos_por_categoria == {
        "Operación": Decimal("190000"),
    }
