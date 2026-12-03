# Descripción de los datos

## Archivos proporcionados

| Archivo o recurso                              | Contenido                                                                                                                                                           |
| ---------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `train.csv`                                    | Distribuciones granulométricas acumuladas de las 24 muestras de entrenamiento; una fila por muestra.                                                                |
| `test.csv`                                     | Identificadores de las muestras que se deben predecir, sin sus distribuciones reales.                                                                               |
| `sample_submission.csv`                        | Plantilla de entrega con todos los identificadores de prueba y predicciones de ejemplo.                                                                             |
| Carpetas de imágenes de entrenamiento y prueba | Varias fotografías por muestra. La descripción original las identifica como `All_Photos_training/test`; comprobar las rutas exactas después de descargar los datos. |
| `ppm.csv`                                      | Resolución en píxeles por milímetro (PPM) y especificaciones técnicas de cada cámara.                                                                               |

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

- Una fila por cada `sample_id` de `test.csv`, sin duplicados, omisiones ni extras.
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
- Examinar `ppm.csv` antes de redimensionar imágenes, para tener en cuenta cómo
  cambia la escala física representada por cada píxel.

La métrica se describe en [el resumen de la competencia](overview_en.md).
