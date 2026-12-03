import sqlite3
from decimal import Decimal
from pathlib import Path

from gestor_gastos.models import Movimiento

ESQUEMA_SQL = """
CREATE TABLE IF NOT EXISTS movimientos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fecha_movimiento TEXT NOT NULL,
    fecha_registro TEXT NOT NULL,
    tipo TEXT NOT NULL CHECK (tipo IN ('INGRESO', 'GASTO')),
    monto TEXT NOT NULL,
    moneda TEXT NOT NULL,
    categoria TEXT NOT NULL,
    subcategoria TEXT,
    metodo_pago TEXT NOT NULL,
    cuenta_origen TEXT NOT NULL,
    descripcion TEXT,
    es_recurrente INTEGER NOT NULL DEFAULT 0 CHECK (es_recurrente IN (0, 1))
);
"""


def conectar_bd(ruta_bd: str | Path = "data/gastos.db") -> sqlite3.Connection:
    ruta = Path(ruta_bd)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    conexion = sqlite3.connect(ruta)
    conexion.row_factory = sqlite3.Row
    return conexion


def inicializar_bd(conexion: sqlite3.Connection) -> None:
    conexion.execute(ESQUEMA_SQL)
    conexion.commit()


def insertar_movimiento(
    conexion: sqlite3.Connection, movimiento: Movimiento
) -> Movimiento:
    cursor = conexion.execute(
        """
        INSERT INTO movimientos (
            fecha_movimiento,
            fecha_registro,
            tipo,
            monto,
            moneda,
            categoria,
            subcategoria,
            metodo_pago,
            cuenta_origen,
            descripcion,
            es_recurrente
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            movimiento.fecha_movimiento,
            movimiento.fecha_registro,
            movimiento.tipo,
            str(movimiento.monto),
            movimiento.moneda,
            movimiento.categoria,
            movimiento.subcategoria,
            movimiento.metodo_pago,
            movimiento.cuenta_origen,
            movimiento.descripcion,
            1 if movimiento.es_recurrente else 0,
        ),
    )
    conexion.commit()
    movimiento.id = cursor.lastrowid
    return movimiento


def listar_movimientos(conexion: sqlite3.Connection) -> list[Movimiento]:
    filas = conexion.execute(
        "SELECT * FROM movimientos ORDER BY fecha_movimiento DESC, id DESC"
    ).fetchall()
    return [
        Movimiento(
            id=fila["id"],
            fecha_movimiento=fila["fecha_movimiento"],
            fecha_registro=fila["fecha_registro"],
            tipo=fila["tipo"],
            monto=Decimal(fila["monto"]),
            moneda=fila["moneda"],
            categoria=fila["categoria"],
            subcategoria=fila["subcategoria"],
            metodo_pago=fila["metodo_pago"],
            cuenta_origen=fila["cuenta_origen"],
            descripcion=fila["descripcion"],
            es_recurrente=bool(fila["es_recurrente"]),
        )
        for fila in filas
    ]
