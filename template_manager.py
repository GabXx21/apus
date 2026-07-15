"""
template_manager.py

Gestiona la plantilla Excel APUS.xlsx
y crea copias exactas de la hoja base.
"""

from copy import copy

from openpyxl import load_workbook


class TemplateManager:

    def __init__(self, template_path: str):
        """
        Constructor.

        Args:
            template_path (str): Ruta de APUS.xlsx
        """

        self.template_path = template_path
        self.workbook = None

    def cargar(self):
        """
        Carga la plantilla Excel.

        Returns:
            Workbook
        """

        self.workbook = load_workbook(
            self.template_path
        )

        print(self.workbook.sheetnames)

        return self.workbook

    def obtener_plantilla(self):
        """
        Obtiene la hoja plantilla.

        Returns:
            Worksheet
        """

        if self.workbook is None:
            raise ValueError(
                "Debe cargar primero la plantilla."
            )

        if "1" not in self.workbook.sheetnames:
            raise ValueError(
                "No existe la hoja '1' en APUS.xlsx"
            )

        return self.workbook["1"]

    def copiar_columnas(
        self,
        origen,
        destino
    ):
        """
        Copia anchos de columnas.
        """

        for columna, dimension in origen.column_dimensions.items():

            destino.column_dimensions[
                columna
            ].width = dimension.width

    def copiar_filas(
        self,
        origen,
        destino
    ):
        """
        Copia alturas de filas.
        """

        for fila, dimension in origen.row_dimensions.items():

            destino.row_dimensions[
                fila
            ].height = dimension.height

    def copiar_celdas(
        self,
        origen,
        destino
    ):
        """
        Copia valores, estilos y fórmulas.
        """

        for fila in origen.iter_rows():

            for celda in fila:

                nueva = destino[
                    celda.coordinate
                ]

                nueva.value = celda.value

                if celda.has_style:

                    nueva.font = copy(
                        celda.font
                    )

                    nueva.fill = copy(
                        celda.fill
                    )

                    nueva.border = copy(
                        celda.border
                    )

                    nueva.alignment = copy(
                        celda.alignment
                    )

                    nueva.protection = copy(
                        celda.protection
                    )

                    nueva.number_format = (
                        celda.number_format
                    )

    def copiar_combinadas(
        self,
        origen,
        destino
    ):
        """
        Copia celdas combinadas.
        """

        for rango in origen.merged_cells.ranges:

            destino.merge_cells(
                str(rango)
            )

    def copiar_configuracion(
        self,
        origen,
        destino
    ):
        """
        Copia configuración de impresión.
        """

        destino.sheet_view.zoomScale = (
            origen.sheet_view.zoomScale
        )

        destino.page_margins = copy(
            origen.page_margins
        )

        destino.page_setup = copy(
            origen.page_setup
        )

        destino.print_options = copy(
            origen.print_options
        )

        destino.sheet_properties = copy(
            origen.sheet_properties
        )

    def copiar_header_footer(
        self,
        origen,
        destino
    ):
        """
        Copia encabezado y pie de página.
        """

        try:

            destino.oddHeader.left.text = (
                origen.oddHeader.left.text
            )

            destino.oddHeader.center.text = (
                origen.oddHeader.center.text
            )

            destino.oddHeader.right.text = (
                origen.oddHeader.right.text
            )

            destino.oddFooter.left.text = (
                origen.oddFooter.left.text
            )

            destino.oddFooter.center.text = (
                origen.oddFooter.center.text
            )

            destino.oddFooter.right.text = (
                origen.oddFooter.right.text
            )

        except Exception:
            pass

    def crear_hoja(self, nombre_hoja):

        plantilla = self.obtener_plantilla()

        nueva = self.workbook.create_sheet(
            title=nombre_hoja
        )

        self.copiar_celdas(
            plantilla,
            nueva
        )

        self.copiar_columnas(
            plantilla,
            nueva
        )

        self.copiar_filas(
            plantilla,
            nueva
        )

        self.copiar_combinadas(
            plantilla,
            nueva
        )

        self.copiar_configuracion(
            plantilla,
            nueva
        )

        self.copiar_header_footer(
            plantilla,
            nueva
        )

        return nueva

    def guardar(
        self,
        ruta_salida: str
    ):
        """
        Guarda el archivo Excel.

        Args:
            ruta_salida (str)
        """

        if self.workbook is None:

            raise ValueError(
                "No existe un workbook cargado."
            )

        self.workbook.save(
            ruta_salida
        )