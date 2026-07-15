"""
Generador de Excel para APUs.
"""

from copy import copy

from config import CELL_MAP
from template_manager import TemplateManager


class ExcelGenerator:

    MATERIAL_START_ROW = 28
    MATERIAL_SUBTOTAL_ROW = 34
    TRANSPORT_START_ROW = 37
    TRANSPORT_SUBTOTAL_ROW = 39
    PRINT_AREA_LAST_ROW = 48

    def __init__(self, template_path: str):

        self.template_manager = TemplateManager(
            template_path
        )

        self.template_manager.cargar()

    def insertar_informacion_general(
        self,
        ws,
        apu
    ):
        """
        Inserta la información principal.
        """

        ws[CELL_MAP["rubro"]] = apu.rubro
        ws[CELL_MAP["detalle"]] = apu.detalle
        ws[CELL_MAP["unidad"]] = apu.unidad

        print("Rubro ->", apu.rubro)
        print("Detalle ->", apu.detalle)
        print("Unidad ->", apu.unidad)

    def insertar_equipos(self, ws, apu):

        fila = 9

        for equipo in apu.equipos:
            ws[f"B{fila}"] = equipo.descripcion
            ws[f"C{fila}"] = equipo.cantidad
            ws[f"D{fila}"] = equipo.tarifa
            ws[f"E{fila}"] = equipo.costo_hora
            ws[f"F{fila}"] = equipo.rendimiento
            ws[f"G{fila}"] = equipo.costo_total

            fila += 1

    def insertar_mano_obra(
            self,
            ws,
            apu
    ):

        fila = 20

        for trabajador in apu.mano_obra:
            ws[f"B{fila}"] = trabajador.descripcion
            ws[f"C{fila}"] = trabajador.cantidad
            ws[f"D{fila}"] = trabajador.jornal_hora
            ws[f"E{fila}"] = trabajador.costo_hora
            ws[f"F{fila}"] = trabajador.rendimiento
            ws[f"G{fila}"] = trabajador.costo_total

            fila += 1

    def insertar_materiales(
            self,
            ws,
            apu
    ):

        self.expandir_materiales(
            ws,
            len(apu.materiales)
        )

        fila = self.MATERIAL_START_ROW

        for material in apu.materiales:
            print(material)

        for material in apu.materiales:
            ws[f"B{fila}"] = material.descripcion
            ws[f"D{fila}"] = material.unidad
            ws[f"E{fila}"] = material.cantidad
            ws[f"F{fila}"] = material.precio_unitario
            ws[f"G{fila}"] = material.costo_total

            fila += 1

    def insertar_transportes(
        self,
        ws,
        apu
    ):

        self.expandir_transportes(
            ws,
            apu
        )

        fila = (
            self.TRANSPORT_START_ROW +
            self.filas_extra_materiales(len(apu.materiales))
        )

        for transporte in apu.transportes:

            print("---- TRANSPORTE ----")
            print("descripcion:", transporte.descripcion)
            print("unidad:", transporte.unidad)
            print("cantidad:", transporte.cantidad)
            print("tarifa:", transporte.tarifa)
            print("costo:", transporte.costo_total)

            ws[f"B{fila}"] = transporte.descripcion
            ws[f"D{fila}"] = transporte.unidad
            ws[f"E{fila}"] = transporte.cantidad
            ws[f"F{fila}"] = transporte.tarifa
            ws[f"G{fila}"] = transporte.costo_total

            fila += 1



    def insertar_totales(
            self,
            ws,
            apu
    ):

        filas_extra = self.filas_extra_materiales(
            len(apu.materiales)
        ) + self.filas_extra_transportes(
            len(apu.transportes)
        )

        filas_extra_materiales = self.filas_extra_materiales(
            len(apu.materiales)
        )

        fila_subtotal_o = self.MATERIAL_SUBTOTAL_ROW + filas_extra_materiales
        fila_subtotal_p = self.TRANSPORT_SUBTOTAL_ROW + filas_extra
        fila_directos = 41 + filas_extra
        fila_indirectos = 42 + filas_extra
        fila_otros = 43 + filas_extra
        fila_total = 47 + filas_extra

        ws[f"G17"] = apu.subtotal_equipos
        ws[f"G25"] = apu.subtotal_mano
        ws[f"G{fila_subtotal_o}"] = apu.subtotal_materiales
        ws[f"G{fila_subtotal_p}"] = apu.subtotal_transporte

        ws[f"G{fila_directos}"] = apu.total_directo
        ws[f"G{fila_indirectos}"] = apu.indirectos
        ws[f"G{fila_otros}"] = apu.otros_indirectos
        ws[f"G{fila_total}"] = apu.costo_total

    def llenar_hoja(self, ws, apu):


        print("ENTRANDO A LLENAR HOJA:", ws.title)

        self.insertar_informacion_general(ws, apu)
        self.insertar_equipos(ws, apu)
        self.insertar_mano_obra(ws, apu)
        self.insertar_materiales(ws, apu)
        self.insertar_transportes(ws, apu)
        self.configurar_area_impresion(ws, apu)
        self.insertar_totales(ws, apu)



        print("B2 =", ws["B2"].value)
        print("B9 =", ws["B9"].value)
        print("B20 =", ws["B20"].value)
        print("B28 =", ws["B28"].value)

    def generar_hoja(
            self,
            numero_pagina,
            total_paginas,
            apu
    ):

        nombre = f"Pagina {numero_pagina}"

        ws = self.template_manager.crear_hoja(nombre)

        self.insertar_numero_hoja(
            ws,
            numero_pagina,
            total_paginas
        )

        self.llenar_hoja(
            ws,
            apu
        )

    def guardar(self, ruta_salida):

        print("Entrando a guardar...")
        print("Ruta:", ruta_salida)

        print("Hojas:")
        print(self.template_manager.workbook.sheetnames)

        self.template_manager.workbook.save(
            ruta_salida
        )

        print("Guardado finalizado")

    def insertar_numero_hoja(
            self,
            ws,
            pagina_actual,
            total_paginas
    ):
        """
        Inserta numeración de páginas.
        """

        ws["C3"] = pagina_actual

        ws["F3"] = f"Pagina {pagina_actual}"
        ws["G3"] = f"De {total_paginas}"

        ws["F4"] = f"Pagina {pagina_actual}"
        ws["G4"] = f"De {total_paginas}"

    def filas_extra_materiales(self, cantidad_materiales):

        filas_disponibles = (
                self.MATERIAL_SUBTOTAL_ROW -
                self.MATERIAL_START_ROW
        )

        return max(
            0,
            cantidad_materiales - filas_disponibles
        )

    def filas_extra_transportes(self, cantidad_transportes):

        filas_disponibles = (
            self.TRANSPORT_SUBTOTAL_ROW -
            self.TRANSPORT_START_ROW
        )

        return max(
            0,
            cantidad_transportes - filas_disponibles
        )

    def copiar_formato_fila(self, ws, fila_origen, fila_destino):

        ws.row_dimensions[fila_destino].height = (
            ws.row_dimensions[fila_origen].height
        )

        for columna in range(1, ws.max_column + 1):

            origen = ws.cell(
                row=fila_origen,
                column=columna
            )

            destino = ws.cell(
                row=fila_destino,
                column=columna
            )

            if origen.has_style:
                destino.font = copy(origen.font)
                destino.fill = copy(origen.fill)
                destino.border = copy(origen.border)
                destino.alignment = copy(origen.alignment)
                destino.protection = copy(origen.protection)
                destino.number_format = origen.number_format

    def expandir_materiales(self, ws, cantidad_materiales):

        filas_extra = self.filas_extra_materiales(
            cantidad_materiales
        )

        if filas_extra == 0:
            return

        # Insertar antes del subtotal de materiales para no sobrescribirlo.
        ws.insert_rows(
            self.MATERIAL_SUBTOTAL_ROW,
            amount=filas_extra
        )

        fila_formato = self.MATERIAL_SUBTOTAL_ROW - 1

        for fila in range(
            self.MATERIAL_SUBTOTAL_ROW,
            self.MATERIAL_SUBTOTAL_ROW + filas_extra
        ):
            self.copiar_formato_fila(
                ws,
                fila_formato,
                fila
            )

    def expandir_transportes(self, ws, apu):

        filas_extra = self.filas_extra_transportes(
            len(apu.transportes)
        )

        if filas_extra == 0:
            return

        fila_subtotal_transporte = (
            self.TRANSPORT_SUBTOTAL_ROW +
            self.filas_extra_materiales(len(apu.materiales))
        )

        ws.insert_rows(
            fila_subtotal_transporte,
            amount=filas_extra
        )

        fila_formato = fila_subtotal_transporte - 1

        for fila in range(
            fila_subtotal_transporte,
            fila_subtotal_transporte + filas_extra
        ):
            self.copiar_formato_fila(
                ws,
                fila_formato,
                fila
            )

    def configurar_area_impresion(self, ws, apu):

        filas_extra = (
            self.filas_extra_materiales(len(apu.materiales)) +
            self.filas_extra_transportes(len(apu.transportes))
        )

        ws.print_area = (
            f"B1:G{self.PRINT_AREA_LAST_ROW + filas_extra}"
        )


    def generar_hoja_rubros(self, apus):

        ws = self.template_manager.workbook.create_sheet(
            "RUBROS",
            0
        )

        ws["A1"] = "N°"
        ws["B1"] = "RUBRO"
        ws["C1"] = "UNIDAD"

        fila = 2

        for i, apu in enumerate(apus, start=1):

            ws[f"A{fila}"] = i
            ws[f"B{fila}"] = apu.rubro
            ws[f"C{fila}"] = apu.unidad

            fila += 1

        ws.column_dimensions["A"].width = 8
        ws.column_dimensions["B"].width = 80
        ws.column_dimensions["C"].width = 15

    def generar_hoja_materiales(self, apus):

        ws = self.template_manager.workbook.create_sheet(
            "MATERIALES",
            1
        )

        ws["A1"] = "RUBRO"
        ws["B1"] = "MATERIAL"
        ws["C1"] = "UNIDAD"
        ws["D1"] = "CANTIDAD"
        ws["E1"] = "P. UNITARIO"
        ws["F1"] = "COSTO"

        fila = 2

        for apu in apus:

            for material in apu.materiales:

                ws[f"A{fila}"] = apu.rubro
                ws[f"B{fila}"] = material.descripcion
                ws[f"C{fila}"] = material.unidad
                ws[f"D{fila}"] = material.cantidad
                ws[f"E{fila}"] = material.precio_unitario
                ws[f"F{fila}"] = material.costo_total

                fila += 1

        ws.column_dimensions["A"].width = 80
        ws.column_dimensions["B"].width = 60
        ws.column_dimensions["C"].width = 15
        ws.column_dimensions["D"].width = 15
        ws.column_dimensions["E"].width = 15
        ws.column_dimensions["F"].width = 15

