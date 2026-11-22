import numpy as np

X = np.array([0.002, 0.0063, 0.02, 0.063, 0.2, 0.63, 2.0, 6.3, 20.0, 63.0, 200.0])
W = np.diff(np.log10(X))  # diez anchos de intervalo, ~0.5 cada uno
SEMILLA = 42


def emd(real, pred):
    """real, pred: arreglos (n_muestras, 11) en [0, 100]. Menor es mejor."""
    return (np.abs(real[:, :10] - pred[:, :10]) * W).sum(axis=1).mean()
