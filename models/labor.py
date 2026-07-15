from dataclasses import dataclass


@dataclass
class Labor:
    """
    Representa un recurso de mano de obra.
    """

    codigo: str
    descripcion: str
    cantidad: float
    jornal_hora: float
    costo_hora: float
    rendimiento: float
    costo_total: float