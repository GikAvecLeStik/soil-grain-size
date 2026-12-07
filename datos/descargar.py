"""Descarga y extrae los datos de la competencia, conservando el ZIP."""

import subprocess
import zipfile
from pathlib import Path

COMPETENCIA = "soil-grain-size-from-photos"
DESTINO = Path(__file__).resolve().parent


def main() -> None:
    archivo = DESTINO / f"{COMPETENCIA}.zip"
    if not archivo.exists():
        subprocess.run(
            [
                "kaggle",
                "competitions",
                "download",
                "-c",
                COMPETENCIA,
                "-p",
                str(DESTINO),
            ],
            check=True,
        )
    with zipfile.ZipFile(archivo) as comprimido:
        if any((DESTINO / nombre).exists() for nombre in comprimido.namelist()):
            raise FileExistsError(
                "Ya hay archivos extraídos. Revisa y retira los originales "
                "que quieras reemplazar antes de ejecutar de nuevo."
            )
        comprimido.extractall(DESTINO)
    print("Datos extraídos. ZIP original conservado.")


if __name__ == "__main__":
    main()
