# Validación de Usuario — DBS-P1 (Gestor de Gastos Personales)

**Fuente:** Encuesta *Hábitos de Control Financiero y Costos Bancarios en Colombia (2026-2027)*  
**Muestra:** 28 respuestas  
**Estado:** Fase de validación cerrada y contrastada contra implementación v1.0

---

## 1. Hallazgos clave

- **Perfil principal:** mayoría de empleados (~58 %), seguidos por independientes / prestadores de servicios (~25 %), comerciantes / pymes y estudiantes.
- **Hábito de registro (dolor principal):** cerca del 46 % registra sus movimientos menos de una vez por semana o no lleva registro. El flujo de captura debe ser rápido y con valores por defecto para evitar abandono.
- **Categorías más usadas:**
  1. Alimentación y mercado (~83 %)
  2. Vivienda y servicios públicos (~75 %)
  3. Transporte y movilidad (~71 %)
  4. Deudas, créditos y obligaciones bancarias (~67 %)
  5. Salud y cuidado personal (~63 %)
  6. Entretenimiento y salidas (~58 %)
  - *Secundarias por perfil:* Educación y desarrollo profesional (~33 %) y Gastos operativos del negocio / trabajo (~25 %).
- **Costos bancarios (GMF 4x1000 y cuotas de manejo):** el 46 % no tiene claridad sobre cuánto le descuentan (~21 %) o paga entre COP 10.000 y más de COP 80.000 al mes (~25 %).
- **Sobrecosto en tarjetas de crédito:** el 42 % no calcula el costo total en intereses antes de diferir compras.
- **Compromisos fijos y mora:** el 38 % tuvo entre 1 y 3+ retrasos por olvido en los últimos 6 meses y pide alertas con 3, 5 o 7+ días de anticipación.

---

## 2. Prioridades derivadas para DBS-P1

1. **Registro sin fricción:** valores por defecto en fecha (`hoy`) y moneda (`COP`), y campos opcionales omitibles con Enter.
2. **Filtros y consulta rápida:** filtrar movimientos por tipo (`INGRESO` / `GASTO`) y por categoría desde el CLI.
3. **Catálogo sugerido de categorías:** ofrecer las categorías principales y una categoría dedicada a costos bancarios / 4x1000.
4. **Recordatorios de recurrentes:** aprovechar `es_recurrente` para listar vencimientos próximos con anticipación configurable (3, 5 o 7 días).
5. **Estimador de costos financieros:** módulo futuro para calcular sobrecosto de cuotas diferidas y 4x1000.

---

## 3. Trazabilidad: encuesta vs. implementación actual (v1.0)

| Hallazgo / Necesidad detectada | Prioridad derivada | Implementación en DBS-P1 (v1.0) | Estado |
| :--- | :--- | :--- | :---: |
| 46 % registra menos de una vez por semana o abandona por fricción | Registro rápido con valores por defecto | Captura en `cli.py` con fecha actual y moneda `COP` por defecto, campos opcionales con Enter y precisión `Decimal`. | Cubierto |
| Top de categorías usadas (Alimentación, Vivienda, Transporte, Deudas, Salud, Entretenimiento, Educación, Operación) | Catálogo sugerido + categoría personalizada | `CATEGORIAS_GASTO` y `CATEGORIAS_INGRESO` en `models.py` con selección numérica o texto libre (`resolver_categoria`). | Cubierto |
| 46 % desconoce o paga altos costos bancarios (GMF 4x1000 y cuotas) | Visibilidad de cargos financieros por categoría y cuenta | Registro con `categoria`, `subcategoria`, `metodo_pago` y `cuenta_origen`, más filtros combinados y resumen por categoría. | Cubierto |
| Necesidad de auditar gastos por periodo, tipo, categoría o medio | Consulta y exportación rápida de movimientos | `filtrar_movimientos` en `database.py` (tipo, categoría, rango de fechas, método y cuenta) + exportación a CSV (`utf-8-sig`). | Cubierto |
| Corrección de errores de captura o registros duplicados | Mantenimiento confiable de registros | Consulta por ID (`obtener_movimiento_por_id`), edición conservando valores con Enter (`actualizar_movimiento`) y borrado con confirmación (`eliminar_movimiento`). | Cubierto |
| 38 % sufrió retrasos por olvido en compromisos fijos | Alertas tempranas (3, 5 o 7+ días) | Campo booleano `es_recurrente` persistido en SQLite (`movimientos`). Pendiente motor de fechas de vencimiento y alertas. | Parcial (v2.0) |
| 42 % no calcula intereses antes de diferir compras con tarjeta | Simulador de sobrecosto financiero | Fuera del alcance del MVP de registro y analítica base; priorizado como módulo independiente. | Backlog (v2.0) |

---

## 4. Conclusión y hoja de ruta (v2.0)

La versión **v1.0 de DBS-P1** valida y resuelve el núcleo del problema identificado en la encuesta: **reducir la fricción del registro diario, estructurar los movimientos por categorías reales del contexto colombiano y entregar visibilidad inmediata mediante filtros, resumen financiero y exportación a CSV**, respaldado por **20 pruebas automatizadas** en `pytest`.

Para la siguiente iteración (**v2.0**) quedan priorizadas dos evoluciones respaldadas directamente por los datos de la muestra:
1. **Gestor de vencimientos recurrentes:** extender `es_recurrente` con periodicidad y fecha de próximo cobro para alertar compromisos con 3, 5 o 7 días de anticipación.
2. **Calculadora de costos financieros:** simulador CLI para estimar intereses de compras diferidas a cuotas y el impacto acumulado del GMF (4x1000).