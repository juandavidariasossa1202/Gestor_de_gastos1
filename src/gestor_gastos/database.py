import sqlite3
from decimal import Decimal
from pathlib import Path

from gestor_gastos.models import Movimiento
from gestor_gastos.resumen import ResumenFinanciero, calcular_resumen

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


def _fila_a_movimiento(fila: sqlite3.Row) -> Movimiento:
    return Movimiento(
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


def obtener_movimiento_por_id(
    conexion: sqlite3.Connection, movimiento_id: int
) -> Movimiento | None:
    fila = conexion.execute(
        "SELECT * FROM movimientos WHERE id = ?",
        (movimiento_id,),
    ).fetchone()
    if fila is None:
        return None
    return _fila_a_movimiento(fila)


def actualizar_movimiento(
    conexion: sqlite3.Connection, movimiento: Movimiento
) -> Movimiento:
    if movimiento.id is None:
        raise ValueError("El movimiento debe tener un ID para actualizarse.")

    cursor = conexion.execute(
        """
        UPDATE movimientos
        SET
            fecha_movimiento = ?,
            fecha_registro = ?,
            tipo = ?,
            monto = ?,
            moneda = ?,
            categoria = ?,
            subcategoria = ?,
            metodo_pago = ?,
            cuenta_origen = ?,
            descripcion = ?,
            es_recurrente = ?
        WHERE id = ?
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
            movimiento.id,
        ),
    )
    conexion.commit()

    if cursor.rowcount == 0:
        raise ValueError(f"No existe un movimiento con ID #{movimiento.id}.")

    return movimiento


def listar_movimientos(conexion: sqlite3.Connection) -> list[Movimiento]:
    filas = conexion.execute(
        "SELECT * FROM movimientos ORDER BY fecha_movimiento DESC, id DESC"
    ).fetchall()
    return [_fila_a_movimiento(fila) for fila in filas]


def filtrar_movimientos(
    conexion: sqlite3.Connection,
    tipo: str | None = None,
    categoria: str | None = None,
    fecha_desde: str | None = None,
    fecha_hasta: str | None = None,
    metodo_pago: str | None = None,
    cuenta_origen: str | None = None,
) -> list[Movimiento]:
    consulta = "SELECT * FROM movimientos WHERE 1=1"
    parametros: list[str] = []

    if tipo is not None and tipo.strip():
        consulta += " AND tipo = ?"
        parametros.append(tipo.strip().upper())

    if categoria is not None and categoria.strip():
        consulta += " AND LOWER(categoria) = LOWER(?)"
        parametros.append(categoria.strip())

    if fecha_desde is not None and fecha_desde.strip():
        consulta += " AND fecha_movimiento >= ?"
        parametros.append(fecha_desde.strip())

    if fecha_hasta is not None and fecha_hasta.strip():
        consulta += " AND fecha_movimiento <= ?"
        parametros.append(fecha_hasta.strip())

    if metodo_pago is not None and metodo_pago.strip():
        consulta += " AND LOWER(metodo_pago) = LOWER(?)"
        parametros.append(metodo_pago.strip())

    if cuenta_origen is not None and cuenta_origen.strip():
        consulta += " AND LOWER(cuenta_origen) = LOWER(?)"
        parametros.append(cuenta_origen.strip())

    consulta += " ORDER BY fecha_movimiento DESC, id DESC"
    filas = conexion.execute(consulta, parametros).fetchall()
    return [_fila_a_movimiento(fila) for fila in filas]


def obtener_resumen_bd(conexion: sqlite3.Connection) -> ResumenFinanciero:
    return calcular_resumen(listar_movimientos(conexion))
