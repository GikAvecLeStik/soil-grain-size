# Predicción de distribuciones granulométricas de suelo a partir de fotos

El avance y las tareas pendientes se registran en [TODOS.md](TODOS.md).
Los motivos de las decisiones se documentan en [docs/deciciones.md](docs/deciciones.md).
El código y la documentación propios se distribuyen bajo [licencia MIT](LICENSE);
los datos y materiales de terceros conservan sus condiciones originales.

## 1. El problema

Este proyecto aborda la competencia de Kaggle
[Predicting Soil Grain Size Distributions from Images](https://www.kaggle.com/competitions/soil-grain-size-from-photos/),
organizada por el Instituto de Ingeniería Geotécnica de BOKU como parte del
proyecto GRID. El objetivo es predecir la distribución granulométrica acumulada
de una muestra de suelo a partir de fotografías de su superficie.

La granulometría describe cómo se distribuye la masa del suelo según el tamaño
de sus partículas e influye en propiedades como el drenaje, el asentamiento y
la respuesta a la erosión y las heladas. Estimarla mediante imágenes podría
acortar los tiempos de caracterización y apoyar el control de calidad en obra.

Para cada muestra se deben estimar once porcentajes acumulados: la proporción
de masa con partículas menores que cada uno de los siguientes diámetros,
definidos por DIN EN ISO 14688-1:

```text
0.002, 0.0063, 0.02, 0.063, 0.2, 0.63, 2, 6.3, 20, 63, 200 mm
```

La salida es una curva no decreciente, con valores entre 0 y 100 y un valor
final exactamente igual a 100 en 200 mm.

## 2. Los datos

Según la documentación de la competencia, el conjunto de entrenamiento contiene
**24 muestras de suelo**, cada una representada por varias fotografías y una
distribución granulométrica objetivo. Los nombres de las fotografías identifican
la muestra (`sample_id`) y la cámara utilizada.

| Recurso                 | Contenido                                                                   |
| ----------------------- | --------------------------------------------------------------------------- |
| `train.csv`             | Identificadores y once porcentajes acumulados por muestra de entrenamiento. |
| `test.csv`              | Identificadores de las muestras que se deben predecir, sin etiquetas.       |
| `sample_submission.csv` | Plantilla con los identificadores de prueba y el formato de entrega.        |
| Carpetas de fotografías | Imágenes de las muestras de entrenamiento y prueba.                         |
| `ppm.csv`               | Resolución en píxeles por milímetro y especificaciones de las cámaras.      |

Las etiquetas proceden de ensayos de tamizado y sedimentación. Las curvas de
laboratorio se interpolaron linealmente sobre el eje logarítmico del diámetro
para obtener los valores en los once puntos de referencia.

Las fotografías de una misma muestra comparten la misma etiqueta. La información
de `ppm.csv` permite considerar la escala física de las imágenes al preparar los
datos. Las rutas, las dimensiones y la cantidad de fotografías deberán
confirmarse mediante la inspección de los archivos descargados.

La entrega debe contener una fila por muestra de prueba, sin duplicados,
omisiones ni identificadores adicionales. Los encabezados deben coincidir
exactamente con `sample_submission.csv`, y las curvas deben satisfacer las
restricciones descritas en la sección anterior.

El detalle de columnas y archivos está en [la descripción de datos](docs/datos.md).

## 3. La validación

La competencia utiliza la distancia **Earth Mover’s Distance (EMD)**, o
Wasserstein-1, ponderada sobre el eje logarítmico de diámetros. Para una muestra:

$$
\mathrm{EMD} = \sum_{i=1}^{10}
\left|F_i - \widehat{F}_i\right|
\left[\log_{10}(x_{i+1}) - \log_{10}(x_i)\right]
$$

Aquí, $F_i$ es el porcentaje acumulado real, $\widehat{F}_i$ es la predicción y
$x_i$ es el diámetro en milímetros. La suma recorre los diez intervalos entre
los once puntos de referencia y representa el área entre las curvas sobre el
eje logarítmico.

La puntuación es el promedio de EMD entre las muestras evaluadas. **Menor es
mejor**: el intervalo es de 0 a 500 y una predicción perfecta obtiene 0.
Durante la competencia se muestra la puntuación pública; la clasificación final
depende del conjunto privado.

Como propuesta de validación local, se separarán los datos por `sample_id`, de
modo que todas las fotografías de un suelo queden en una misma partición. Así
se evita evaluar con imágenes de una muestra utilizada para entrenar. La
evaluación deberá hacerse por muestra, aunque un modelo procese fotografías
individuales. El número de particiones y el protocolo definitivo quedan
pendientes de la inspección de los datos; esta propuesta todavía no constituye
una validación ejecutada.

## 4. La línea base y la ruta de mejora

La competencia proporciona una línea base que ignora las fotografías y asigna
aproximadamente el 9.09 % de la masa a cada una de las once fracciones. Predice
la misma curva acumulada para todas las muestras:

```csv
sample_id,0.002,0.0063,0.02,0.063,0.2,0.63,2,6.3,20,63,200
TEST_XX,9.09,18.18,27.27,36.36,45.45,54.55,63.64,72.73,81.82,90.91,100.00
```

Esta es la referencia proporcionada por la organización. Su puntuación local
y las mejoras de este proyecto quedan pendientes de ejecución. La ruta de
mejora se definirá después de inspeccionar los datos y establecer el protocolo
de validación.

## 5. El modelo final

Pendiente de selección y entrenamiento.

## 6. El resultado

Pendiente de evaluación y entrega de predicciones.

## 7. Qué haríamos con más tiempo

Pendiente de los resultados y las limitaciones observadas durante el proyecto.

## 8. Equipo y uso de IA

Pendiente de documentar los integrantes y el uso concreto de herramientas de IA.

## 9. Cómo reproducirlo

La preparación detallada del entorno, los grupos de dependencias y las
herramientas de calidad están en [DEVELOPMENT.md](DEVELOPMENT.md).

Ejecutar desde la raíz del repositorio con [uv](https://docs.astral.sh/uv/).
`pyproject.toml` declara compatibilidad desde Python 3.11.

```bash
uv python install
uv sync --locked
uv run --locked jupyter lab
```

La instalación predeterminada incluye las dependencias base y los grupos
`dev` (Ruff y ty) y `notebooks`. Para trabajar con PyTorch, torchvision y timm, incluir `vision`
tanto al sincronizar como al ejecutar:

```bash
uv sync --locked --group vision
uv run --locked --group vision jupyter lab
```

Para instalar solo las dependencias base:

```bash
uv sync --locked --no-default-groups
```

Con las credenciales de Kaggle configuradas y las reglas de la competencia
aceptadas por el usuario, descargar los datos con:

```bash
uv run --locked python datos/descargar.py
```

Versionar conjuntamente `pyproject.toml` y `uv.lock`.
Al cambiar dependencias, actualizar el bloqueo con `uv lock`; para comprobar
su coherencia sin modificarlo, usar `uv lock --check`. Los comandos con
`--locked` conservan las versiones resueltas y fallan si el bloqueo requiere
actualización.

El flujo completo de entrenamiento e inferencia hasta `submission.csv` sigue
pendiente de definición; los comandos anteriores preparan el entorno.

Comprobar calidad de código desde la raíz:

```bash
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked ty check
uv run --locked python -m unittest discover -s tests -v
uv run --locked python -m doctest src/metrica.py
```

Ruff revisa scripts y libretas, incluyendo imports y errores frecuentes;
`ruff format .` aplica el formato cuando se desea modificar los archivos.
ty comprueba `src/`, `tests/` y `datos/descargar.py`. Ambos se configuran
para Python 3.11, la versión mínima declarada. Estas comprobaciones estáticas
no sustituyen la ejecución de las libretas ni la validación experimental.
Si se necesita conservar el entorno de redes al ejecutar las herramientas,
añadir `--group vision` después de `--locked`.

## Documentación de la competencia

El contexto de este README se basa en los siguientes documentos del repositorio:

- [Descripción general y evaluación](docs/overview.md).
- [Descripción de datos](docs/datos.md).
- [Resumen de reglas](docs/reglas.md).
