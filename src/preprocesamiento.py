"""Preparación determinista de datos; no ajusta transformaciones con los objetivos."""

import re
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image

COLUMNAS_GRANULOMETRIA = [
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
]


CATEGORIAS_ORIENTACION = [1, 3, 6, 8]

PREFIJOS_ENTRENAMIENTO = ["Motorola_Edge_60_fusion", "Motorola_Edge", "Samsung_A52"]


PREFIJOS_TEST = ["iPhone_16", "iPhone14", "iPhone16"]


MAPA_TELEFONO_ENTRENAMIENTO = {
    "Motorola_Edge_60_fusion": "Motorola Edge 60 Fusion",
    "Motorola_Edge": "Motorola Edge",
    "Samsung_A52": "Samsung A52",
}


MAPA_TELEFONO_TEST = {
    "iPhone14": "iPhone 14",
    "iPhone16": "iPhone 16",
    "iPhone_16": "iPhone 16",
}


def parsear_entrenamiento(ruta: Path) -> tuple[str, str, int] | None:
    for telefono in PREFIJOS_ENTRENAMIENTO:
        coincidencia = re.fullmatch(rf"{re.escape(telefono)}_(.+)_(\d+)", ruta.stem)
        if coincidencia:
            return telefono, coincidencia[1], int(coincidencia[2])
    return None


def parsear_test(ruta: Path) -> tuple[str, str, int | None] | None:
    sin_shot = re.sub("\\s*\\(\\d+\\)$", "", ruta.stem)
    telefono = next((p for p in PREFIJOS_TEST if sin_shot.startswith(p + "_")), None)
    if telefono is None:
        return None
    coincidencia = re.search("\\((\\d+)\\)$", ruta.stem)
    shot = int(coincidencia.group(1)) if coincidencia else None
    return (telefono, sin_shot[len(telefono) + 1 :], shot)


def normalizar_sample_id(sample_id: str) -> str:
    s = (
        sample_id.replace("ü", "ue")
        .replace("ö", "oe")
        .replace("ä", "ae")
        .replace("ß", "ss")
    )
    return s.replace(",", "_").strip()


def imputar_shot(df: pd.DataFrame) -> pd.DataFrame:
    """Imputa índices únicos por cámara y suelo, sin consultar objetivos."""
    df = df.copy()
    if not df.index.is_unique or df[["phone", "sample_id"]].isna().any().any():
        raise ValueError("Imputación requiere índice único y cámara/muestra presentes")
    df["shot_imputado"] = df["shot"].isna()
    for (phone, sample_id), _ in df[df["shot"].isna()].groupby(["phone", "sample_id"]):
        mascara = (df["phone"] == phone) & (df["sample_id"] == sample_id)
        usados = set(df.loc[mascara, "shot"].dropna().astype(int))
        candidato = 1
        for indice in df.index[mascara & df["shot"].isna()]:
            while candidato in usados:
                candidato += 1
            df.loc[indice, "shot"] = candidato
            usados.add(candidato)
    df["shot"] = df["shot"].astype("Int64")
    return df


def metadatos(ruta: Path) -> tuple[int, int, int]:
    """Decodifica todos los píxeles; devuelve dimensiones almacenadas y EXIF."""
    with Image.open(ruta) as imagen:
        imagen.load()
        return imagen.width, imagen.height, int(imagen.getexif().get(274, 1))


def verificar_curvas(df: pd.DataFrame) -> None:
    valores = df[COLUMNAS_GRANULOMETRIA].to_numpy(dtype=float)
    if not len(valores) or not np.isfinite(valores).all():
        raise ValueError("Curvas vacías o valores no finitos")
    if ((valores < 0) | (valores > 100)).any():
        raise ValueError("Objetivos fuera de [0, 100]")
    if (np.diff(valores, axis=1) < 0).any():
        raise ValueError("Curvas no monótonas")
    if (valores[:, -1] != 100).any():
        raise ValueError("La curva debe terminar exactamente en 100")


def verificar_tablas(
    etiquetas: pd.DataFrame, plantilla: pd.DataFrame, ppm: pd.DataFrame
) -> None:
    for nombre, tabla in [("etiquetas", etiquetas), ("plantilla", plantilla)]:
        if list(tabla.columns) != ["sample_id", *COLUMNAS_GRANULOMETRIA]:
            raise ValueError(f"Columnas inesperadas en {nombre}")
        if tabla["sample_id"].isna().any() or tabla["sample_id"].duplicated().any():
            raise ValueError(f"Identificadores faltantes o duplicados en {nombre}")
    if set(etiquetas["sample_id"]) & set(plantilla["sample_id"]):
        raise ValueError("Muestras compartidas entre entrenamiento y prueba")
    verificar_curvas(etiquetas)
    # Los valores de la plantilla son marcadores, no etiquetas de prueba.
    if set(ppm.columns) != {"phone", "camera", "ppm_width", "ppm_height", "ppm"}:
        raise ValueError("Columnas inesperadas en PPM")
    if ppm.isna().any().any() or ppm["phone"].duplicated().any():
        raise ValueError("Cámaras duplicadas o datos PPM faltantes")
    medidas = ppm[["ppm_width", "ppm_height", "ppm"]].to_numpy(dtype=float)
    if not np.isfinite(medidas).all() or (medidas <= 0).any():
        raise ValueError("Dimensiones o escala PPM inválidas")


def verificar_integridad(
    df: pd.DataFrame, nombre: str, *, con_objetivos: bool = True
) -> None:
    columnas = ["shot", "ppm", "width", "height", "ppm_width", "ppm_height"]
    if df[columnas].isna().any().any():
        raise ValueError(f"{nombre}: metadatos faltantes")
    valores = df[columnas].to_numpy(dtype=float)
    if not np.isfinite(valores).all() or (valores <= 0).any():
        raise ValueError(f"{nombre}: metadatos no positivos o no finitos")
    if df[["archivo", "phone", "sample_id"]].isna().any().any():
        raise ValueError(f"{nombre}: identificadores faltantes")
    if (
        df["archivo"].duplicated().any()
        or df.duplicated(["phone", "sample_id", "shot"]).any()
    ):
        raise ValueError(f"{nombre}: fotografías duplicadas")
    if con_objetivos:
        verificar_curvas(df)
        cantidades = df.groupby("sample_id")[COLUMNAS_GRANULOMETRIA].nunique()
        if (cantidades.to_numpy() != 1).any():
            raise ValueError("Etiquetas inconsistentes para una misma muestra")
    elif set(COLUMNAS_GRANULOMETRIA) & set(df.columns):
        raise ValueError("Prueba debe estar separada de los objetivos de la plantilla")


def codificar_categoricas(
    df: pd.DataFrame, categorias_telefono: list[str]
) -> pd.DataFrame:
    """Usa catálogos fijos de cámaras y EXIF, sin aprender de los objetivos."""
    df = df.copy()
    if df["phone"].isna().any() or not set(df["phone"]) <= set(categorias_telefono):
        raise ValueError("Teléfonos faltantes o no previstos")
    if not df["exif_orientation"].isin(CATEGORIAS_ORIENTACION).all():
        raise ValueError("Orientaciones EXIF faltantes o no previstas")
    df["phone"] = pd.Categorical(df["phone"], categories=categorias_telefono)
    df["exif_orientation"] = pd.Categorical(
        df["exif_orientation"], categories=CATEGORIAS_ORIENTACION
    )
    resultado = pd.get_dummies(df, columns=["phone", "exif_orientation"], dtype="int8")
    return resultado.rename(
        columns={
            f"phone_{c}": f"phone_{c.replace(' ', '_')}" for c in categorias_telefono
        }
    )
