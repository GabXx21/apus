from tkinter import Tk
from tkinter import filedialog

from pdf_selector import seleccionar_pdf
from pdf_reader import PDFReader
from data_extractor import DataExtractor
from excel_generator import ExcelGenerator


def seleccionar_salida():

    return filedialog.asksaveasfilename(
        title="Guardar Excel",
        defaultextension=".xlsx",
        filetypes=[
            ("Excel", "*.xlsx")
        ]
    )


def main():

    root = Tk()
    root.withdraw()

    try:

        pdf_path = seleccionar_pdf()

        salida = seleccionar_salida()

        if not salida:
            return

        reader = PDFReader(
            pdf_path
        )

        extractor = DataExtractor()

        excel = ExcelGenerator(
            "templates/APUS.xlsx"
        )

        reader.abrir()

        total = reader.total_paginas()

        print(
            f"Procesando {total} páginas..."
        )

        print(
            f"Procesando {total} páginas..."
        )

        apus = []

        for i in range(total):
            print(f"Página {i + 1}/{total}")

            texto = reader.obtener_texto(i)

            tablas = reader.obtener_tablas(i)

            apu = extractor.procesar_pagina(
                texto,
                tablas
            )

            apus.append(apu)

            excel.generar_hoja(
                numero_pagina=i + 1,
                total_paginas=total,
                apu=apu
            )

        print("Guardando en:", salida)

        excel.generar_hoja_rubros(apus)
        excel.generar_hoja_materiales(apus)
        excel.guardar(salida)

        print("Excel guardado")


    except Exception as e:

        print(type(e))

        print(e)

        raise



if __name__ == "__main__":
    main()