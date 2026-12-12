# DBS-P1 — Gestor de Gastos Personales (CLI + SQLite)

Aplicación de consola en Python para registrar, consultar, filtrar, editar, eliminar y exportar movimientos financieros personales con persistencia local en SQLite y precisión decimal (`Decimal`).

---

## Características principales (v1.0)

- **Registro sin fricción:** fecha actual (`YYYY-MM-DD`) y moneda `COP` por defecto, campos opcionales omitibles con `Enter` y validación de montos positivos mediante `Decimal`.
- **Categorías flexibles:** selección rápida por índice sobre catálogos sugeridos de ingresos y gastos, o ingreso de categorías personalizadas (`resolver_categoria`).
- **Consulta y filtros combinados:** listado ordenado y filtrado por tipo (`INGRESO` / `GASTO`), categoría, rango de fechas (`fecha_desde` / `fecha_hasta`), método de pago y cuenta de origen.
- **Resumen financiero:** cálculo de total de ingresos, total de gastos, balance neto y desglose por categoría.
- **Exportación CSV:** generación de reportes en CSV con codificación `utf-8-sig` para apertura limpia en hojas de cálculo.
- **Mantenimiento y control de registros:** consulta individual por ID, edición conservando valores actuales con `Enter` y eliminación segura con confirmación previa (`s/n`).
- **Validación con usuarios:** contrastado frente a una encuesta de 28 respuestas sobre hábitos de control financiero y costos bancarios en Colombia (`docs/validacion_encuesta.md`).

---

## Estructura del proyecto

```text
Gestor_de_gastos1/
├── data/
│   └── gastos.db              # Base de datos SQLite (generada al ejecutar)
├── docs/
│   └── validacion_encuesta.md # Trazabilidad de validación y prioridades v2.0
├── src/
│   └── gestor_gastos/
│       ├── __init__.py
│       ├── cli.py             # Interfaz interactiva por consola
│       ├── database.py        # Conexión, esquema SQLite y operaciones CRUD/filtros
│       ├── exportador.py      # Exportación de movimientos a CSV
│       ├── models.py          # Entidad Movimiento, validaciones y categorías
│       └── resumen.py         # Cálculo de resumen financiero
└── tests/
    ├── test_cli.py
    ├── test_exportador.py
    ├── test_movimientos.py
    └── test_resumen.py