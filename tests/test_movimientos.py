from decimal import Decimal

import pytest

from gestor_gastos.database import (
    actualizar_movimiento,
    conectar_bd,
    filtrar_movimientos,
    inicializar_bd,
    insertar_movimiento,
    listar_movimientos,
    obtener_movimiento_por_id,
    obtener_resumen_bd,
)
from gestor_gastos.models import (
    CATEGORIAS_GASTO,
    CATEGORIAS_INGRESO,
    Movimiento,
    resolver_categoria,
)


def test_crear_movimiento_valido_convierte_monto_a_decimal() -> None:
    mov = Movimiento(
        fecha_movimiento="2026-12-03",
        tipo="gasto",
        monto=Decimal("45500.50"),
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


def test_obtener_movimiento_por_id_existente_y_inexistente(tmp_path) -> None:
    ruta_prueba = tmp_path / "test_por_id.db"
    conexion = conectar_bd(ruta_prueba)
    inicializar_bd(conexion)

    guardado = insertar_movimiento(
        conexion,
        Movimiento(
            fecha_movimiento="2026-12-11",
            tipo="GASTO",
            monto=Decimal("22000.00"),
            categoria="Transporte",
            metodo_pago="Efectivo",
            cuenta_origen="Billetera",
            descripcion="Bus",
        ),
    )
    assert guardado.id is not None

    encontrado = obtener_movimiento_por_id(conexion, guardado.id)
    inexistente = obtener_movimiento_por_id(conexion, 9999)
    conexion.close()

    assert encontrado is not None
    assert encontrado.id == guardado.id
    assert encontrado.monto == Decimal("22000.00")
    assert encontrado.descripcion == "Bus"
    assert inexistente is None


def test_actualizar_movimiento_existente_y_errores(tmp_path) -> None:
    ruta_prueba = tmp_path / "test_actualizar.db"
    conexion = conectar_bd(ruta_prueba)
    inicializar_bd(conexion)

    guardado = insertar_movimiento(
        conexion,
        Movimiento(
            fecha_movimiento="2026-12-11",
            tipo="GASTO",
            monto=Decimal("15000.00"),
            categoria="Alimentación",
            metodo_pago="Nequi",
            cuenta_origen="Nequi",
            descripcion="Café",
        ),
    )
    assert guardado.id is not None

    guardado.monto = Decimal("19500.00")
    guardado.descripcion = "Café y pan"
    actualizado = actualizar_movimiento(conexion, guardado)
    recuperado = obtener_movimiento_por_id(conexion, guardado.id)

    sin_id = Movimiento(
        fecha_movimiento="2026-12-11",
        tipo="GASTO",
        monto=Decimal("10000.00"),
        categoria="Transporte",
        metodo_pago="Efectivo",
        cuenta_origen="Billetera",
    )
    with pytest.raises(ValueError, match="ID"):
        actualizar_movimiento(conexion, sin_id)

    id_inexistente = Movimiento(
        id=9999,
        fecha_movimiento="2026-12-11",
        tipo="GASTO",
        monto=Decimal("10000.00"),
        categoria="Transporte",
        metodo_pago="Efectivo",
        cuenta_origen="Billetera",
    )
    with pytest.raises(ValueError, match="No existe"):
        actualizar_movimiento(conexion, id_inexistente)

    conexion.close()

    assert actualizado.monto == Decimal("19500.00")
    assert recuperado is not None
    assert recuperado.monto == Decimal("19500.00")
    assert recuperado.descripcion == "Café y pan"


def test_filtrar_y_obtener_resumen_desde_sqlite(tmp_path) -> None:
    ruta_prueba = tmp_path / "test_resumen_bd.db"
    conexion = conectar_bd(ruta_prueba)
    inicializar_bd(conexion)

    insertar_movimiento(
        conexion,
        Movimiento(
            fecha_movimiento="2026-12-03",
            tipo="INGRESO",
            monto=Decimal("120000.00"),
            categoria="Operación",
            metodo_pago="Nequi",
            cuenta_origen="Nequi",
        ),
    )
    insertar_movimiento(
        conexion,
        Movimiento(
            fecha_movimiento="2026-12-03",
            tipo="GASTO",
            monto=Decimal("40000.50"),
            categoria="Transporte",
            metodo_pago="Efectivo",
            cuenta_origen="Billetera",
        ),
    )

    solo_gastos = filtrar_movimientos(conexion, tipo="GASTO", categoria="Transporte")
    resumen = obtener_resumen_bd(conexion)
    conexion.close()

    assert len(solo_gastos) == 1
    assert solo_gastos[0].monto == Decimal("40000.50")
    assert resumen.total_ingresos == Decimal("120000.00")
    assert resumen.total_gastos == Decimal("40000.50")
    assert resumen.balance_neto == Decimal("79999.50")


def test_resolver_categoria_por_indice_valido() -> None:
    assert resolver_categoria("1", "GASTO") == CATEGORIAS_GASTO[0]
    assert resolver_categoria("1", "INGRESO") == CATEGORIAS_INGRESO[0]


def test_resolver_categoria_personalizada_limpia_espacios() -> None:
    assert resolver_categoria("  Mascotas  ", "GASTO") == "Mascotas"


def test_resolver_categoria_fuera_de_rango_lanza_error() -> None:
    with pytest.raises(ValueError):
        resolver_categoria("0", "GASTO")

    with pytest.raises(ValueError):
        resolver_categoria("999", "INGRESO")


def test_resolver_categoria_vacia_lanza_error() -> None:
    with pytest.raises(ValueError):
        resolver_categoria("   ", "GASTO")


def test_filtrar_movimientos_por_rango_de_fechas(tmp_path) -> None:
    ruta_prueba = tmp_path / "test_fechas.db"
    conexion = conectar_bd(ruta_prueba)
    inicializar_bd(conexion)

    for fecha, monto in [
        ("2026-12-01", "10000.00"),
        ("2026-12-05", "25000.00"),
        ("2026-12-10", "50000.00"),
    ]:
        insertar_movimiento(
            conexion,
            Movimiento(
                fecha_movimiento=fecha,
                tipo="GASTO",
                monto=Decimal(monto),
                categoria="Transporte",
                metodo_pago="Efectivo",
                cuenta_origen="Billetera",
            ),
        )

    filtrados = filtrar_movimientos(
        conexion,
        fecha_desde="2026-12-02",
        fecha_hasta="2026-12-08",
    )
    conexion.close()

    assert len(filtrados) == 1
    assert filtrados[0].fecha_movimiento == "2026-12-05"
    assert filtrados[0].monto == Decimal("25000.00")


def test_filtrar_movimientos_por_metodo_y_cuenta_ignorando_mayusculas(
    tmp_path,
) -> None:
    ruta_prueba = tmp_path / "test_metodo_cuenta.db"
    conexion = conectar_bd(ruta_prueba)
    inicializar_bd(conexion)

    insertar_movimiento(
        conexion,
        Movimiento(
            fecha_movimiento="2026-12-05",
            tipo="GASTO",
            monto=Decimal("18000.00"),
            categoria="Alimentación",
            metodo_pago="Nequi",
            cuenta_origen="Cuenta_Principal",
        ),
    )
    insertar_movimiento(
        conexion,
        Movimiento(
            fecha_movimiento="2026-12-05",
            tipo="GASTO",
            monto=Decimal("32000.00"),
            categoria="Transporte",
            metodo_pago="Efectivo",
            cuenta_origen="Billetera",
        ),
    )

    filtrados = filtrar_movimientos(
        conexion,
        tipo="   ",
        metodo_pago="nequi",
        cuenta_origen="CUENTA_PRINCIPAL",
    )
    conexion.close()

    assert len(filtrados) == 1
    assert filtrados[0].monto == Decimal("18000.00")
    assert filtrados[0].metodo_pago == "Nequi"
