"""
Extrae información desde una página PDF.
"""

import re

from models.apu_page import APUPage
from models.equipment import Equipment
from models.labor import Labor
from models.material import Material
from models.transport import Transport

class DataExtractor:

    def __init__(self):
        pass

    def convertir_float(self, valor):

        if valor is None:
            return 0.0

        valor = str(valor)

        patron = re.search(
            r"[-+]?\d*\.?\d+",
            valor
        )

        if patron:
            return float(patron.group())

        return 0.0

    def extraer_rubro(self, texto: str) -> str:

        lineas = texto.splitlines()

        for i, linea in enumerate(lineas):

            if "RUBRO:" in linea:

                valor = linea.replace("RUBRO:", "").strip()

                if valor:
                    return valor

                if i + 1 < len(lineas):
                    return lineas[i + 1].strip()

        return ""

    def extraer_unidad(self, texto: str) -> str:

        patron = re.search(
            r"RUBRO:.*?\b(m2|m3|m|u|Pto\.)\b",
            texto,
            re.IGNORECASE
        )

        if patron:
            return patron.group(1)

        return ""

    def extraer_rendimiento(self, texto: str) -> float:

        patron = r"RENDIMIENTO:\s*([\d\.]+)"

        resultado = re.search(
            patron,
            texto
        )

        if resultado:
            return float(resultado.group(1))

        return 0.0

    def extraer_subtotales(self, texto):

        numeros = re.findall(
            r"\d+\.\d+",
            texto
        )

        print(texto[:2000])

        return numeros



    def extraer_equipos(self, texto):

        equipos = []

        bloque = re.search(
            r"EQUIPOS(.*?)SUBTOTAL M",
            texto,
            re.S
        )

        if not bloque:
            return equipos

        patron = re.compile(
            r"^(.+?)\s+"
            r"(\d+(?:\.\d+)?)\s+"
            r"(\d+(?:\.\d+)?)\s+"
            r"(\d+(?:\.\d+)?)\s+"
            r"(\d+(?:\.\d+)?)\s+"
            r"(\d+(?:\.\d+)?)$"
        )

        descripcion_pendiente = ""

        for linea in bloque.group(1).splitlines():

            linea = linea.strip()

            if (
                    not linea or
                    "CANTIDAD" in linea or
                    "DESCRIPCIÓN" in linea or
                    "DESCRIPCION" in linea or
                    linea.startswith("A B")
            ):
                continue

            match = patron.match(linea)

            if not match:
                descripcion_pendiente = " ".join(
                    [descripcion_pendiente, linea]
                ).strip()
                continue

            descripcion = " ".join(
                [descripcion_pendiente, match.group(1)]
            ).strip()

            descripcion = " ".join(
                descripcion.split()
            )

            descripcion_pendiente = ""

            equipos.append(
                Equipment(
                    codigo="",
                    descripcion=descripcion,
                    cantidad=self.convertir_float(match.group(2)),
                    tarifa=self.convertir_float(match.group(3)),
                    costo_hora=self.convertir_float(match.group(4)),
                    rendimiento=self.convertir_float(match.group(5)),
                    costo_total=self.convertir_float(match.group(6))
                )
            )

        return equipos

    def extraer_mano_obra(self, texto):

        mano = []

        bloque = re.search(
            r"MANO DE OBRA(.*?)MATERIALES",
            texto,
            re.S
        )

        if not bloque:
            return mano

        contenido = bloque.group(1)

        patron = re.compile(
            r"([A-ZÁÉÍÓÚÑ ]+)\s+"
            r"(\d+\.\d+)\s+"
            r"(\d+\.\d+)\s+"
            r"(\d+\.\d+)\s+"
            r"(\d+\.\d+)\s+"
            r"(\d+\.\d+)"
        )

        for match in patron.finditer(contenido):
            print(match.groups())
            mano.append(
                Labor(
                    codigo="",
                    descripcion=match.group(1).strip(),
                    cantidad=float(match.group(2)),
                    jornal_hora=float(match.group(3)),
                    costo_hora=float(match.group(4)),
                    rendimiento=float(match.group(5)),
                    costo_total=float(match.group(6))
                )
            )

        return mano

    def extraer_materiales(self, texto):

        materiales = []

        bloque = re.search(
            r"MATERIALES(.*?)SUBTOTAL O",
            texto,
            re.S
        )

        if not bloque:
            return materiales

        contenido = bloque.group(1)

        for linea in contenido.splitlines():

            linea = linea.strip()

            if not linea:
                continue

            if "DESCRIPCIÓN" in linea:
                continue

            if "CANTIDAD" in linea:
                continue

            if linea.startswith("A B"):
                continue

            partes = linea.split()

            if len(partes) < 6:
                continue

            try:

                costo_total = float(partes[-1])
                precio_unitario = float(partes[-2])
                cantidad = float(partes[-3])

                unidad = partes[-4]
                descripcion = " ".join(
                    partes[1:-4]
                )

                materiales.append(
                    Material(
                        codigo="",
                        descripcion=descripcion,
                        unidad=unidad,
                        cantidad=cantidad,
                        precio_unitario=precio_unitario,
                        costo_total=costo_total
                    )
                )

            except ValueError:
                continue

        print("Material:", linea)
        print("Materiales encontrados:", len(materiales))
        return materiales


    def procesar_pagina(self, texto, tablas):

        apu = APUPage()

        apu.rubro = self.extraer_rubro(texto)

        apu.unidad = self.extraer_unidad(texto)

        apu.equipos = (
            self.extraer_equipos_tabla(tablas) or
            self.extraer_equipos(texto)
        )
        apu.mano_obra = self.extraer_mano_obra(texto)
        apu.materiales = self.extraer_materiales_tabla(tablas)
        apu.transportes = self.extraer_transportes(texto)

        self.calcular_subtotales(apu)
        return apu

    def calcular_subtotales(self, apu):

        apu.subtotal_equipos = sum(
            x.costo_total
            for x in apu.equipos
        )

        apu.subtotal_mano = sum(
            x.costo_total
            for x in apu.mano_obra
        )

        apu.subtotal_materiales = sum(
            x.costo_total
            for x in apu.materiales
        )

        apu.subtotal_transporte = sum(
            x.costo_total
            for x in apu.transportes
        )

        apu.total_directo = (
                apu.subtotal_equipos +
                apu.subtotal_mano +
                apu.subtotal_materiales +
                apu.subtotal_transporte
        )

        apu.indirectos = (
                apu.total_directo * 0.15
        )

        apu.costo_total = (
                apu.total_directo +
                apu.indirectos
        )

    def extraer_materiales_tabla(self, tablas):

        materiales = []

        if not tablas:
            return materiales

        unidades_validas = {
            "m",
            "m2",
            "m3",
            "ml",
            "gl",
            "kg",
            "u",
            "und",
            "l",
            "lt",
            "gal",
            "saco",
            "qq",
        }

        def texto_celda(valor):
            if valor is None:
                return ""

            return str(valor).strip()

        def fila_contiene(fila, texto):
            texto = texto.upper()

            return any(
                texto in texto_celda(celda).upper()
                for celda in fila
            )

        def lineas(valor):
            return [
                item.strip()
                for item in texto_celda(valor).split("\n")
                if item.strip()
            ]

        def obtener_valor(valores, indice):
            if not valores:
                return ""

            if indice < len(valores):
                return valores[indice]

            if len(valores) == 1:
                return valores[0]

            return ""

        def unidad_valida(unidad):
            unidad = unidad.lower().strip().replace(".", "")

            return unidad in unidades_validas

        for tabla in tablas:

            dentro_materiales = False

            for fila in tabla:

                if not fila:
                    continue

                if fila_contiene(fila, "MATERIALES"):
                    dentro_materiales = True
                    continue

                if dentro_materiales and (
                        fila_contiene(fila, "SUBTOTAL O") or
                        fila_contiene(fila, "SUBTOTAL (O)") or
                        fila_contiene(fila, "TRANSPORTE")
                ):
                    break

                if len(fila) < 6:
                    continue

                descripciones = lineas(fila[0])
                unidades = lineas(fila[2])
                cantidades = lineas(fila[3])
                precios = lineas(fila[4])
                costos = lineas(fila[5])

                if not descripciones or not unidades:
                    continue

                if not any(unidad_valida(unidad) for unidad in unidades):
                    continue

                total_lineas = max(
                    len(descripciones),
                    len(unidades),
                    len(cantidades),
                    len(precios),
                    len(costos)
                )

                for i in range(total_lineas):

                    descripcion = obtener_valor(
                        descripciones,
                        i
                    )

                    unidad = obtener_valor(
                        unidades,
                        i
                    )

                    if (
                            not descripcion or
                            not unidad_valida(unidad)
                    ):
                        continue

                    materiales.append(
                        Material(
                            codigo="",
                            descripcion=descripcion,
                            unidad=unidad,
                            cantidad=self.convertir_float(
                                obtener_valor(cantidades, i)
                            ),
                            precio_unitario=self.convertir_float(
                                obtener_valor(precios, i)
                            ),
                            costo_total=self.convertir_float(
                                obtener_valor(costos, i)
                            )
                        )
                    )

            if materiales:
                break

        print("Materiales encontrados:", len(materiales))

        return materiales

    def extraer_transportes(self, texto):

        transportes = []

        bloque = re.search(
            r"TRANSPORTE(.*?)(SUBTOTAL\s*\(?P\)?|TOTAL COSTOS DIRECTOS)",
            texto,
            re.S | re.IGNORECASE
        )

        if "TRANSPORTE" in texto:
            print("\n========= INICIO BLOQUE TRANSPORTE =========")
            inicio = texto.find("TRANSPORTE")
            print(texto[inicio:inicio + 1500])
            print("========= FIN BLOQUE TRANSPORTE =========\n")

        if not bloque:
            return transportes

        patron = re.compile(
            r"^(.*?)\s+"
            r"(\d+\.\d+)\s+"
            r"(\d+\.\d+)\s+"
            r"(\d+\.\d+)\s+"
            r"(\d+\.\d+)"
        )

        for linea in bloque.group(1).splitlines():

            linea = linea.strip()

            if not linea.startswith("Transporte_"):
                continue

            match = patron.match(linea)

            if not match:
                continue

            descripcion = match.group(1).strip()

            if "CPC" in descripcion.upper():
                continue

            if "VAE" in descripcion.upper():
                continue

            transportes.append(
                Transport(
                    codigo="",
                    descripcion=descripcion,
                    unidad=match.group(2),  # Distancia
                    cantidad=float(match.group(3)),
                    tarifa=float(match.group(4)),
                    costo_total=float(match.group(5))
                )
            )


        print("Transportes encontrados en texto:", len(transportes))

        return transportes

    def extraer_equipos_tabla(self, tablas):

        equipos = []

        if not tablas:
            return equipos

        def texto_celda(valor):
            if valor is None:
                return ""

            return str(valor).strip()

        def fila_contiene(fila, texto):
            texto = texto.upper()

            return any(
                texto in texto_celda(celda).upper()
                for celda in fila
            )

        def lineas(valor):
            return [
                item.strip()
                for item in texto_celda(valor).split("\n")
                if item.strip()
            ]

        def obtener_valor(valores, indice):
            if not valores:
                return ""

            if indice < len(valores):
                return valores[indice]

            if len(valores) == 1:
                return valores[0]

            return ""

        def obtener_columnas_transporte(fila):

            if len(fila) >= 6:
                if texto_celda(fila[0]) and texto_celda(fila[2]):
                    return fila[0], fila[2], fila[3], fila[4], fila[5]

                if texto_celda(fila[1]) and texto_celda(fila[2]):
                    return fila[1], fila[2], fila[3], fila[4], fila[5]

            if len(fila) >= 5:
                return fila[0], fila[1], fila[2], fila[3], fila[4]

            return "", "", "", "", ""

        for tabla in tablas:

            tiene_bloque_equipos = any(
                fila and (
                    fila_contiene(fila, "EQUIPOS") or
                    fila_contiene(fila, "SUBTOTAL M") or
                    fila_contiene(fila, "SUBTOTAL (M)")
                )
                for fila in tabla
            )

            dentro_equipos = False

            for fila in tabla:

                if not fila:
                    continue

                if fila_contiene(fila, "EQUIPOS"):
                    dentro_equipos = True
                    continue

                if dentro_equipos and (
                        fila_contiene(fila, "SUBTOTAL M") or
                        fila_contiene(fila, "SUBTOTAL (M)") or
                        fila_contiene(fila, "MANO DE OBRA")
                ):
                    break

                if not dentro_equipos:
                    if tiene_bloque_equipos and (
                            fila_contiene(fila, "CANTIDAD") or
                            fila_contiene(fila, "TARIFA")
                    ):
                        dentro_equipos = True

                    continue

                if (
                        fila_contiene(fila, "CANTIDAD") or
                        fila_contiene(fila, "TARIFA") or
                        fila_contiene(fila, "DESCRIPCIÓN") or
                        fila_contiene(fila, "DESCRIPCION")
                ):
                    continue

                if len(fila) < 6:
                    continue

                descripciones = lineas(fila[0])
                cantidades = lineas(fila[1])
                tarifas = lineas(fila[2])
                costos_hora = lineas(fila[3])
                rendimientos = lineas(fila[4])
                costos_totales = lineas(fila[5])

                if not descripciones:
                    continue

                total_lineas = max(
                    len(descripciones),
                    len(cantidades),
                    len(tarifas),
                    len(costos_hora),
                    len(rendimientos),
                    len(costos_totales)
                )

                for i in range(total_lineas):

                    descripcion = obtener_valor(
                        descripciones,
                        i
                    )

                    if not descripcion:
                        continue

                    equipos.append(
                        Equipment(
                            codigo="",
                            descripcion=descripcion,
                            cantidad=self.convertir_float(
                                obtener_valor(cantidades, i)
                            ),
                            tarifa=self.convertir_float(
                                obtener_valor(tarifas, i)
                            ),
                            costo_hora=self.convertir_float(
                                obtener_valor(costos_hora, i)
                            ),
                            rendimiento=self.convertir_float(
                                obtener_valor(rendimientos, i)
                            ),
                            costo_total=self.convertir_float(
                                obtener_valor(costos_totales, i)
                            )
                        )
                    )

            if equipos:
                break

        print("Equipos encontrados:", len(equipos))

        return equipos

    def extraer_transportes_tabla(self, tablas):

        transportes = []

        if not tablas:
            return transportes

        def texto_celda(valor):
            if valor is None:
                return ""

            return str(valor).strip()

        def fila_contiene(fila, texto):
            texto = texto.upper()

            return any(
                texto in texto_celda(celda).upper()
                for celda in fila
            )

        def lineas(valor):
            return [
                item.strip()
                for item in texto_celda(valor).split("\n")
                if item.strip()
            ]

        def obtener_valor(valores, indice):
            if not valores:
                return ""

            if indice < len(valores):
                return valores[indice]

            if len(valores) == 1:
                return valores[0]

            return ""

        def obtener_columnas_transporte(fila):

            if len(fila) >= 6:
                if texto_celda(fila[0]) and texto_celda(fila[2]):
                    return fila[0], fila[2], fila[3], fila[4], fila[5]

                if texto_celda(fila[1]) and texto_celda(fila[2]):
                    return fila[1], fila[2], fila[3], fila[4], fila[5]

            if len(fila) >= 5:
                return fila[0], fila[1], fila[2], fila[3], fila[4]

            return "", "", "", "", ""

        for tabla in tablas:

            dentro_transporte = False

            for fila in tabla:

                if not fila:
                    continue

                if fila_contiene(fila, "TRANSPORTE"):
                    dentro_transporte = True
                    continue

                if dentro_transporte and (
                        fila_contiene(fila, "SUBTOTAL P") or
                        fila_contiene(fila, "SUBTOTAL (P)") or
                        fila_contiene(fila, "TOTAL COSTOS DIRECTOS")
                ):
                    break

                if not dentro_transporte:
                    continue

                if (
                        fila_contiene(fila, "DESCRIPCIÓN") or
                        fila_contiene(fila, "DESCRIPCION") or
                        fila_contiene(fila, "CANTIDAD") or
                        fila_contiene(fila, "TARIFA")
                ):
                    continue

                if len(fila) < 5:
                    continue

                (
                    descripcion_columna,
                    unidad_columna,
                    cantidad_columna,
                    tarifa_columna,
                    costo_columna
                ) = obtener_columnas_transporte(fila)

                descripciones = lineas(descripcion_columna)
                unidades = lineas(unidad_columna)
                cantidades = lineas(cantidad_columna)
                tarifas = lineas(tarifa_columna)
                costos = lineas(costo_columna)

                if not descripciones:
                    continue

                total_lineas = max(
                    len(descripciones),
                    len(unidades),
                    len(cantidades),
                    len(tarifas),
                    len(costos)
                )

                for i in range(total_lineas):

                    descripcion = obtener_valor(
                        descripciones,
                        i
                    )

                    if not descripcion:
                        continue

                    transportes.append(
                        Transport(
                            codigo="",
                            descripcion=descripcion,
                            unidad=obtener_valor(unidades, i),
                            cantidad=self.convertir_float(
                                obtener_valor(cantidades, i)
                            ),
                            tarifa=self.convertir_float(
                                obtener_valor(tarifas, i)
                            ),
                            costo_total=self.convertir_float(
                                obtener_valor(costos, i)
                            )
                        )
                    )

            if transportes:
                break

        print("Transportes encontrados:", len(transportes))

        return transportes
