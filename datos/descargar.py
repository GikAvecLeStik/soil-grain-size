"""Descarga los datos de la competencia con la API de Kaggle."""

import subprocess
import zipfile
from pathlib import Path

COMPETENCIA = "soil-grain-size-from-photos"
DESTINO = Path(__file__).parent

subprocess.run(
    ["kaggle", "competitions", "download", "-c", COMPETENCIA, "-p", str(DESTINO)],
    check=True,
)
for z in DESTINO.glob("*.zip"):
    with zipfile.ZipFile(z) as f:
        f.extractall(DESTINO)
    z.unlink()
print("Datos listos en", DESTINO)
