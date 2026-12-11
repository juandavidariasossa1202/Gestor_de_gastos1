from datetime import date
from decimal import Decimal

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
from gestor_gastos.exportador import exportar_movimientos_csv
from gestor_gastos.models import (
    CATEGORIAS_GASTO,
    CATEGORIAS_INGRESO,
    Movimiento,
    resolver_categoria,
)


def _pedir_texto_obligatorio(etiqueta: str) -> str:
    while True:
        valor = input(f"{etiqueta}: ").strip()
        if valor:
            return valor
        print("Este campo no puede quedar vacío. Inténtalo de nuevo.")


def _pedir_texto_opcional(etiqueta: str) -> str | None:
    valor = input(f"{etiqueta} (opcional, Enter para omitir): ").strip()
    return valor if valor else None


def _pedir_tipo() -> str:
    while True:
        tipo = input("Tipo (INGRESO / GASTO): ").strip().upper()
        if tipo in ("INGRESO", "GASTO"):
            return tipo
        print("Escribe INGRESO o GASTO.")


def _pedir_categoria(tipo: str) -> str:
    catalogo = CATEGORIAS_GASTO if tipo == "GASTO" else CATEGORIAS_INGRESO
    print("Categorías sugeridas:")
    for idx, nombre in enumerate(catalogo, start=1):
        print(f"  {idx}. {nombre}")

    while True:
        entrada = input(
            f"Elige un número (1-{len(catalogo)}) o escribe una categoría: "
        )
        try:
            return resolver_categoria(entrada, tipo)
        except ValueError as exc:
            print(exc)


def _pedir_tipo_filtro() -> str | None:
    while True:
        tipo = (
            input("Filtrar por tipo (INGRESO / GASTO, Enter para todos): ")
            .strip()
            .upper()
        )
        if not tipo:
            return None
        if tipo in ("INGRESO", "GASTO"):
            return tipo
        print("Escribe INGRESO, GASTO o presiona Enter para todos.")


def _pedir_monto() -> Decimal:
    while True:
        raw = input("Monto (ej. 25000 o 12.50): ").strip().replace(",", ".")
        try:
            monto = Decimal(raw)
        except Exception:
            print("Monto inválido. Escribe un número mayor que cero.")
            continue
        if monto <= Decimal(0):
            print("El monto debe ser mayor que cero.")
            continue
        return monto


def _pedir_monto_opcional(actual: Decimal) -> Decimal:
    while True:
        raw = (
            input(f"Monto [{actual}] (Enter para mantener): ").strip().replace(",", ".")
        )
        if not raw:
            return actual
        try:
            monto = Decimal(raw)
        except Exception:
            print("Monto inválido. Escribe un número mayor que cero.")
            continue
        if monto <= Decimal(0):
            print("El monto debe ser mayor que cero.")
            continue
        return monto


def _pedir_texto_con_defecto(etiqueta: str, actual: str) -> str:
    valor = input(f"{etiqueta} [{actual}] (Enter para mantener): ").strip()
    return valor if valor else actual


def _pedir_opcional_con_defecto(etiqueta: str, actual: str | None) -> str | None:
    mostrado = actual if actual is not None else "vacío"
    valor = input(
        f"{etiqueta} [{mostrado}] (Enter para mantener, '-' para borrar): "
    ).strip()
    if not valor:
        return actual
    if valor == "-":
        return None
    return valor


def _pedir_id_movimiento() -> int | None:
    raw = input("ID del movimiento (Enter para cancelar): ").strip()
    if not raw:
        return None
    if not raw.isdigit() or int(raw) <= 0:
        print("ID inválido. Escribe un número entero positivo.")
        return None
    return int(raw)


def _pedir_fecha() -> str:
    hoy = date.today().isoformat()
    valor = input(f"Fecha YYYY-MM-DD (Enter para hoy [{hoy}]): ").strip()
    return valor if valor else hoy


def _pedir_si_no(etiqueta: str) -> bool:
    while True:
        resp = input(f"{etiqueta} (s/n): ").strip().lower()
        if resp in ("s", "si", "sí"):
            return True
        if resp in ("n", "no"):
            return False
        print("Responde 's' o 'n'.")


def _imprimir_movimientos(movimientos: list[Movimiento]) -> None:
    for m in movimientos:
        detalle_desc = f" | {m.descripcion}" if m.descripcion else ""
        print(
            f"#{m.id} | {m.fecha_movimiento} | {m.tipo:7} | "
            f"{m.monto} {m.moneda} | {m.categoria} | {m.cuenta_origen}{detalle_desc}"
        )


def registrar_movimiento_cli(conexion) -> None:
    print("\n--- Registrar movimiento ---")
    fecha_movimiento = _pedir_fecha()
    tipo = _pedir_tipo()
    monto = _pedir_monto()
    moneda_input = input("Moneda (Enter para COP): ").strip().upper()
    moneda = moneda_input if moneda_input else "COP"
    categoria = _pedir_categoria(tipo)
    subcategoria = _pedir_texto_opcional("Subcategoría")
    metodo_pago = _pedir_texto_obligatorio("Método de pago")
    cuenta_origen = _pedir_texto_obligatorio("Cuenta de origen")
    descripcion = _pedir_texto_opcional("Descripción")
    es_recurrente = _pedir_si_no("¿Es recurrente?")

    try:
        movimiento = Movimiento(
            fecha_movimiento=fecha_movimiento,
            tipo=tipo,
            monto=monto,
            moneda=moneda,
            categoria=categoria,
            subcategoria=subcategoria,
            metodo_pago=metodo_pago,
            cuenta_origen=cuenta_origen,
            descripcion=descripcion,
            es_recurrente=es_recurrente,
        )
        guardado = insertar_movimiento(conexion, movimiento)
        print(
            f"Guardado con ID #{guardado.id}: [{guardado.fecha_movimiento}] "
            f"{guardado.tipo} {guardado.monto} {guardado.moneda} - {guardado.categoria}"
        )
    except ValueError as exc:
        print(f"No se pudo guardar el movimiento: {exc}")


def listar_movimientos_cli(conexion) -> None:
    print("\n--- Movimientos registrados ---")
    movimientos = listar_movimientos(conexion)
    if not movimientos:
        print("Aún no hay movimientos registrados.")
        return
    _imprimir_movimientos(movimientos)


def filtrar_movimientos_cli(conexion) -> None:
    print("\n--- Filtrar movimientos ---")
    tipo = _pedir_tipo_filtro()
    categoria = _pedir_texto_opcional("Filtrar por categoría")
    fecha_desde = _pedir_texto_opcional("Fecha desde (YYYY-MM-DD)")
    fecha_hasta = _pedir_texto_opcional("Fecha hasta (YYYY-MM-DD)")
    metodo_pago = _pedir_texto_opcional("Filtrar por método de pago")
    cuenta_origen = _pedir_texto_opcional("Filtrar por cuenta de origen")

    movimientos = filtrar_movimientos(
        conexion,
        tipo=tipo,
        categoria=categoria,
        fecha_desde=fecha_desde,
        fecha_hasta=fecha_hasta,
        metodo_pago=metodo_pago,
        cuenta_origen=cuenta_origen,
    )
    if not movimientos:
        print("No se encontraron movimientos con esos filtros.")
        return

    print(f"Resultados encontrados ({len(movimientos)}):")
    _imprimir_movimientos(movimientos)


def ver_resumen_cli(conexion) -> None:
    print("\n--- Resumen financiero ---")
    resumen = obtener_resumen_bd(conexion)
    print(f"Total ingresos : {resumen.total_ingresos}")
    print(f"Total gastos   : {resumen.total_gastos}")
    print(f"Balance neto   : {resumen.balance_neto}")

    if resumen.ingresos_por_categoria:
        print("\nIngresos por categoría:")
        for categoria, total in resumen.ingresos_por_categoria.items():
            print(f"  - {categoria}: {total}")

    if resumen.gastos_por_categoria:
        print("\nGastos por categoría:")
        for categoria, total in resumen.gastos_por_categoria.items():
            print(f"  - {categoria}: {total}")


def exportar_movimientos_cli(conexion) -> None:
    print("\n--- Exportar movimientos a CSV ---")
    movimientos = listar_movimientos(conexion)
    if not movimientos:
        print("No hay movimientos para exportar.")
        return

    ruta_input = input(
        "Ruta del archivo CSV (Enter para data/movimientos.csv): "
    ).strip()
    ruta_csv = ruta_input if ruta_input else "data/movimientos.csv"
    destino = exportar_movimientos_csv(movimientos, ruta_csv=ruta_csv)
    print(f"Exportados {len(movimientos)} movimientos a: {destino}")


def editar_movimiento_cli(conexion) -> None:
    print("\n--- Editar movimiento ---")
    mov_id = _pedir_id_movimiento()
    if mov_id is None:
        print("Edición cancelada.")
        return

    actual = obtener_movimiento_por_id(conexion, mov_id)
    if actual is None:
        print(f"No se encontró un movimiento con ID #{mov_id}.")
        return

    _imprimir_movimientos([actual])
    monto = _pedir_monto_opcional(actual.monto)
    categoria = _pedir_texto_con_defecto("Categoría", actual.categoria)
    subcategoria = _pedir_opcional_con_defecto("Subcategoría", actual.subcategoria)
    metodo_pago = _pedir_texto_con_defecto("Método de pago", actual.metodo_pago)
    cuenta_origen = _pedir_texto_con_defecto("Cuenta de origen", actual.cuenta_origen)
    descripcion = _pedir_opcional_con_defecto("Descripción", actual.descripcion)

    try:
        editado = Movimiento(
            id=actual.id,
            fecha_movimiento=actual.fecha_movimiento,
            fecha_registro=actual.fecha_registro,
            tipo=actual.tipo,
            monto=monto,
            moneda=actual.moneda,
            categoria=categoria,
            subcategoria=subcategoria,
            metodo_pago=metodo_pago,
            cuenta_origen=cuenta_origen,
            descripcion=descripcion,
            es_recurrente=actual.es_recurrente,
        )
        actualizar_movimiento(conexion, editado)
        print(f"Movimiento #{actual.id} actualizado correctamente.")
    except ValueError as exc:
        print(f"No se pudo actualizar el movimiento: {exc}")


def ejecutar_cli(ruta_bd: str = "data/gastos.db") -> None:
    conexion = conectar_bd(ruta_bd)
    inicializar_bd(conexion)
    try:
        while True:
            print("\n=== DBS-P1 | Gestor de Gastos ===")
            print("1. Registrar movimiento")
            print("2. Listar movimientos")
            print("3. Filtrar movimientos")
            print("4. Ver resumen financiero")
            print("5. Salir")
            print("6. Exportar movimientos a CSV")
            print("7. Editar movimiento")
            opcion = input("Elige una opción (1-7): ").strip()

            if opcion == "1":
                registrar_movimiento_cli(conexion)
            elif opcion == "2":
                listar_movimientos_cli(conexion)
            elif opcion == "3":
                filtrar_movimientos_cli(conexion)
            elif opcion == "4":
                ver_resumen_cli(conexion)
            elif opcion == "5":
                print("Hasta luego.")
                break
            elif opcion == "6":
                exportar_movimientos_cli(conexion)
            elif opcion == "7":
                editar_movimiento_cli(conexion)
            else:
                print("Opción no válida. Elige entre 1 y 5.")
    finally:
        conexion.close()


if __name__ == "__main__":
    ejecutar_cli()
