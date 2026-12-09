# Validación de Usuario — DBS-P1 (Gestor de Gastos Personales)

**Fuente:** Encuesta *Hábitos de Control Financiero y Costos Bancarios en Colombia (2026-2027)*  
**Muestra:** 28 respuestas  
**Estado:** Fase de validación cerrada

---

## 1. Hallazgos clave

* **Perfil principal:** mayoría de empleados (~58 %), seguidos por independientes / prestadores de servicios (~25 %), comerciantes / pymes y estudiantes.
* **Hábito de registro (dolor principal):** cerca del 46 % registra sus movimientos menos de una vez por semana o no lleva registro. El flujo de captura debe ser rápido y con valores por defecto para evitar abandono.
* **Categorías más usadas:**
  1. Alimentación y mercado (~83 %)
  2. Vivienda y servicios públicos (~75 %)
  3. Transporte y movilidad (~71 %)
  4. Deudas, créditos y obligaciones bancarias (~67 %)
  5. Salud y cuidado personal (~63 %)
  6. Entretenimiento y salidas (~58 %)
  * *Secundarias por perfil:* Educación y desarrollo profesional (~33 %) y Gastos operativos del negocio / trabajo (~25 %).
* **Costos bancarios (GMF 4x1000 y cuotas de manejo):** el 46 % no tiene claridad sobre cuánto le descuentan (~21 %) o paga entre COP 10.000 y más de COP 80.000 al mes (~25 %).
* **Sobrecosto en tarjetas de crédito:** el 42 % no calcula el costo total en intereses antes de diferir compras.
* **Compromisos fijos y mora:** el 38 % tuvo entre 1 y 3+ retrasos por olvido en los últimos 6 meses y pide alertas con 3, 5 o 7+ días de anticipación.

---

## 2. Prioridades derivadas para DBS-P1

1. **Registro sin fricción:** valores por defecto en fecha (`hoy`) y moneda (`COP`), y campos opcionales omitibles con Enter.
2. **Filtros y consulta rápida:** filtrar movimientos por tipo (`INGRESO` / `GASTO`) y por categoría desde el CLI.
3. **Catálogo sugerido de categorías:** ofrecer las categorías principales y una categoría dedicada a costos bancarios / 4x1000.
4. **Recordatorios de recurrentes:** aprovechar `es_recurrente` para listar vencimientos próximos con anticipación configurable (3, 5 o 7 días).
5. **Estimador de costos financieros:** módulo futuro para calcular sobrecosto de cuotas diferidas y 4x1000.