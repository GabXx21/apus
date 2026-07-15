from dataclasses import dataclass


@dataclass
class Transport:
    """
    Representa un transporte utilizado en el APU.
    """

    codigo: str
    descripcion: str
    unidad: str
    cantidad: float
    tarifa: float
    costo_total: float