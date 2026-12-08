"""Validación estricta de entregas para la competencia.

Comprueba el contrato descrito en ``docs/datos.md``: identificadores, columnas,
valores finitos, rango, monotonía y cierre en 100. No corrige ni reordena
silenciosamente los valores; solo ordena las filas según la plantilla.
"""

import csv
from math import isfinite
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
from pandas.api.types import is_bool_dtype, is_complex_dtype, is_numeric_dtype

COLUMNA_ID = "sample_id"
COLUMNAS_GRANULOMETRIA = (
    "0.002",
    "0.0063",
    "0.02",
    "0.063",
    "0.2",
    "0.63",
    "2",
    "6.3",
    "20",
    "63",
    "200",
)
COLUMNAS_ESPERADAS = (COLUMNA_ID, *COLUMNAS_GRANULOMETRIA)
TOLERANCIA = 1e-9


class ErrorEntrega(ValueError):
    """Indica que una entrega incumple el formato o las restricciones."""


def _formatear_errores(errores: list[str]) -> str:
    return "Entrega inválida:\n- " + "\n- ".join(errores)


def validar_entrega(
    entrega: pd.DataFrame,
    plantilla: pd.DataFrame,
    *,
    tolerancia: float = TOLERANCIA,
) -> pd.DataFrame:
    """Valida una entrega contra la plantilla y devuelve una copia normalizada.

    Parameters
    ----------
    entrega : pandas.DataFrame
        Predicciones con ``sample_id`` y las once columnas granulométricas.
    plantilla : pandas.DataFrame
        Plantilla oficial (por ejemplo, ``sample_submission.csv``). Define los
        identificadores esperados y el orden exacto de las columnas.
    tolerancia : float, optional
        Margen absoluto para comparar con 0, 100 y la monotonía. Por defecto
        ``1e-9``. Usa 0 para exigir todas las restricciones de forma exacta.

    Returns
    -------
    pandas.DataFrame
        Copia con ``sample_id`` como texto, valores en ``float64`` y filas
        ordenadas como la plantilla.

    Raises
    ------
    TypeError
        Si alguna entrada no es un ``pandas.DataFrame``.
    ValueError
        Si ``tolerancia`` es negativa o no finita.
    ErrorEntrega
        Si la entrega o la plantilla incumplen alguna condición: columnas
        distintas, filas de más o de menos, identificadores duplicados,
        faltantes o ajenos, valores no numéricos, no finitos, fuera de
        ``[0, 100]``, curvas decrecientes o un valor final distinto de 100.

    Notes
    -----
    La validación es deliberadamente estricta: exige los nombres y el orden de
    columnas de la plantilla y rechaza tipos booleanos o texto en las columnas
    numéricas. El orden de las filas puede diferir; el resultado se reordena.
    No modifica las entradas.
    """
    if not isinstance(entrega, pd.DataFrame):
        raise TypeError("entrega debe ser un pandas.DataFrame.")
    if not isinstance(plantilla, pd.DataFrame):
        raise TypeError("plantilla debe ser un pandas.DataFrame.")
    if not isfinite(tolerancia) or tolerancia < 0:
        raise ValueError("tolerancia debe ser finita y no negativa.")

    errores: list[str] = []
    columnas_entrega = list(entrega.columns)
    columnas_plantilla = list(plantilla.columns)
    columnas_esperadas = list(COLUMNAS_ESPERADAS)

    if columnas_plantilla != columnas_esperadas:
        errores.append(
            f"La plantilla debe tener las columnas {columnas_esperadas}; "
            f"recibidas {columnas_plantilla}."
        )
    if not plantilla.columns.is_unique:
        errores.append("La plantilla tiene nombres de columna duplicados.")
    if columnas_entrega != columnas_plantilla:
        errores.append(
            f"La entrega debe tener las columnas {columnas_plantilla}; "
            f"recibidas {columnas_entrega}."
        )
    if not entrega.columns.is_unique:
        errores.append("La entrega tiene nombres de columna duplicados.")
    if errores:
        raise ErrorEntrega(_formatear_errores(errores))

    if len(entrega) == 0:
        errores.append("La entrega no contiene filas.")
    if len(entrega) != len(plantilla):
        errores.append(
            f"La entrega tiene {len(entrega)} filas; la plantilla espera "
            f"{len(plantilla)}."
        )
    if entrega[COLUMNA_ID].isna().any():
        errores.append("La columna sample_id contiene valores faltantes.")
    if plantilla[COLUMNA_ID].isna().any():
        errores.append("La plantilla contiene sample_id faltantes.")

    ids_entrega = entrega[COLUMNA_ID].astype(str)
    ids_plantilla = plantilla[COLUMNA_ID].astype(str)
    if ids_entrega.str.strip().eq("").any():
        errores.append("La entrega contiene sample_id vacíos.")
    if ids_plantilla.str.strip().eq("").any():
        errores.append("La plantilla contiene sample_id vacíos.")
    if ids_plantilla.duplicated().any():
        errores.append("La plantilla contiene sample_id duplicados.")
    if ids_entrega.duplicated().any():
        errores.append("La entrega contiene sample_id duplicados.")

    faltantes = sorted(set(ids_plantilla) - set(ids_entrega))
    sobrantes = sorted(set(ids_entrega) - set(ids_plantilla))
    if faltantes:
        errores.append(f"Faltan sample_id de la plantilla: {faltantes}.")
    if sobrantes:
        errores.append(f"Hay sample_id ajenos a la plantilla: {sobrantes}.")
    if errores:
        raise ErrorEntrega(_formatear_errores(errores))

    valores = entrega.loc[:, list(COLUMNAS_GRANULOMETRIA)]
    columnas_no_numericas = [
        columna
        for columna in COLUMNAS_GRANULOMETRIA
        if (
            not is_numeric_dtype(valores[columna])
            or is_bool_dtype(valores[columna])
            or is_complex_dtype(valores[columna])
        )
    ]
    if columnas_no_numericas:
        raise ErrorEntrega(
            _formatear_errores(
                [f"Columnas con valores que no son reales: {columnas_no_numericas}."]
            )
        )

    try:
        numeros = valores.to_numpy(dtype=np.float64, copy=True)
    except (TypeError, ValueError) as error:
        raise ErrorEntrega(
            _formatear_errores(
                [f"No se pudieron convertir los valores a float64: {error}"]
            )
        ) from error
    if not np.isfinite(numeros).all():
        errores.append("La entrega contiene NaN o infinitos.")
    if (numeros < -tolerancia).any() or (numeros > 100 + tolerancia).any():
        errores.append("Los valores deben estar entre 0 y 100.")
    if (np.diff(numeros, axis=1) < -tolerancia).any():
        errores.append("Las curvas deben ser no decrecientes.")
    if not np.allclose(numeros[:, -1], 100.0, rtol=0, atol=tolerancia):
        errores.append("La columna 200 debe valer exactamente 100.")
    if errores:
        raise ErrorEntrega(_formatear_errores(errores))

    resultado = pd.DataFrame(numeros, columns=list(COLUMNAS_GRANULOMETRIA))
    resultado.insert(0, COLUMNA_ID, ids_entrega.to_numpy())
    resultado = (
        resultado.set_index(COLUMNA_ID).reindex(ids_plantilla.tolist()).reset_index()
    )
    return resultado.loc[:, list(COLUMNAS_ESPERADAS)]


def validar_archivo_entrega(
    ruta: str | Path,
    plantilla: pd.DataFrame,
    *,
    tolerancia: float = TOLERANCIA,
) -> pd.DataFrame:
    """Lee un CSV y valida su contenido contra la plantilla.

    Raises
    ------
    ErrorEntrega
        Si el archivo no existe, no se puede leer o incumple la validación.
    """
    ruta = Path(ruta)
    if not ruta.is_file():
        raise ErrorEntrega(f"No existe el archivo de entrega: {ruta}.")
    try:
        with ruta.open(encoding="utf-8-sig", newline="") as archivo:
            filas = csv.reader(archivo, strict=True)
            encabezado = next(filas, [])
            if encabezado != list(COLUMNAS_ESPERADAS):
                raise ErrorEntrega(
                    "El encabezado no coincide con las columnas esperadas."
                )
            for fila in filas:
                if len(fila) != len(encabezado):
                    raise ErrorEntrega(
                        f"La línea {filas.line_num} tiene {len(fila)} campos; "
                        f"se esperaban {len(encabezado)}."
                    )
            archivo.seek(0)
            entrega = pd.read_csv(archivo, dtype={COLUMNA_ID: str})
    except ErrorEntrega:
        raise
    except (OSError, csv.Error, ValueError) as error:
        raise ErrorEntrega(f"No se pudo leer la entrega {ruta}: {error}") from error
    return validar_entrega(entrega, plantilla, tolerancia=tolerancia)


def guardar_entrega(
    entrega: pd.DataFrame, plantilla: pd.DataFrame, ruta: Path
) -> pd.DataFrame:
    """Valida el CSV de forma exacta y conserva cualquier archivo previo distinto."""
    ordenada = validar_entrega(entrega, plantilla, tolerancia=0)
    with TemporaryDirectory(dir=ruta.parent) as carpeta:
        temporal = Path(carpeta) / ruta.name
        ordenada.to_csv(temporal, index=False)
        verificada = validar_archivo_entrega(temporal, plantilla, tolerancia=0)
        try:
            ruta.hardlink_to(temporal)
        except FileExistsError as error:
            if ruta.read_bytes() != temporal.read_bytes():
                raise FileExistsError(
                    f"Ya existe una entrega distinta en {ruta}. Consérvala en otra ruta primero."
                ) from error
    return verificada
