from gestor_gastos.cli import _pedir_categoria, ejecutar_cli
from gestor_gastos.models import CATEGORIAS_GASTO


def _simular_entradas(monkeypatch, entradas: list[str]) -> None:
    iterador = iter(entradas)
    monkeypatch.setattr("builtins.input", lambda _prompt="": next(iterador))


def test_cli_registrar_listar_filtrar_resumen_y_salir(tmp_path, monkeypatch, capsys):
    ruta_bd = str(tmp_path / "test_gastos.db")
    entradas = [
        # 1. Registrar un gasto
        "1",
        "2026-12-09",
        "GASTO",
        "45000",
        "",  # Moneda por defecto: COP
        "alimentacion",
        "almuerzo",
        "nequi",
        "cuenta_principal",
        "corrientazo",
        "n",
        # 2. Listar movimientos
        "2",
        # 3. Filtrar por tipo GASTO y categoría alimentacion
        "3",
        "GASTO",
        "alimentacion",
        # 4. Filtrar sin coincidencias
        "3",
        "INGRESO",
        "inexistente",
        # 5. Ver resumen financiero
        "4",
        # 6. Salir
        "5",
    ]
    _simular_entradas(monkeypatch, entradas)

    ejecutar_cli(ruta_bd=ruta_bd)
    salida = capsys.readouterr().out

    assert "Guardado con ID #1:" in salida
    assert "45000 COP | alimentacion" in salida
    assert "Resultados encontrados (1):" in salida
    assert "No se encontraron movimientos con esos filtros." in salida
    assert "Total gastos   : 45000" in salida
    assert "Hasta luego." in salida


def test_cli_opcion_invalida_y_salir(tmp_path, monkeypatch, capsys):
    ruta_bd = str(tmp_path / "test_vacio.db")
    _simular_entradas(monkeypatch, ["99", "5"])

    ejecutar_cli(ruta_bd=ruta_bd)
    salida = capsys.readouterr().out

    assert "Opción no válida. Elige entre 1 y 5." in salida
    assert "Hasta luego." in salida


def test_pedir_categoria_reintenta_ante_error_y_acepta_opcion_valida(
    monkeypatch, capsys
):
    _simular_entradas(monkeypatch, ["0", "1"])

    resultado = _pedir_categoria("GASTO")
    salida = capsys.readouterr().out

    assert resultado == CATEGORIAS_GASTO[0]
    assert "Categorías sugeridas:" in salida
    assert f"1. {CATEGORIAS_GASTO[0]}" in salida
    assert "Opción de categoría fuera de rango: '0'." in salida
    assert "Elige un número entre 1 y" in salida
