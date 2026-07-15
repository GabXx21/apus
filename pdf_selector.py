"""
Módulo encargado de seleccionar el archivo PDF.
"""

from pathlib import Path
from tkinter import filedialog
from tkinter import messagebox


def seleccionar_pdf() -> str:
    """
    Muestra una ventana para seleccionar un PDF.

    Returns:
        str: Ruta completa del PDF seleccionado.
    """

    ruta = filedialog.askopenfilename(
        title="Seleccione un archivo PDF",
        filetypes=[("Archivos PDF", "*.pdf")]
    )

    if not ruta:
        raise FileNotFoundError(
            "No se seleccionó ningún archivo PDF."
        )

    if not Path(ruta).exists():
        raise FileNotFoundError(
            f"El archivo no existe:\n{ruta}"
        )

    return ruta


def mostrar_error(mensaje: str) -> None:
    """
    Muestra una ventana de error.

    Args:
        mensaje (str): Mensaje a mostrar.
    """

    messagebox.showerror(
        "Error",
        mensaje
    )


def mostrar_exito(mensaje: str) -> None:
    """
    Muestra una ventana de éxito.

    Args:
        mensaje (str): Mensaje a mostrar.
    """

    messagebox.showinfo(
        "Proceso completado",
        mensaje
    )