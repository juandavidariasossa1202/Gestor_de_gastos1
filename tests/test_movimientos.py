from decimal import Decimal

import pytest

from gestor_gastos.database import (
    conectar_bd,
    inicializar_bd,
    insertar_movimiento,
    listar_movimientos,
)
from gestor_gastos.models import Movimiento


def test_crear_movimiento_valido_convierte_monto_a_decimal() -> None:
    mov = Movimiento(
        fecha_movimiento="2026-12-03",
        tipo="gasto",
        monto="45500.50",
        categoria="Transporte",
        subcategoria="Gasolina",
        metodo_pago="Efectivo",
        cuenta_origen="Billetera",
        descripcion="Tanqueo diario",
    )
    assert mov.tipo == "GASTO"
    assert mov.monto == Decimal("45500.50")
    assert isinstance(mov.monto, Decimal)


def test_movimiento_rechaza_monto_cero_o_negativo() -> None:
    with pytest.raises(ValueError, match="mayor que cero"):
        Movimiento(
            fecha_movimiento="2026-12-03",
            tipo="GASTO",
            monto=Decimal(0),
            categoria="Alimentación",
            metodo_pago="Nequi",
            cuenta_origen="Nequi",
        )


def test_insertar_y_listar_en_sqlite(tmp_path) -> None:
    ruta_prueba = tmp_path / "test_gastos.db"
    conexion = conectar_bd(ruta_prueba)
    inicializar_bd(conexion)

    mov = Movimiento(
        fecha_movimiento="2026-12-03",
        tipo="INGRESO",
        monto=Decimal("185000.00"),
        categoria="Operación",
        metodo_pago="Transferencia",
        cuenta_origen="Bancolombia",
        descripcion="Liquidación jornada",
        es_recurrente=False,
    )

    guardado = insertar_movimiento(conexion, mov)
    assert guardado.id == 1

    registros = listar_movimientos(conexion)
    conexion.close()

    assert len(registros) == 1
    assert registros[0].monto == Decimal("185000.00")
    assert registros[0].categoria == "Operación"
