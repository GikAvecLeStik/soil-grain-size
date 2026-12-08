"""Error local entre curvas acumuladas, según ``docs/overview.md``.

La suma discreta integra diferencias sobre intervalos de log10(diámetro).
La ecuación coincide con la especificación de evaluación publicada por Kaggle.
"""

import numpy as np
from numpy.typing import ArrayLike

# Diámetros en milímetros: su orden define las once columnas de entrada.
X = np.array([0.002, 0.0063, 0.02, 0.063, 0.2, 0.63, 2.0, 6.3, 20.0, 63.0, 200.0])
# Diez anchos logarítmicos exactos: próximos a 0.5, pero no todos iguales.
W = np.diff(np.log10(X))
SEMILLA = 42


def emd(real: ArrayLike, pred: ArrayLike) -> float:
    """Calcula EMD media por muestra; menor es mejor.

    Parameters
    ----------
    real, pred : array_like de forma (n_muestras, 11)
        Porcentajes acumulados (0 a 100, no fracciones), en el orden de ``X``.
        Deben contener al menos una muestra y valores reales finitos.
        Las filas deben representar las mismas muestras en el mismo orden:
        la función no recibe ni alinea identificadores.

    Returns
    -------
    float
        Promedio por filas de la suma de errores absolutos multiplicados por
        ``log10(X[i+1] / X[i])``, para i de 0 a 9. No divide entre columnas
        ni normaliza los porcentajes. Para curvas válidas, está entre 0 y 500.

    Raises
    ------
    ValueError
        Si las formas no son (n, 11) idénticas, no hay muestras o hay valores
        complejos, no convertibles a flotantes o no finitos.

    Notes
    -----
    El punto de 200 mm cierra el último intervalo, pero su error no aporta
    un sumando. En curvas válidas ambas entradas terminan en 100.
    No valida rango, monotonía ni ese valor final, ni corrige predicciones:
    permite evaluar salidas sin posprocesar. Validar una entrega por separado.
    Convierte a float64 antes de restar para evitar desbordamiento de enteros
    sin signo y aritmética en baja precisión. No modifica las entradas.

    Examples
    --------
    >>> emd([[0] * 10 + [100]], [[10] * 10 + [100]])
    50.0
    """
    if np.iscomplexobj(real) or np.iscomplexobj(pred):
        raise ValueError("Las curvas deben contener valores reales, no complejos.")
    real_array = np.asarray(real, dtype=np.float64)
    pred_array = np.asarray(pred, dtype=np.float64)
    if (
        real_array.ndim != 2
        or real_array.shape[1] != len(X)
        or pred_array.shape != real_array.shape
    ):
        raise ValueError("real y pred deben tener la misma forma (n_muestras, 11).")
    if real_array.shape[0] == 0:
        raise ValueError("Se requiere al menos una muestra.")
    if not np.isfinite(real_array).all() or not np.isfinite(pred_array).all():
        raise ValueError("Las curvas deben contener únicamente valores finitos.")
    return float(
        (np.abs(real_array[:, :-1] - pred_array[:, :-1]) * W).sum(axis=1).mean()
    )
