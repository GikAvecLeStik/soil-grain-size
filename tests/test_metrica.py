"""Casos analíticos y regresiones de errores silenciosos de la métrica."""

import math
import unittest

import numpy as np

from src.metrica import emd


class TestEmd(unittest.TestCase):
    def setUp(self):
        self.curva = np.array([[0.0] * 10 + [100.0]])

    def test_identidad_y_tipo_de_retorno(self):
        curva = [[0, 1, 4, 9, 16, 25, 36, 49, 64, 81, 100]]
        resultado = emd(curva, curva)
        self.assertEqual(resultado, 0.0)
        self.assertIsInstance(resultado, float)

    def test_error_constante_sobre_cinco_decadas(self):
        # log10(200 / 0.002) = 5; diez puntos de error producen 50.
        self.assertAlmostEqual(emd(self.curva, [[10.0] * 10 + [100.0]]), 50.0)

    def test_extremos_validos(self):
        self.assertAlmostEqual(emd(self.curva, [[100.0] * 11]), 500.0)

    def test_anchos_logaritmicos_exactos(self):
        for indice, razon in [(0, 3.15), (1, 200 / 63)]:
            with self.subTest(indice=indice):
                pred = self.curva.copy()
                pred[0, indice] = 10
                self.assertAlmostEqual(emd(self.curva, pred), 10 * math.log10(razon))

    def test_promedia_filas_sin_dividir_por_columnas(self):
        real = np.repeat(self.curva, 2, axis=0)
        pred = [[10.0] * 10 + [100.0], [30.0] * 10 + [100.0]]
        # Errores individuales de 50 y 150.
        self.assertAlmostEqual(emd(real, pred), 100.0)

    def test_simetria_y_resta_de_enteros_sin_signo(self):
        real = self.curva.astype(np.uint8)
        pred = np.array([[10] * 10 + [100]], dtype=np.uint8)
        self.assertAlmostEqual(emd(real, pred), 50.0)
        self.assertAlmostEqual(emd(pred, real), 50.0)

    def test_no_normaliza_porcentajes(self):
        self.assertAlmostEqual(emd(self.curva, [[1.0] * 10 + [100.0]]), 5.0)

    def test_ultimo_punto_no_aporta_error(self):
        pred = self.curva.copy()
        pred[0, -1] = 80
        self.assertEqual(emd(self.curva, pred), 0.0)

    def test_no_corrige_curvas_fuera_del_dominio_ni_modifica_entradas(self):
        pred = np.array([[-10.0] * 10 + [100.0]])
        real_original, pred_original = self.curva.copy(), pred.copy()
        self.assertAlmostEqual(emd(self.curva, pred), 50.0)
        np.testing.assert_array_equal(self.curva, real_original)
        np.testing.assert_array_equal(pred, pred_original)

    def test_rechaza_formas_incompatibles_y_vacias(self):
        casos = [
            (0, 0),
            ([0] * 11, [0] * 11),
            ([[0] * 10], [[0] * 10]),
            ([[0] * 12], [[0] * 12]),
            (self.curva, np.repeat(self.curva, 2, axis=0)),
            (np.repeat(self.curva, 2, axis=0), self.curva),
            (self.curva, np.zeros((1, 1, 11))),
            (np.zeros((1, 1, 11)), self.curva),
            (np.empty((0, 11)), np.empty((0, 11))),
        ]
        for real, pred in casos:
            with self.subTest(real=np.shape(real), pred=np.shape(pred)):
                with self.assertRaises(ValueError):
                    emd(real, pred)

    def test_rechaza_no_finitos_incluso_en_ultimo_punto(self):
        for valor in [np.nan, np.inf, -np.inf]:
            for columna in [0, 10]:
                invalida = self.curva.copy()
                invalida[0, columna] = valor
                for real, pred in [(invalida, self.curva), (self.curva, invalida)]:
                    with self.subTest(valor=valor, columna=columna):
                        with self.assertRaises(ValueError):
                            emd(real, pred)

    def test_rechaza_complejos_y_texto_no_numerico(self):
        for invalida in [self.curva.astype(complex), [["suelo"] * 11]]:
            for real, pred in [(invalida, self.curva), (self.curva, invalida)]:
                with self.subTest(entrada=type(invalida)):
                    with self.assertRaises(ValueError):
                        emd(real, pred)


if __name__ == "__main__":
    unittest.main()
