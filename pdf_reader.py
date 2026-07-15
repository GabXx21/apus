"""
Módulo encargado de la lectura del PDF.
"""

from typing import List

import pdfplumber


class PDFReader:
    """
    Clase para gestionar la lectura del PDF.
    """

    def __init__(self, pdf_path: str):

        self.pdf_path = pdf_path
        self.pdf = None

    def abrir(self) -> None:
        """
        Abre el archivo PDF.
        """

        self.pdf = pdfplumber.open(
            self.pdf_path
        )

    def cerrar(self) -> None:
        """
        Cierra el PDF.
        """

        if self.pdf:
            self.pdf.close()

    def total_paginas(self) -> int:
        """
        Obtiene el número de páginas.

        Returns:
            int
        """

        return len(self.pdf.pages)

    def obtener_pagina(self, indice: int):
        """
        Obtiene una página específica.

        Args:
            indice (int)

        Returns:
            pdfplumber.page.Page
        """

        return self.pdf.pages[indice]

    def obtener_texto(self, indice):
        pagina = self.obtener_pagina(indice)
        return pagina.extract_text() or ""

    def obtener_tablas(self, indice):

        pagina = self.obtener_pagina(indice)

        return pagina.extract_tables()

    def obtener_todos_los_textos(self) -> List[str]:
        """
        Obtiene texto de todas las páginas.

        Returns:
            List[str]
        """

        textos = []

        for pagina in self.pdf.pages:

            texto = pagina.extract_text()

            textos.append(
                texto if texto else ""
            )

        return textos