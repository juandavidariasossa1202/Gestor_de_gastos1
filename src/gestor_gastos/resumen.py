from dataclasses import dataclass
from decimal import Decimal

from gestor_gastos.models import Movimiento


@dataclass
class ResumenFinanciero:
    total_ingresos: Decimal
    total_gastos: Decimal
    balance_neto: Decimal


def calcular_resumen(movimientos: list[Movimiento]) -> ResumenFinanciero:
    total_ingresos = sum(
        (m.monto for m in movimientos if m.tipo == "INGRESO"),
        start=Decimal(0),
    )
    total_gastos = sum(
        (m.monto for m in movimientos if m.tipo == "GASTO"),
        start=Decimal(0),
    )
    balance_neto = total_ingresos - total_gastos
    return ResumenFinanciero(
        total_ingresos=total_ingresos,
        total_gastos=total_gastos,
        balance_neto=balance_neto,
    )
