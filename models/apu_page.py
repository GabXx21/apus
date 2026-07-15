from dataclasses import dataclass, field
from typing import List

from models.equipment import Equipment
from models.labor import Labor
from models.material import Material
from models.transport import Transport


@dataclass
class APUPage:
    """
    Modelo completo de una página APU.
    """

    rubro: str = ""
    detalle: str = ""
    unidad: str = ""

    subtotal_equipos: float = 0.0
    subtotal_mano: float = 0.0
    subtotal_materiales: float = 0.0
    subtotal_transporte: float = 0.0

    total_directo: float = 0.0
    indirectos: float = 0.0
    otros_indirectos: float = 0.0
    costo_total: float = 0.0

    equipos: List[Equipment] = field(default_factory=list)
    mano_obra: List[Labor] = field(default_factory=list)
    materiales: List[Material] = field(default_factory=list)
    transportes: List[Transport] = field(default_factory=list)