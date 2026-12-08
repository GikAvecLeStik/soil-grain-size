"""Pruebas de la validación estricta de entregas."""

import tempfile
import unittest
from pathlib import Path
from typing import cast

import numpy as np
import pandas as pd

from src.entrega import (
    COLUMNAS_ESPERADAS,
    ErrorEntrega,
    guardar_entrega,
    validar_archivo_entrega,
    validar_entrega,
)

CURVA = [10.0, 20.0, 30.0, 40.0, 50.0, 60.0, 70.0, 80.0, 90.0, 95.0, 100.0]


class TestEntrega(unittest.TestCase):
    def setUp(self):
        self.plantilla = pd.DataFrame(
            [["A", *CURVA], ["B", *CURVA]],
            columns=list(COLUMNAS_ESPERADAS),
        )
        self.valida = self.plantilla.copy()

    def _mutar(self, columna, valor, fila=0):
        copia = self.valida.copy()
        copia.loc[fila, columna] = valor
        return copia

    def _assert_invalida(self, entrega, plantilla=None):
        with self.assertRaises(ErrorEntrega):
            validar_entrega(
                entrega, plantilla if plantilla is not None else self.plantilla
            )

    def test_entrega_valida_devuelve_copia_normalizada(self):
        resultado = validar_entrega(self.valida, self.plantilla)
        self.assertEqual(list(resultado.columns), list(COLUMNAS_ESPERADAS))
        self.assertEqual(resultado["sample_id"].tolist(), ["A", "B"])
        self.assertTrue(np.issubdtype(resultado["0.002"].dtype, np.floating))

    def test_reordena_filas_al_orden_de_la_plantilla(self):
        desordenada = self.valida.iloc[::-1].reset_index(drop=True)
        resultado = validar_entrega(desordenada, self.plantilla)
        self.assertEqual(resultado["sample_id"].tolist(), ["A", "B"])
        np.testing.assert_allclose(resultado["0.002"], [10.0, 10.0])

    def test_rechaza_columnas_distintas(self):
        casos = {
            "falta": self.valida.drop(columns=["200"]),
            "sobra": self.valida.assign(extra=0.0),
            "orden": self.valida[list(reversed(COLUMNAS_ESPERADAS))],
            "duplicada": pd.concat([self.valida, self.valida[["0.002"]]], axis=1),
        }
        for nombre, entrega in casos.items():
            with self.subTest(caso=nombre):
                self._assert_invalida(entrega)

    def test_rechaza_filas_de_mas_o_de_menos(self):
        self._assert_invalida(self.valida.iloc[:1])
        self._assert_invalida(pd.concat([self.valida, self.valida.iloc[[0]]]))

    def test_rechaza_identificadores_invalidos(self):
        casos = {
            "duplicado": self._mutar("sample_id", "A", fila=1),
            "faltante": self.valida[self.valida["sample_id"] != "B"],
            "ajeno": self._mutar("sample_id", "C", fila=1),
            "vacio": self._mutar("sample_id", "", fila=0),
            "faltante_nulo": self._mutar("sample_id", np.nan, fila=0),
        }
        for nombre, entrega in casos.items():
            with self.subTest(caso=nombre):
                self._assert_invalida(entrega)

    def test_rechaza_plantilla_invalida(self):
        duplicada = self.plantilla.copy()
        duplicada.loc[1, "sample_id"] = "A"
        self._assert_invalida(self.valida, duplicada)

        columnas = self.plantilla.drop(columns=["200"])
        self._assert_invalida(self.valida, columnas)

    def test_rechaza_valores_no_numericos_o_booleanos(self):
        self._assert_invalida(self.valida.astype({"0.002": str}))

        booleana = self.valida.copy()
        booleana["0.002"] = True
        self._assert_invalida(booleana)

    def test_rechaza_valores_no_finitos(self):
        for valor in [np.nan, np.inf, -np.inf]:
            with self.subTest(valor=valor):
                self._assert_invalida(self._mutar("0.002", valor))

    def test_rechaza_na_de_tipo_nullable(self):
        entrega = self.valida.copy()
        entrega["0.002"] = entrega["0.002"].astype("Float64")
        entrega.loc[0, "0.002"] = pd.NA
        self._assert_invalida(entrega)

    def test_rechaza_valores_fuera_de_rango(self):
        self._assert_invalida(self._mutar("0.002", -0.1))
        self._assert_invalida(self._mutar("0.002", 100.1))

    def test_rechaza_curvas_no_monotonas(self):
        self._assert_invalida(self._mutar("0.02", 5.0))

    def test_rechaza_cierre_distinto_de_100(self):
        self._assert_invalida(self._mutar("200", 99.0))

    def test_acepta_diferencia_menor_que_la_tolerancia(self):
        casi_cien = self._mutar("200", 100.0 - 1e-12)
        validar_entrega(casi_cien, self.plantilla)

    def test_rechaza_tipos_que_no_son_dataframes(self):
        with self.assertRaises(TypeError):
            validar_entrega(cast(pd.DataFrame, []), self.plantilla)
        with self.assertRaises(TypeError):
            validar_entrega(self.valida, cast(pd.DataFrame, []))

    def test_rechaza_tolerancia_negativa(self):
        with self.assertRaises(ValueError):
            validar_entrega(self.valida, self.plantilla, tolerancia=-1)

    def test_rechaza_tolerancia_no_finita(self):
        for tolerancia in (np.nan, np.inf):
            with self.subTest(tolerancia=tolerancia), self.assertRaises(ValueError):
                validar_entrega(self.valida, self.plantilla, tolerancia=tolerancia)

    def test_rechaza_complejos(self):
        self._assert_invalida(self.valida.assign(**{"0.002": 10 + 2j}))

    def test_rechaza_csv_con_campos_extra_sin_encabezado(self):
        with tempfile.TemporaryDirectory() as temporal:
            ruta = Path(temporal) / "submission.csv"
            encabezado, *filas = self.valida.to_csv(index=False).splitlines()
            contenido = "\n".join([encabezado, *(f"extra,{fila}" for fila in filas)])
            ruta.write_text(contenido, encoding="utf-8")
            with self.assertRaises(ErrorEntrega):
                validar_archivo_entrega(ruta, self.plantilla)

    def test_guardado_estricto_conserva_una_entrega_distinta(self):
        with tempfile.TemporaryDirectory() as temporal:
            ruta = Path(temporal) / "submission.csv"
            with self.assertRaises(ErrorEntrega):
                guardar_entrega(self._mutar("200", 100 - 1e-12), self.plantilla, ruta)
            self.assertFalse(ruta.exists())

            guardar_entrega(self.valida.iloc[::-1], self.plantilla, ruta)
            original = ruta.read_bytes()
            self.assertEqual(pd.read_csv(ruta)["sample_id"].tolist(), ["A", "B"])
            guardar_entrega(self.valida, self.plantilla, ruta)
            with self.assertRaises(FileExistsError):
                guardar_entrega(self._mutar("0.002", 9.0), self.plantilla, ruta)
            self.assertEqual(ruta.read_bytes(), original)

    def test_valida_archivo_csv(self):
        with tempfile.TemporaryDirectory() as temporal:
            ruta = Path(temporal) / "submission.csv"
            self.valida.to_csv(ruta, index=False)
            resultado = validar_archivo_entrega(ruta, self.plantilla)
            self.assertEqual(resultado.shape, (2, 12))

            self._mutar("200", 99.0).to_csv(ruta, index=False)
            with self.assertRaises(ErrorEntrega):
                validar_archivo_entrega(ruta, self.plantilla)

    def test_rechaza_archivo_inexistente_o_ilegible(self):
        with tempfile.TemporaryDirectory() as temporal:
            with self.assertRaises(ErrorEntrega):
                validar_archivo_entrega(
                    Path(temporal) / "no_existe.csv", self.plantilla
                )

            vacio = Path(temporal) / "vacio.csv"
            vacio.write_text("")
            with self.assertRaises(ErrorEntrega):
                validar_archivo_entrega(vacio, self.plantilla)


if __name__ == "__main__":
    unittest.main()
