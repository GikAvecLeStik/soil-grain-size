# Entorno de desarrollo

Esta guía describe cómo preparar el entorno de desarrollo de
`soil-grain-size`. Ejecutar los comandos desde la raíz del repositorio,
donde están `pyproject.toml` y `uv.lock`, salvo indicación contraria.
El flujo de entrenamiento hasta `submission.csv` sigue pendiente; preparar
el entorno no equivale a reproducir un experimento o un resultado de Kaggle.

## 1. Requisitos

- Git para obtener el repositorio y revisar los cambios.
- Acceso a internet para instalar uv, Python y las dependencias por primera vez.
- Espacio para `.venv/`, la caché de uv y los datos descargados. El grupo
  `vision` incluye bibliotecas grandes; no se ha medido un mínimo de disco o RAM.
- Para descargar datos: cuenta de Kaggle, credenciales locales y acceso
  autorizado a la competencia.

El manifiesto declara Python `>=3.11`. Las versiones de las dependencias,
incluidos Ruff y ty, se conservan en `uv.lock`. No hace falta instalar Python
globalmente: uv puede administrar un intérprete compatible con el proyecto.

## 2. Instalar uv y obtener el código

Instalar uv siguiendo su [documentación oficial de instalación](https://docs.astral.sh/uv/getting-started/installation/).
Con el instalador oficial:

Linux o macOS:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Windows, desde PowerShell:

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Abrir una terminal nueva si el instalador actualizó `PATH` y comprobar:

```bash
uv --version
git --version
```

Clonar el repositorio con su URL real y entrar en la carpeta clonada.
Si se compara un experimento, utilizar también el mismo commit y comprobar
`git status --short` para identificar modificaciones locales.

## 3. Crear el entorno

```bash
uv python install
uv sync --locked
uv run --locked python --version
uv run --locked python -c "import sys; print(sys.executable)"
```

El intérprete debe satisfacer `requires-python` y el ejecutable debe pertenecer
a `.venv/` del repositorio. No es necesario activar manualmente el entorno
para usar `uv run`.

Los archivos que definen el entorno son:

| Archivo          | Función                                                              |
| ---------------- | -------------------------------------------------------------------- |
| `pyproject.toml` | Declara dependencias, grupos y configuración de herramientas.        |
| `uv.lock`        | Conserva versiones resueltas y sus condiciones de plataforma/Python. |
| `.venv/`         | Entorno local generado; no se versiona ni se copia entre equipos.    |

`--locked` exige que el bloqueo corresponda al manifiesto y evita actualizarlo
durante la reproducción. `uv sync` ajusta el entorno a los grupos seleccionados
y puede retirar paquetes de grupos omitidos. Mantener la misma selección al
sincronizar y ejecutar. Véase [sincronización y bloqueo en uv](https://docs.astral.sh/uv/concepts/projects/sync/).

## 4. Elegir dependencias

| Selección   | Contenido                                                 |
| ----------- | --------------------------------------------------------- |
| Base        | Kaggle, NumPy, pandas, Pillow, Matplotlib y scikit-learn. |
| `dev`       | Ruff y ty. Incluido por defecto.                          |
| `notebooks` | Jupyter e ipykernel. Incluido por defecto.                |
| `vision`    | PyTorch, torchvision y timm. Se solicita explícitamente.  |

Entorno completo, incluyendo redes:

```bash
uv sync --locked --group vision
uv run --locked --group vision python -c "import torch, torchvision, timm; print(torch.__version__)"
```

Solo dependencias base:

```bash
uv sync --locked --no-default-groups
uv run --locked --no-default-groups python -c "import numpy, pandas, PIL, sklearn"
```

El bloqueo no configura controladores ni garantiza aceleración GPU. Para
inspeccionar la disponibilidad de CUDA con el entorno de redes:

```bash
uv run --locked --group vision python -c "import torch; print('CUDA:', torch.cuda.is_available())"
```

Un resultado `False` no implica que la instalación de CPU esté dañada.
La compatibilidad de GPU y los recursos para entrenamiento siguen pendientes
de validación. No se han añadido índices de paquetes específicos para CUDA.

## 5. Trabajar con libretas

```bash
uv run --locked jupyter lab
```

Con redes:

```bash
uv run --locked --group vision jupyter lab
```

Abrir las libretas de `libretas/` y seleccionar el kernel del entorno del
proyecto. En un editor, seleccionar `.venv/bin/python` en Linux/macOS o
`.venv\Scripts\python.exe` en Windows. Dentro de una celda, comprobar
`import sys; print(sys.executable)` si hay dudas sobre el kernel.

Reiniciar el kernel después de cambiar dependencias. Gestionarlas desde la
terminal con uv para que queden registradas. La guía de
[Jupyter con uv](https://docs.astral.sh/uv/guides/integration/jupyter/)
explica la selección y el registro de kernels para otros flujos.

El proyecto usa `package = false`: el repositorio no se instala como una
distribución Python. Ejecutar los scripts desde la raíz y conservar la
preparación de rutas de las libretas para importar `src`.

## 6. Comprobar la instalación y el código

Comprobación pequeña, sin descargar datos ni entrenar:

```bash
uv lock --check
uv run --locked python -c "import numpy, pandas, PIL, matplotlib, sklearn; from src.metrica import SEMILLA, emd; print('Importaciones OK; semilla:', SEMILLA)"
uv run --locked ruff --version
uv run --locked ty --version
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked ty check
uv run --locked python -m unittest discover -s tests -v
uv run --locked python -m doctest src/metrica.py
```

Si se instaló `vision`, añadir `--group vision` a los comandos `uv run`.
Ruff revisa scripts y libretas: imports, errores básicos, modernización y
errores frecuentes; usa 88 caracteres como referencia de formato, comillas
dobles y espacios. La excepción `E402` permite preparar rutas antes de
imports en libretas. ty revisa `src/`, `tests/` y `datos/descargar.py`, y trata sus
advertencias como fallos. Ambos apuntan a Python 3.11, el mínimo declarado.

Para aplicar cambios, revisar primero el estado de Git y después el diff:

```bash
uv run --locked ruff check --fix .
uv run --locked ruff format .
git diff
```

La configuración está en `pyproject.toml`. Las correcciones automáticas
requieren revisión; las comprobaciones estáticas no verifican la métrica
oficial, la ausencia de fugas ni los resultados experimentales.

Estado observado tras resolver los hallazgos de calidad (`ENV-05`, 07/12/2026):
`ruff check .`, `ruff format --check .`, `ty check`, las 36 pruebas unitarias y
el `doctest` de `src/metrica.py` y `src/preprocesamiento.py` pasan sin errores.

## 7. Datos y credenciales

La instalación del entorno no necesita credenciales. Para obtener los datos,
configurar la autenticación siguiendo la
[documentación oficial del CLI de Kaggle](https://github.com/Kaggle/kaggle-cli),
fuera del repositorio, y aceptar personalmente las reglas en Kaggle cuando
corresponda. Pasos manuales comprobados al preparar una máquina nueva:

- Tras instalar `uv` en Windows, abrir una terminal nueva (o reiniciar el
  editor si se usa terminal integrada) para recargar `PATH`.
- Autenticar el CLI de Kaggle mediante `uv run --locked kaggle auth login`
  (OAuth en navegador) o configurando `KAGGLE_API_TOKEN` / credenciales locales
  fuera del repositorio.

Después de configurar credenciales y aceptar las reglas en Kaggle:

```bash
uv run --locked python datos/descargar.py
```

El script descarga en `datos/` solo cuando falta el ZIP de la competencia;
extrae únicamente ese archivo y lo conserva. Si ya existe alguno de los archivos
que extraería, se detiene sin sobrescribirlo. La limpieza de los originales se
hace manualmente cuando se necesita empezar de nuevo; no se borra `datos/`
automáticamente. No hay opciones adicionales: si el ZIP ya está disponible,
el mismo comando funciona sin acceder a Kaggle.

Después de extraer los datos, ejecutar de principio a fin la
[libreta de exploración](libretas/01-exploracion.ipynb) con el kernel del proyecto.
Genera nueve CSV en `datos/procesado/`, entre ellos `entrenamiento.csv` y
`test.csv`. Las columnas objetivo solo aparecen en las tablas de entrenamiento.
El inventario y las decisiones de limpieza están en [docs/datos.md](docs/datos.md).
No guardar credenciales en el repositorio ni imprimirlas en libretas.

## 8. Mantener el entorno

Usar `uv add nombre` para una dependencia base; para herramientas o redes,
usar respectivamente `uv add --group dev nombre` y
`uv add --group vision nombre`. Sustituir `nombre` por el paquete real.
Revisar los cambios de `pyproject.toml` y `uv.lock` juntos.

Si se edita el manifiesto manualmente, ejecutar `uv lock` y volver a comprobar
el entorno. Actualizar versiones de manera deliberada con
`uv lock --upgrade-package nombre`, seguido de sincronización y verificación.
No actualizar dependencias como parte de la reproducción de un experimento.

Versionar `pyproject.toml` y `uv.lock`. Registrar las versiones de Python y uv, el commit,
el protocolo de validación y la semilla del proyecto (`SEMILLA = 42`) junto
con cada experimento; fijar el entorno por sí solo no garantiza resultados
numéricos idénticos entre hardware distinto.
