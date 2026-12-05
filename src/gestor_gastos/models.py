from dataclasses import dataclass, field
from datetime import UTC, datetime
from decimal import Decimal, InvalidOperation

TIPOS_VALIDOS = ("INGRESO", "GASTO")


@dataclass
class Movimiento:
    fecha_movimiento: str
    tipo: str
    monto: Decimal
    categoria: str
    metodo_pago: str
    cuenta_origen: str
    moneda: str = "COP"
    subcategoria: str | None = None
    descripcion: str | None = None
    es_recurrente: bool = False
    fecha_registro: str = field(
        default_factory=lambda: datetime.now(UTC).isoformat(timespec="seconds")
    )
    id: int | None = None

    def __post_init__(self) -> None:
        self.tipo = self.tipo.strip().upper()
        if self.tipo not in TIPOS_VALIDOS:
            raise ValueError(f"Tipo inválido: '{self.tipo}'. Debe ser INGRESO o GASTO.")

        if not isinstance(self.monto, Decimal):
            try:
                self.monto = Decimal(str(self.monto))
            except InvalidOperation as exc:
                raise ValueError(f"Monto inválido: '{self.monto}'.") from exc

        if self.monto <= Decimal(0):
            raise ValueError("El monto debe ser mayor que cero.")

        self.moneda = self.moneda.strip().upper()
        self.categoria = self.categoria.strip()
        self.metodo_pago = self.metodo_pago.strip()
        self.cuenta_origen = self.cuenta_origen.strip()

        if not self.categoria:
            raise ValueError("La categoría no puede estar vacía.")
        if not self.metodo_pago:
            raise ValueError("El método de pago no puede estar vacío.")
        if not self.cuenta_origen:
            raise ValueError("La cuenta de origen no puede estar vacía.")
