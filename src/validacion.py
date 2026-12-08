"""Particiones por suelo y evaluación de las dos referencias sin imágenes."""

import numpy as np
import pandas as pd
from sklearn.model_selection import GroupKFold

from src.metrica import emd
from src.preprocesamiento import COLUMNAS_GRANULOMETRIA

N_PARTICIONES = 5


def asignar_particiones(identificadores: pd.Series) -> pd.Series:
    """Devuelve el fold de validación de cada suelo a partir del índice de fotos."""
    if identificadores.isna().any() or identificadores.nunique() < N_PARTICIONES:
        raise ValueError(
            "Se requieren al menos cinco suelos con identificadores válidos."
        )

    folds = pd.Series(-1, index=identificadores.index, dtype=int, name="fold")
    grupos = identificadores.to_numpy()
    protocolo = GroupKFold(n_splits=N_PARTICIONES, shuffle=False)
    for fold, (entrenamiento, validacion) in enumerate(
        protocolo.split(grupos, groups=grupos), start=1
    ):
        if set(grupos[entrenamiento]) & set(grupos[validacion]):
            raise ValueError("Un suelo aparece en entrenamiento y validación.")
        folds.iloc[validacion] = fold

    por_suelo = pd.DataFrame({"sample_id": grupos, "fold": folds.to_numpy()})
    if (folds < 0).any() or por_suelo.groupby("sample_id")["fold"].nunique().ne(
        1
    ).any():
        raise ValueError("Cada suelo debe pertenecer a un único fold de validación.")
    return (
        por_suelo.drop_duplicates("sample_id")
        .set_index("sample_id")["fold"]
        .sort_index()
    )


def evaluar_referencias(etiquetas: pd.DataFrame, folds: pd.Series) -> pd.DataFrame:
    """Devuelve una predicción de validación y su EMD por suelo y referencia."""
    if (
        not etiquetas.index.is_unique
        or list(etiquetas.columns) != COLUMNAS_GRANULOMETRIA
        or not etiquetas.index.equals(folds.index)
        or set(folds) != set(range(1, N_PARTICIONES + 1))
    ):
        raise ValueError("Se esperan curvas y folds alineados, con una fila por suelo.")

    constante = np.linspace(100 / 11, 100, 11).round(2)
    salidas = []
    for fold in range(1, N_PARTICIONES + 1):
        validacion = etiquetas.loc[folds.eq(fold)]
        media = etiquetas.loc[folds.ne(fold)].mean().to_numpy()
        for modelo, curva in [
            ("Curva constante", constante),
            ("Media por suelo", media),
        ]:
            predicciones = pd.DataFrame(
                np.tile(curva, (len(validacion), 1)),
                index=validacion.index,
                columns=etiquetas.columns,
            )
            errores = [
                emd(real[None, :], curva[None, :]) for real in validacion.to_numpy()
            ]
            salidas.append(predicciones.assign(fold=fold, modelo=modelo, emd=errores))
    return pd.concat(salidas).reset_index()
