from collections.abc import Iterable
from dataclasses import dataclass, field
from decimal import Decimal

from gestor_gastos.models import Movimiento


@dataclass
class ResumenFinanciero:
    total_ingresos: Decimal
    total_gastos: Decimal
    balance_neto: Decimal
    gastos_por_categoria: dict[str, Decimal] = field(default_factory=dict)
    ingresos_por_categoria: dict[str, Decimal] = field(default_factory=dict)


def _ordenar_por_monto_desc(desglose: dict[str, Decimal]) -> dict[str, Decimal]:
    return dict(sorted(desglose.items(), key=lambda par: par[1], reverse=True))


def calcular_resumen(movimientos: Iterable[Movimiento]) -> ResumenFinanciero:
    total_ingresos = Decimal(0)
    total_gastos = Decimal(0)
    gastos_por_categoria: dict[str, Decimal] = {}
    ingresos_por_categoria: dict[str, Decimal] = {}

    for mov in movimientos:
        categoria = mov.categoria.strip()
        if mov.tipo == "INGRESO":
            total_ingresos += mov.monto
            ingresos_por_categoria[categoria] = (
                ingresos_por_categoria.get(categoria, Decimal(0)) + mov.monto
            )
        elif mov.tipo == "GASTO":
            total_gastos += mov.monto
            gastos_por_categoria[categoria] = (
                gastos_por_categoria.get(categoria, Decimal(0)) + mov.monto
            )

    balance_neto = total_ingresos - total_gastos
    return ResumenFinanciero(
        total_ingresos=total_ingresos,
        total_gastos=total_gastos,
        balance_neto=balance_neto,
        gastos_por_categoria=_ordenar_por_monto_desc(gastos_por_categoria),
        ingresos_por_categoria=_ordenar_por_monto_desc(ingresos_por_categoria),
    )
