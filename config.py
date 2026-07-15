"""
Configuración general del proyecto.

Contiene las posiciones de las celdas utilizadas
para insertar la información extraída desde el PDF.
"""

CELL_MAP = {

    # -------------------------
    # INFORMACIÓN GENERAL
    # -------------------------

    "rubro": "B4",
    "detalle": "B5",
    "unidad": "G5",

    # -------------------------
    # EQUIPOS
    # -------------------------

    "equipos_inicio": 9,
    "equipos_fin": 16,

    # -------------------------
    # MANO DE OBRA
    # -------------------------

    "mano_inicio": 20,
    "mano_fin": 25,

    # -------------------------
    # MATERIALES
    # -------------------------

    "materiales_inicio": 29,
    "materiales_fin": 34,

    # -------------------------
    # TRANSPORTE
    # -------------------------

    "transporte_inicio": 38,
    "transporte_fin": 39,

    # -------------------------
    # TOTALES
    # -------------------------

    "subtotal_equipos": "G17",
    "subtotal_mano": "G25",
    "subtotal_materiales": "G34",
    "subtotal_transporte": "G39",

    "total_directo": "G41",
    "indirectos": "G42",
    "otros_indirectos": "G43",
    "costo_total": "G47"
}

# Nombre de la hoja plantilla

TEMPLATE_SHEET = "1"

# Nombre por defecto del archivo generado

DEFAULT_OUTPUT_NAME = "APU_GENERADO.xlsx"

CELL_MAP["numero_hoja"] = "H2"