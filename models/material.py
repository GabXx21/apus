from dataclasses import dataclass


@dataclass
class Material:
    """
    Representa un material utilizado dentro del APU.
    """

    codigo: str
    descripcion: str
    unidad: str
    cantidad: float
    precio_unitario: float
    costo_total: float
    