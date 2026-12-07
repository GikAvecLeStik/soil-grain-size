# Descripción de los datos

## Archivos proporcionados

| Archivo o recurso                              | Contenido                                                                                                                                                           |
| ---------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `Training_labels_updated.csv`                  | Distribuciones granulométricas acumuladas de las 24 muestras de entrenamiento; una fila por muestra. |
| `sample_submission.csv`                        | Plantilla de entrega con todos los identificadores de prueba y predicciones de ejemplo.                                                                             |
| `Training-All_Photos_updated/Training-All_Photos_updated/` | 127 fotografías de entrenamiento. |
| `Test_All_Photos/Test_All_Photos/`              | 35 fotografías de prueba. |
| `ppm_updated.csv`                              | Resolución nativa en píxeles por milímetro (PPM) y especificaciones de cinco cámaras. |

Nombres confirmados en el ZIP local el 07/12/2026. No contiene `train.csv`,
`test.csv` ni `ppm.csv`. Los IDs de prueba proceden de `sample_submission.csv`;
`datos/procesado/test.csv` es una salida del proyecto, no un original de Kaggle.

Los nombres de las fotografías identifican tanto la muestra (`sample_id`) como
la cámara utilizada. Varias fotografías de una misma muestra comparten la misma
distribución objetivo.

## Variable objetivo

Cada muestra tiene una curva acumulada evaluada en once diámetros fijos de
DIN EN ISO 14688-1. Cada valor representa el **porcentaje de masa del suelo con
partículas menores que el diámetro indicado**, no el porcentaje de un intervalo
independiente.

La curva debe estar entre 0 y 100, ser no decreciente y alcanzar exactamente
100 en 200 mm.

## Columnas

`sample_id` identifica una muestra de suelo; por ejemplo, `F827`, `G190` o `H030`.
El mismo identificador aparece en los nombres de sus fotografías.

Todas las columnas numéricas siguientes contienen porcentajes acumulados:

| Columna  | Diámetro (mm) | Límite granulométrico de referencia                       |
| -------- | ------------- | --------------------------------------------------------- |
| `0.002`  | 0.002         | Arcilla / limo fino                                       |
| `0.0063` | 0.0063        | Limo fino / limo medio                                    |
| `0.02`   | 0.02          | Limo medio / limo grueso                                  |
| `0.063`  | 0.063         | Limo grueso / arena fina                                  |
| `0.2`    | 0.2           | Arena fina / arena media                                  |
| `0.63`   | 0.63          | Arena media / arena gruesa                                |
| `2`      | 2             | Arena gruesa / grava fina                                 |
| `6.3`    | 6.3           | Grava fina / grava media                                  |
| `20`     | 20            | Grava media / grava gruesa                                |
| `63`     | 63            | Grava gruesa / cantos                                     |
| `200`    | 200           | Límite superior del conjunto; valor acumulado igual a 100 |

## Origen de las etiquetas

Las distribuciones originales proceden de ensayos de tamizado y sedimentación.
Como los diámetros medidos en laboratorio no coinciden necesariamente con los
once puntos de referencia, las curvas se interpolaron linealmente sobre el eje
logarítmico del diámetro, `log10(d)`.

## Formato de entrega

El CSV debe seguir la plantilla `sample_submission.csv`. Ejemplo ilustrativo:

```csv
sample_id,0.002,0.0063,0.02,0.063,0.2,0.63,2,6.3,20,63,200
TEST_01,1.5,4.2,9.8,21.3,42.7,61.4,75.9,86.2,93.5,98.1,100.0
TEST_02,0.8,3.1,9.7,22.3,44.6,63.1,78.9,88.4,95.1,99.0,100.0
```

Los identificadores del ejemplo no sustituyen a los del conjunto real.

### Condiciones de validez

- Una fila por cada `sample_id` de la plantilla, sin duplicados, omisiones ni extras.
- Las once columnas granulométricas, con los encabezados exactos de la plantilla.
- Valores numéricos entre 0 y 100.
- Valores no decrecientes a lo largo de los once diámetros.
- Valor exactamente igual a 100 en la columna `200`.

El sistema rechaza las entregas que incumplen estas condiciones.

## Consideraciones para este proyecto

Las siguientes son recomendaciones de trabajo derivadas de la estructura de
los datos:

- Separar entrenamiento y validación por `sample_id`, para que las fotografías
  de una misma muestra no aparezcan en ambos conjuntos.
- Evaluar y entregar predicciones por muestra de suelo, aunque el modelo procese
  fotografías individuales.
- Examinar `ppm_updated.csv` antes de redimensionar imágenes, para tener en cuenta cómo
  cambia la escala física representada por cada píxel.

La métrica se describe en [el resumen de la competencia](overview.md).

## Inspección y reproducción local del 07/12/2026

Se extrajeron 165 archivos (tres CSV y 162 JPEG) del ZIP local, conservándolo
sin cambios. SHA-256 de `soil-grain-size-from-photos.zip`:

```text
e041a22192b943e39d0c6486e6a6879aa12901089df7af2c28c4f8bfa9403b68
```

Las libretas 01 y 02 se ejecutaron completas con `uv run --locked jupyter
nbconvert --to notebook --execute --inplace`, sin entrenamiento. La extracción
local no requirió autenticación ni aceptar reglas de nuevo; esto no verifica
el estado de las credenciales o de la cuenta de Kaggle.

| Cámara | Conjunto | Fotografías | Dimensiones almacenadas (ancho × alto) | Coinciden con dimensiones nativas |
| --- | --- | ---: | --- | ---: |
| Motorola Edge | Entrenamiento | 69 | 1600 × 720 (44), 720 × 1600 (25) | 0 |
| Motorola Edge 60 Fusion | Entrenamiento | 3 | 4096 × 2304 | 3 |
| Samsung A52 | Entrenamiento | 55 | 1599 × 1200 | 0 |
| iPhone 14 | Prueba | 14 | 4032 × 3024 | 14 |
| iPhone 16 | Prueba | 21 | 5712 × 4284 | 21 |

Resultados medidos:

- 24 suelos de entrenamiento con 3–8 fotos y 10 de prueba con 3–5 fotos.
  No hay IDs compartidos entre ambos conjuntos y todas las fotos tienen
  correspondencia con una muestra y una cámara.
- Las 162 imágenes se decodificaron completas, sin errores; no hay duplicados
  exactos por SHA-256. Esto no descarta fotos visualmente similares.
- EXIF de entrenamiento: orientación 1 en 125 fotos, 3 en una y 6 en una.
  En prueba: orientación 1 en una, 3 en tres y 6 en 31. El preprocesamiento
  registra EXIF sin reescribir imágenes; los consumidores deben aplicar
  `ImageOps.exif_transpose` antes de transformarlas.
- Las 24 curvas reales tienen once valores finitos entre 0 y 100, son
  monótonas y terminan exactamente en 100; no hay IDs duplicados ni faltantes.
  Las etiquetas repetidas por fotografía son consistentes dentro de cada suelo.
- La plantilla contiene ceros, incluido `200`: no es una curva válida de
  predicción ni una etiqueta real. Sus objetivos se excluyen de las tablas de prueba.
- Solo falta `shot` en `iPhone16_HPC_Kleinkummerfeld 9-4.JPG`; se asignó 1,
  el menor índice positivo libre del grupo `(phone, sample_id)`, y se conservó
  `shot_imputado`. No hay duplicados de `(phone, sample_id, shot)` después de limpiar.

Decisiones y límites:

- Los nombres se interpretan por prefijos de cámara, priorizando el más largo.
  Se normalizan diéresis alemanas, `ß` y comas para cotejar IDs con la plantilla.
- La codificación one-hot usa las cinco cámaras del catálogo de metadatos y
  las orientaciones fijas `[1, 3, 6, 8]`. No aprende categorías de los objetivos
  ni ajusta escalado o PCA; cualquier transformación aprendida deberá ajustarse
  dentro de cada partición de entrenamiento.
- `sample_id`, `archivo` y las rutas se conservan como identificadores, fuera
  de `X`. Las rutas escritas en CSV son relativas a la raíz del proyecto.
- Las cámaras son distintas entre conjuntos. Además, 124 fotos de entrenamiento
  no tienen dimensiones nativas; no se puede atribuir directamente el PPM del
  catálogo a sus píxeles. No se corrigió escala física: faltan garantías sobre
  redimensionado o recorte. Esta es una limitación para futuros atributos.

Salidas en `datos/procesado/`, ignoradas por Git:

| CSV | Filas × columnas | Contenido |
| --- | --- | --- |
| `entrenamiento.csv` | 127 × 25 | Metadatos y objetivos verificados, antes de limpiar. |
| `test.csv` | 35 × 15 | Metadatos de prueba; conserva el `shot` faltante original. |
| `entrenamiento_limpio.csv` | 127 × 33 | Entrenamiento codificado y bandera de imputación. |
| `test_limpio.csv` | 35 × 23 | Prueba codificada, sin objetivos y sin faltantes. |
| `X_entrenamiento.csv` | 127 × 16 | Atributos disponibles en inferencia. |
| `y_entrenamiento.csv` | 127 × 11 | Curvas objetivo. |
| `ids_entrenamiento.csv` | 127 × 2 | Archivo y suelo para agrupar por muestra. |
| `X_test.csv` | 35 × 16 | Mismo esquema de atributos que entrenamiento. |
| `ids_test.csv` | 35 × 2 | Identificadores de prueba. |

Los CSV limpios y las matrices no contienen faltantes. La implementación
reutilizable está en `src/preprocesamiento.py`, con pruebas de rechazo de datos
inválidos en `tests/test_preprocesamiento.py`. Código, revisión, ejecución y
documentación de esta etapa contaron con asistencia de Codex.
