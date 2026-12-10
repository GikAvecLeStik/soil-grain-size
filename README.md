# Predicción de distribuciones granulométricas de suelo a partir de fotos

**Equipo:** Gabriela Aydee Miranda, Jesús Flores Lacarra e Ian Alonso Zepeda Godoy.

El avance y las tareas pendientes se registran en [TODOS.md](TODOS.md),
la bitácora de resultados medidos en [experimentos.csv](experimentos.csv) y
los motivos de las decisiones en [docs/deciciones.md](docs/deciciones.md).
El código y la documentación propios se distribuyen bajo [licencia MIT](LICENSE);
los datos y materiales de terceros conservan sus condiciones originales.

## Página web

Se puede acceder a la página web del proyecto en [Sitio](https://gikaveclestik.github.io/soil-grain-size/).

## Estructura del repositorio

```text
soil-grain-size/
├── datos/           # Descargador de Kaggle (datos/descargar.py); los datos crudos y procesados se ignoran en Git
├── docs/            # Documentación de la competencia, decisiones y sitio estático (GitHub Pages)
├── leaderboard/     # Evidencia de envíos y puntuaciones en Kaggle
├── libretas/        # Flujo principal 01–04 (exploración, validación, modelos y envío final) y respaldo/
├── src/             # Módulos reutilizables (preprocesamiento, métrica EMD, validación, modelos y entrega)
├── tests/           # Pruebas unitarias (preprocesamiento, métrica y validación de entregas)
├── DEVELOPMENT.md   # Guía detallada de instalación, entorno uv y herramientas de calidad
├── TODOS.md         # Registro de tareas y evidencias por etapa
└── experimentos.csv # Bitácora cuantitativa de experimentos
```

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

La inspección de los datos confirmó **24 muestras de suelo
y 127 fotografías de entrenamiento**, junto con **10 muestras y 35 fotografías
de prueba**. Los nombres identifican la muestra (`sample_id`) y la cámara.

| Recurso                       | Contenido                                                                          |
| ----------------------------- | ---------------------------------------------------------------------------------- |
| `Training_labels_updated.csv` | Identificadores y once porcentajes acumulados de las 24 muestras de entrenamiento. |
| `sample_submission.csv`       | Plantilla con los identificadores de prueba y el formato de entrega.               |
| Carpetas de fotografías       | Imágenes de las muestras de entrenamiento y prueba.                                |
| `ppm_updated.csv`             | Resolución nativa en píxeles por milímetro y especificaciones de cinco cámaras.    |

Las etiquetas proceden de ensayos de tamizado y sedimentación. Las curvas de
laboratorio se interpolaron linealmente sobre el eje logarítmico del diámetro
para obtener los valores en los once puntos de referencia.

Las fotografías de una misma muestra comparten la misma etiqueta. La información
de `ppm_updated.csv` permite examinar la escala física. Sin embargo, **124 de
127 fotos de entrenamiento tienen dimensiones distintas de las nativas** del
catálogo: su PPM no debe aplicarse directamente a esos píxeles. Las tres cámaras
de entrenamiento y las dos de prueba son distintas; la validación deberá tener
en cuenta este cambio de dominio.

Las 162 imágenes se decodificaron sin errores y no hay duplicados exactos por
SHA-256. Se imputó un único `shot` faltante, sin usar objetivos. Las curvas de
entrenamiento son finitas, están entre 0 y 100, son monótonas y terminan en 100.
Los ceros de la plantilla son marcadores y no se incorporan como objetivos de
prueba. El inventario y las salidas están documentados en [docs/datos.md](docs/datos.md).

La exploración por suelo dio un D50 mediano de 1.305 mm. H405 tiene D10 por
debajo de 0.002 mm, el menor diámetro medido. Al comparar cámaras, cada suelo
cuenta una sola vez por cámara. Edge 60 Fusion solo cubre un suelo, lo que limita
la comparación. En los modelos de imagen conviene aplicar la orientación EXIF
antes de extraer atributos y verificar la escala antes de estimar tamaños físicos.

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

La validación local usa cinco particiones de `GroupKFold` sin barajar, agrupadas
por `sample_id` sobre las 127 fotos de entrenamiento. Cada partición valida
entre cuatro y cinco suelos, con todas las fotos de cada suelo en el mismo
grupo. Para comparar modelos de imágenes se promedian las predicciones por
suelo y las transformaciones aprendidas se ajustan dentro de cada partición
de entrenamiento. La validación mide generalización a suelos nuevos con las
cámaras disponibles en entrenamiento. Las cámaras de prueba son distintas.

## 4. La línea base y la ruta de mejora

La competencia proporciona una línea base que ignora las fotografías y asigna
aproximadamente el 9.09 % de la masa a cada una de las once fracciones. Predice
la misma curva acumulada para todas las muestras:

```csv
sample_id,0.002,0.0063,0.02,0.063,0.2,0.63,2,6.3,20,63,200
TEST_XX,9.09,18.18,27.27,36.36,45.45,54.55,63.64,72.73,81.82,90.91,100.00
```

Las dos referencias se evaluaron con las mismas particiones.

| Referencia                                      | EMD promedio por suelo (24 suelos) | Desviación entre particiones |
| ----------------------------------------------- | ---------------------------------: | ---------------------------: |
| Curva constante                                 |                           102.0200 |                      13.1725 |
| Curva media del entrenamiento de cada partición |                            91.3661 |                      10.5108 |
| Ridge con ResNet18 congelada                    |                            57.1004 |                      12.7228 |
| ResNet18 con ajuste de `layer4`                 |                            41.9637 |                      15.5654 |

La curva media da el mismo peso a cada suelo de entrenamiento. Ridge mejoró esa
referencia en los cinco folds. Se promediaron los embeddings de las fotos de cada
suelo y el ajuste interno por EMD eligió `alpha=100` en los cinco folds. Es el
mayor valor de la búsqueda probada. En CPU, extraer los embeddings tomó 17.5 s y
la búsqueda y predicción de los cinco folds tomaron 3.3 s en total.

Con 20 épocas por fold, `layer4` mejoró a Ridge en los cinco folds y en 18 de
24 suelos. Su error varió más entre folds y el primero siguió siendo el más
difícil para ambos candidatos. Los cinco ajustes y sus predicciones tomaron
1032.9 s en CPU. El ajuste de toda la red obtuvo 106.8646 de EMD promedio
entre folds en el experimento histórico 2. Ese resultado se conserva con su
configuración original en la bitácora.

## 5. El modelo final

Seleccionamos ResNet18 con `layer4` y una cabeza monótona según el experimento 8.
Partimos de `timm/resnet18.a1_in1k` y ajustamos la red durante 20 épocas.
Usamos AdamW con tasas de aprendizaje de 0.00001 para `layer4` y 0.001 para
la cabeza, lotes de 16, penalización de 0.0001 y semilla 42 en el ajuste final.
Aplicamos aumentos a las fotos de ajuste y mantenemos fijas las estadísticas
de BatchNorm. Promediamos las curvas por suelo y fijamos su cierre en 100.
En CPU, el ajuste final con los 24 suelos tomó 250.7 s y la inferencia de las
fotos de prueba tomó 12.4 s.

## 6. El resultado

La libreta 04 generó `submission.csv` con los 10 suelos de prueba y las 11
columnas objetivo en el orden de la plantilla. Las puntuaciones públicas y
privadas de ambos envíos fueron confirmadas por el usuario.

| Modelo                          | Experimento de validación / ajuste final | EMD local por suelo ↓ | EMD pública de Kaggle ↓ | EMD privada de Kaggle ↓ |
| ------------------------------- | ---------------------------------------- | --------------------: | ----------------------: | ----------------------: |
| Ridge con ResNet18 congelada    | 6 / 7                                    |               57.1004 |                73.74679 |            **66.39259** |
| ResNet18 con ajuste de `layer4` | 8 / 9                                    |           **41.9637** |            **71.35592** |                66.92206 |

`layer4` mejoró **15.1367** puntos de EMD en validación local y **2.39087**
puntos en la tabla pública. En la tabla privada, **Ridge obtuvo 0.52947
puntos menos**. El orden de los modelos cambió entre los dos subconjuntos de
prueba. Esto limita lo que podemos inferir de la tabla pública y de nuestra
validación local, que usa suelos y cámaras distintos a los de prueba.

La EMD local se usó para elegir el modelo de la libreta 04. El CSV validado de
Ridge queda como respaldo local en `datos/procesado/entrega_ridge/`.

### Evidencia del envío en Kaggle

La captura del envío con mejor puntuación privada (**66.39259** en tabla privada
y **73.74679** en tabla pública, registrado en el experimento 7) se conserva en
[leaderboard/envio_kaggle.png](leaderboard/envio_kaggle.png):

![Evidencia del envío en Kaggle con puntuación privada de 66.39259 y pública de 73.74679](leaderboard/envio_kaggle.png)



## 7. Qué haríamos con más tiempo

Con mayor disponibilidad de tiempo y recursos, nuestra prioridad sería
ampliar el conjunto de suelos etiquetados e incorporar un protocolo sistemático
de captura en el que cada muestra física sea fotografiada con múltiples cámaras
junto a una referencia métrica de escala. Esto permitiría evaluar de forma más
rigurosa la capacidad de generalización de Ridge y ResNet18 ante combinaciones
de suelos y dispositivos ópticos no vistos durante el entrenamiento, así como
cuantificar con evidencia empírica si la calibración explícita de la escala
física (`ppm`) reduce el error EMD en las predicciones granulométricas.

## 8. Equipo y uso de IA

### Integrantes y contribuciones

- **Gabriela Miranda:** definición de la estructura inicial del proyecto y del
  entorno con `uv`, desarrollo del preprocesamiento, limpieza y análisis
  exploratorio inicial, implementación de los primeros experimentos de línea
  base (`Ridge`) y ajuste fino (`ResNet18`), validación estricta de entregas,
  gestión de los envíos en Kaggle y mantenimiento general del repositorio y del
  sitio web.
- **Jesús Flores Lacarra:** diseño modular de los componentes en `src/`,
  implementación de la suite de pruebas unitarias (`tests/`), redacción de la
  documentación técnica y del registro de decisiones (`DEVELOPMENT.md`,
  `TODOS.md`, `docs/`), consolidación del flujo de libretas `01`–`04` y
  construcción y despliegue del sitio de documentación en GitHub Pages.
- **Ian Zepeda:** cierre de la etapa de entorno y calidad de código:
  resolución de hallazgos y formateo con Ruff,
  verificación de instalación reproducible en copia limpia y auditoría de `.gitignore`, incorporación del guardado verificado en la libreta de
  preprocesamiento y redacción de secciones finales de este `README.md`.

### Uso de inteligencia artificial

- **Codex** asistió en la refactorización y consolidación de las libretas, la
  implementación modular del protocolo de validación, la ejecución sistemática
  de las referencias, la reevaluación y ajuste final de los modelos de imagen,
  así como en la generación y verificación automatizada del formato de entrega
  (`submission.csv`).
- **Antigravity (Gemini)** asistió en el análisis del código y las libretas, la
  corrección de hallazgos de calidad estática , la comprobación del
  entorno en copia limpia , la auditoría de `.gitignore`  y
  el refinamiento de la redacción de este documento.

Todas las decisiones de diseño experimental, la validación de resultados, los envíos a Kaggle y la verificación del código fueron supervisados y aprobados por los integrantes del equipo.

## 9. Cómo reproducirlo

La preparación detallada del entorno, los grupos de dependencias y las
herramientas de calidad están en [DEVELOPMENT.md](DEVELOPMENT.md).

Preparar el entorno desde la raíz del repositorio con [uv](https://docs.astral.sh/uv/).
`pyproject.toml` declara compatibilidad desde Python 3.11.

```bash
uv python install
uv sync --locked
```

La instalación predeterminada incluye las dependencias base y los grupos
`dev` (Ruff y ty) y `notebooks`. Para trabajar con PyTorch, torchvision y timm,
instalar también el grupo `vision`.

```bash
uv sync --locked --group vision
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

Si ya se dispone de `datos/soil-grain-size-from-photos.zip`, no se necesitan
credenciales ni conexión: el mismo comando reutiliza el ZIP y lo conserva.
Si alguno de sus archivos ya está extraído, se detiene para evitar sobrescribirlo.
Para empezar de nuevo, revisar y retirar manualmente los originales que se
quieran reemplazar; el script no limpia `datos/`.

Una vez extraídos los datos, abrir [01 · Exploración](libretas/01-exploracion.ipynb)
en la herramienta de tu preferencia, seleccionar el kernel del entorno del
proyecto y ejecutar las celdas de principio a fin. La libreta verifica y limpia
los datos, genera nueve CSV en `datos/procesado/` y presenta las gráficas y
conclusiones del análisis exploratorio.

Después, ejecutar [02 · Validación y línea base](libretas/02-validacion-y-linea-base.ipynb).
La libreta guarda los folds por suelo, las predicciones de validación y el
resumen de EMD en `datos/procesado/validacion/`.

Con el grupo `vision` disponible en el kernel, ejecutar
[03 · Modelos](libretas/03-modelos.ipynb). La primera ejecución puede descargar
los pesos públicos de `timm/resnet18.a1_in1k`. La libreta compara Ridge con
`layer4` y guarda los resultados en `datos/procesado/modelos_layer4/`. Para
una revisión rápida de Ridge, desactivar `EVALUAR_LAYER4`.

Finalmente, ejecutar [04 · Envío final](libretas/04-envio-final.ipynb) con
el mismo kernel. La libreta ajusta `layer4` con todos los suelos etiquetados,
valida `submission.csv` contra la plantilla y registra el SHA-256 del archivo
en `datos/procesado/entrega/registro.json`.

Las versiones anteriores de preprocesamiento, limpieza, EDA, Ridge y fine-tuning se
conservan en [libretas/respaldo](libretas/respaldo).
Los CSV generados están ignorados por Git. Las comprobaciones y la limpieza reutilizables están en
`src/preprocesamiento.py`. La codificación usa el catálogo fijo de cámaras y
EXIF, sin ajustar escalado, PCA ni transformaciones aprendidas antes de validar.

Versionar conjuntamente `pyproject.toml` y `uv.lock`.
Al cambiar dependencias, actualizar el bloqueo con `uv lock`; para comprobar
su coherencia sin modificarlo, usar `uv lock --check`. Los comandos con
`--locked` conservan las versiones resueltas y fallan si el bloqueo requiere
actualización.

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

### Presentación del proyecto

El sitio estático comienza en [docs/index.html](docs/index.html). El
[workflow de GitHub Pages](.github/workflows/pages.yml) publica la página,
sus estilos, su JavaScript y los recursos de `docs/media/` cuando cambian
en `main`. También se puede ejecutar manualmente desde **Actions**.

Para habilitar este despliegue, selecciona **GitHub Actions** como fuente en
**Settings → Pages → Build and deployment**.
