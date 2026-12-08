# Predicción de distribuciones granulométricas a partir de imágenes

## Objetivo

Predecir la distribución granulométrica acumulada de muestras de suelo a partir
de fotografías de su superficie. Para cada muestra se estiman los porcentajes
de masa con partículas menores que once diámetros fijos definidos por
DIN EN ISO 14688-1, desde 0.002 hasta 200 mm.

La granulometría influye en el drenaje, el asentamiento y la respuesta del suelo
ante las heladas y la erosión. Estimarla mediante imágenes podría reducir el
tiempo necesario para caracterizar suelos y apoyar el control de calidad en obra.

La competencia forma parte de [Geotechnical Resilience via Intelligent Design
(GRID)](https://grid.boku.ac.at/), una iniciativa europea de investigación en
geotecnia basada en datos.

## Evaluación

La métrica es la distancia Earth Mover’s Distance (EMD), también denominada
Wasserstein-1, ponderada sobre el eje logarítmico de diámetros. Para cada muestra:

$$
\mathrm{EMD} = \sum_{i=1}^{10}
\left|F_i - \widehat{F}_i\right|
\left[\log_{10}(x_{i+1}) - \log_{10}(x_i)\right]
$$

- $F_i$: porcentaje acumulado real en el diámetro $x_i$.
- $\widehat{F}_i$: porcentaje acumulado predicho en ese diámetro.
- $x_i$: diámetro de partícula, en milímetros.

Los once diámetros son:

```text
0.002, 0.0063, 0.02, 0.063, 0.2, 0.63, 2, 6.3, 20, 63, 200
```

La suma utiliza los diez intervalos entre esos puntos. Geométricamente, mide el
área entre las curvas acumuladas sobre el eje logarítmico. Los intervalos tienen
anchos logarítmicos similares, por lo que los errores en las fracciones finas y
gruesas reciben pesos similares.

La puntuación final es el promedio de EMD entre las muestras evaluadas.
**Menor es mejor**: la métrica está en el intervalo de 0 a 500 y el valor 0
corresponde a una predicción perfecta para curvas válidas.

Se contrastó [la implementación local](../src/metrica.py) con la especificación
de [Evaluation de Kaggle](https://www.kaggle.com/competitions/soil-grain-size-from-photos/overview/evaluation)
y la [captura de su ecuación](EMD_formula.png). Coinciden la escala de los
porcentajes, el uso del extremo izquierdo en cada uno de los diez intervalos,
los pesos en `log10` y el promedio por suelo. Esta comprobación se hizo sobre
la fórmula publicada. Las puntuaciones de Kaggle se registran por separado.

## Línea base proporcionada

La línea base ignora las imágenes y asigna aproximadamente el 9.09 % de la masa
a cada una de las once fracciones granulométricas. Produce la misma curva
acumulada para todas las muestras:

```csv
sample_id,0.002,0.0063,0.02,0.063,0.2,0.63,2,6.3,20,63,200
TEST_XX,9.09,18.18,27.27,36.36,45.45,54.55,63.64,72.73,81.82,90.91,100.00
```

## Clasificación pública y privada

Durante la competencia solo se muestra la puntuación pública. La clasificación
final se determina mediante la puntuación del conjunto privado.

## Entrega de predicciones

Se entrega un CSV con una fila por muestra de prueba y los once porcentajes
acumulados. Las predicciones deben estar entre 0 y 100, ser no decrecientes y
terminar exactamente en 100 para el diámetro de 200 mm. No hay partículas
mayores que ese tamaño en las muestras del conjunto.

Consultar [la descripción de datos](data_en.md) para el esquema y las
validaciones de entrega. Usar los encabezados exactos del archivo
`sample_submission.csv` descargado: el texto original de Overview alternaba
`2.0` y `2`, mientras que Data especifica `2`.

## Documentación relacionada

- [Descripción de datos](data_en.md).
- [Resumen de reglas](rules_en.md).
- [Competencia en Kaggle](https://www.kaggle.com/competitions/soil-grain-size-from-photos/).
