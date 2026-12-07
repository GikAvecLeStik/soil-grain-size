"""Pruebas de comprobación y limpieza de los datos."""

import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from src.preprocesamiento import (
    COLUMNAS_GRANULOMETRIA,
    codificar_categoricas,
    imputar_shot,
    metadatos,
    normalizar_sample_id,
    parsear_entrenamiento,
    parsear_test,
    verificar_curvas,
    verificar_integridad,
    verificar_tablas,
)


class TestPreprocesamiento(unittest.TestCase):
    def test_parseo_y_normalizacion(self):
        self.assertEqual(
            parsear_entrenamiento(Path("Motorola_Edge_60_fusion_F123_01.jpg")),
            ("Motorola_Edge_60_fusion", "F123", 1),
        )
        self.assertIsNone(parsear_entrenamiento(Path("Motorola_Edge_F123.jpg")))
        self.assertIsNone(parsear_entrenamiento(Path("otra_F123_01.jpg")))
        self.assertEqual(
            parsear_test(Path("iPhone14_HPC_Münster_BS6_9,0-10m (5).JPG")),
            ("iPhone14", "HPC_Münster_BS6_9,0-10m", 5),
        )
        self.assertEqual(
            parsear_test(Path("iPhone16_HPC_Kleinkummerfeld 9-4.JPG")),
            ("iPhone16", "HPC_Kleinkummerfeld 9-4", None),
        )
        self.assertEqual(
            normalizar_sample_id("HPC_Münster_BS6_9,0-10m"), "HPC_Muenster_BS6_9_0-10m"
        )

    def test_imputacion_multiple_no_duplica_ni_modifica_original(self):
        original = pd.DataFrame(
            {
                "phone": ["A"] * 4,
                "sample_id": ["suelo"] * 4,
                "shot": pd.array([1, None, 3, None], dtype="Int64"),
            }
        )
        resultado = imputar_shot(original)
        self.assertEqual(resultado["shot"].tolist(), [1, 2, 3, 4])
        self.assertEqual(
            resultado["shot_imputado"].tolist(), [False, True, False, True]
        )
        self.assertEqual(original["shot"].isna().sum(), 2)

    def test_curvas_invalidas(self):
        valida = np.linspace(0, 100, 11)
        verificar_curvas(pd.DataFrame([valida], columns=COLUMNAS_GRANULOMETRIA))
        for indice, valor in [(0, np.nan), (0, -1), (0, 101), (5, 0), (10, 99)]:
            curva = valida.copy()
            curva[indice] = valor
            with (
                self.subTest(indice=indice, valor=valor),
                self.assertRaises(ValueError),
            ):
                verificar_curvas(pd.DataFrame([curva], columns=COLUMNAS_GRANULOMETRIA))

    def test_plantilla_sin_etiquetas_y_rechazo_ids_duplicados(self):
        etiquetas = pd.DataFrame(
            [["A", *np.linspace(0, 100, 11)]],
            columns=["sample_id", *COLUMNAS_GRANULOMETRIA],
        )
        plantilla = pd.DataFrame([["B", *([0] * 11)]], columns=etiquetas.columns)
        ppm = pd.DataFrame(
            {
                "phone": ["cam"],
                "camera": ["cam"],
                "ppm_width": [100],
                "ppm_height": [100],
                "ppm": [10],
            }
        )
        verificar_tablas(etiquetas, plantilla, ppm)
        with self.assertRaises(ValueError):
            verificar_tablas(pd.concat([etiquetas, etiquetas]), plantilla, ppm)

    def test_prueba_rechaza_columnas_objetivo(self):
        tabla = pd.DataFrame(
            {
                "archivo": ["foto"],
                "phone": ["A"],
                "sample_id": ["B"],
                "shot": [1],
                "ppm": [10],
                "width": [100],
                "height": [100],
                "ppm_width": [100],
                "ppm_height": [100],
            }
        )
        verificar_integridad(tabla, "prueba", con_objetivos=False)
        tabla["200"] = 0
        with self.assertRaises(ValueError):
            verificar_integridad(tabla, "prueba", con_objetivos=False)

    def test_catalogo_fijo_y_categoria_desconocida(self):
        tabla = pd.DataFrame({"phone": ["cam A"], "exif_orientation": [1]})
        resultado = codificar_categoricas(tabla, ["cam A", "cam B"])
        self.assertEqual(resultado["phone_cam_B"].tolist(), [0])
        self.assertEqual(resultado["exif_orientation_8"].tolist(), [0])
        with self.assertRaises(ValueError):
            codificar_categoricas(tabla, ["otra"])

    def test_imagen_ilegible(self):
        with tempfile.TemporaryDirectory() as carpeta:
            ruta = Path(carpeta) / "rota.jpg"
            ruta.write_bytes(b"no es una imagen")
            with self.assertRaises(OSError):
                metadatos(ruta)


if __name__ == "__main__":
    unittest.main()
