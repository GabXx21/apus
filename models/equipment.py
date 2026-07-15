from dataclasses import dataclass


@dataclass
class Equipment:
    """
    Representa un equipo utilizado dentro del APU.
    """

    codigo: str
    descripcion: str
    cantidad: float
    tarifa: float
    costo_hora: float
    rendimiento: float
    costo_total: float