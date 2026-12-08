# Registro de tareas y avance

Entrega: **4 de diciembre de 2026**, según asignatura publicada en Microsoft Teams.
Los criterios académicos se resumen en [AGENTS.md](AGENTS.md); la preparación
del entorno está en [DEVELOPMENT.md](DEVELOPMENT.md).

## Cómo mantener este registro

- `[x]`: terminado con evidencia; `[ ]`: pendiente, parcial o sin verificar.
- Cada identificador es estable. Para una tarea en curso, añadir
  `En curso — responsable — fecha — siguiente paso` a su descripción.
- Al cerrar una tarea, añadir fecha y evidencia: archivo, comando comprobado,
  identificador de experimento o captura. Si está bloqueada, indicar el motivo.
- Completar las subtareas antes de cerrar su tarea principal. No marcar como
  ejecutado un análisis solo porque existe su libreta.
- Usar `experimentos.csv` para los resultados; este archivo registra trabajo,
  decisiones y pendientes. No completar puntuaciones que no se hayan obtenido.
- Las mejoras opcionales pueden descartarse con justificación. No son un
  requisito para entregar una línea base válida y un reporte honesto.

Estado inicial (antes de las comprobaciones registradas en las etapas siguientes):
Hay tres libretas con salidas guardadas, sin reejecución completa comprobada.
`datos/` contiene el descargador, `leaderboard/` no contiene evidencias y
`experimentos.csv` solo contiene su encabezado. Esto no permite afirmar que
no existan resultados externos: si los hay, incorporarlos con evidencia.

## Etapa 1. Alcance, requisitos y organización

- [x] **ORG-01** Registrar las reglas de trabajo y la rúbrica en
      [AGENTS.md](AGENTS.md), incluida la extensión al 04/12/2026.
- [x] **ORG-02** Preparar documentación local del problema, datos y reglas en
      [docs/](docs/).
- [x] **ORG-03** Confirmar contra Kaggle los requisitos antes de entrenar.
  - [x] Verificar objetivos, unidades, métrica, archivos y formato de entrega.
  - [x] Comprobar restricciones de datos externos, pesos y publicación.
  - [x] Registrar fuentes y corregir diferencias con la documentación local.
  - Cierre por confirmación del usuario (07/12/2026); sin nueva verificación de Codex.
- [x] **ORG-04** Definir integrantes, usuarios Kaggle y responsabilidades.
      Cierre por confirmación del usuario (07/12/2026).
- [x] **ORG-05** Definir recursos y tiempo máximo por experimento, sin incluir
      información personal del equipo de cómputo en la documentación pública.
      Cierre por indicación del usuario (08/12/2026).
- [x] **ORG-06** Añadir una licencia abierta y comprobar la visibilidad del
      repositorio para la entrega; publicar solo con autorización.
  - [x] Añadir licencia MIT en `LICENSE` y declararla en `pyproject.toml`
        (03/12/2026).
  - [x] Comprobar la visibilidad pública del repositorio para la entrega.
        Cierre por confirmación del usuario (07/12/2026); sin nueva verificación de Codex.
- [x] **ORG-07** Revisar y guardar los cambios del proyecto mediante commits
      propios de cada integrante; no confundir archivos locales con commits entregados.
      Cierre por indicación del usuario (08/12/2026).

## Etapa 2. Entorno y calidad de código

- [x] **ENV-01** Configurar uv y separar dependencias base, `dev`, `notebooks`
      y `vision` en [pyproject.toml](pyproject.toml), con bloqueo coherente.
- [x] **ENV-02** Documentar instalación, ejecución y mantenimiento en
      [DEVELOPMENT.md](DEVELOPMENT.md), sin referencias a un equipo personal.
- [x] **ENV-03** Incorporar y configurar Ruff y ty.
- [x] **ENV-04** Comprobar importaciones básicas y coherencia del bloqueo.
      Evidencia: comprobaciones de uv realizadas durante la preparación del entorno.
- [x] **ENV-05** Resolver los hallazgos de calidad existentes (07/12/2026).
  - [x] Ordenar imports en `01_preprocesamiento.ipynb` y `03_eda.ipynb` (y también en `04` y `05`).
  - [x] Revisar la variable de bucle no utilizada en preprocesamiento (`B007`).
  - [x] Revisar la captura de `p` en la lambda de percentiles del EDA (`B023`).
  - [x] Aplicar y revisar formato en los archivos señalados por Ruff.
  - [x] Ejecutar Ruff y ty sobre el alcance completo configurado.
  - Evidencia: `ruff check .` (`All checks passed!`), `ruff format --check .` (`21 files already formatted`), `ty check` (`All checks passed!`), `unittest` (36/36 OK) y `doctest` de `src/metrica.py` y `src/preprocesamiento.py` OK.
- [x] **ENV-06** Comprobar la instalación desde un clon limpio y documentar
      cualquier paso manual necesario (07/12/2026).
  - Evidencia: copia limpia de archivos rastreados en `5c7cbd3` (sin `.venv/` ni datos) instalada desde cero con `uv 0.13.12` (`--offline` usando caché local de uv): `uv lock --check`, `uv sync --locked` (124 paquetes), importaciones base + `src.metrica`, `ty check`, `unittest` (12/12 OK en `5c7cbd3`; 36/36 en el árbol actual), `doctest` y `uv sync --locked --group vision` (16 paquetes adicionales: `torch`, `torchvision`, `timm`). Pasos manuales documentados en [DEVELOPMENT.md](DEVELOPMENT.md).
- [x] **ENV-07** Revisar `.gitignore` antes de cada entrega: excluir datos,
      credenciales, cachés, pesos y artefactos temporales (07/12/2026).
  - Evidencia: auditoría con `git ls-files` (0 archivos sensibles/datos/pesos rastreados), actualización de [.gitignore](.gitignore) con reglas para credenciales, pesos de modelos, cachés y temporales, y verificación con `git check-ignore -v` (respetando `!datos/descargar.py` y `!datos/.gitkeep`).

## Etapa 3. Datos y preprocesamiento

- [x] **DAT-01** Disponer de [datos/descargar.py](datos/descargar.py).
- [x] **DAT-02** Disponer de las libretas de preprocesamiento y limpieza con
      salidas guardadas; reproducción completa comprobada el 07/12/2026 (DAT-05).
- [x] **DAT-03** Preparar los datos reales para ejecutar el flujo (07/12/2026).
      Flujo local comprobado; reglas aceptadas y credenciales de cada integrante
      configuradas, según confirmación del usuario (07/12/2026).
  - [x] Configurar credenciales fuera del repositorio.
        Configuración de cada integrante confirmada por el usuario; Codex no
        inspeccionó credenciales ni comprobó autenticación remota.
  - [x] Aceptar las reglas personalmente en Kaggle, si corresponde.
        Aceptación confirmada por el usuario (07/12/2026).
  - [x] Revisar la extracción y eliminación de ZIP del descargador antes de
        ejecutarlo sobre una carpeta con archivos existentes.
  - [x] Descargar o localizar los datos sin sobrescribir originales útiles.
  - [x] Inventariar rutas, CSV, muestras, fotografías y cámaras disponibles.
  - Evidencia inicial: `uv run --locked python datos/descargar.py --solo-extraer`
        (opción de la versión anterior); 165 archivos extraídos y ZIP conservado.
        A petición del usuario, el descargador se simplificó el 07/12/2026:
        reutiliza el ZIP local, conserva el comprimido y se detiene si ya hay
        archivos extraídos. Comando actual: `uv run --locked python datos/descargar.py`.
- [x] **DAT-04** Confirmar el esquema con los archivos reales (07/12/2026).
  - [x] Verificar identificadores y las once columnas objetivo contra la plantilla.
  - [x] Comprobar rangos, monotonía, valor final, faltantes y duplicados.
  - [x] Revisar correspondencia entre etiquetas, imágenes y cámaras.
  - [x] Examinar resolución física, EXIF, dimensiones e imágenes ilegibles.
  - Evidencia: inventario y SHA-256 del ZIP en [docs/datos.md](docs/datos.md);
        24/10 suelos, 127/35 fotos, cinco cámaras, 162 imágenes decodificadas
        sin errores ni duplicados exactos. Limitación: 124 fotos de entrenamiento
        no tienen dimensiones nativas; el PPM no se aplicó ni corrigió.
- [x] **DAT-05** Reejecutar preprocesamiento y limpieza desde los originales
      (07/12/2026).
  - [x] Revisar parseo de nombres, imputación de `shot` y codificación categórica.
  - [x] Separar identificadores, atributos disponibles en inferencia y objetivos.
  - [x] Evitar ajustes globales de transformaciones antes de la validación.
  - [x] Documentar salidas generadas, orden de ejecución y decisiones de limpieza.
  - Evidencia: libretas 01 y 02 ejecutadas completas con `uv run --locked jupyter
        nbconvert --to notebook --execute --inplace`; nueve CSV en `datos/procesado/`.
        Implementación reutilizable en `src/preprocesamiento.py`; prueba sin
        objetivos de plantilla, un `shot` imputado y matrices limpias sin faltantes.
        Ruff, formato, ty y doctest comprobados. La versión inicial pasó 22
        pruebas; tras simplificar el descargador se retiraron sus tres pruebas
        de extracción avanzada y permanecen 19 pruebas de métrica y preprocesamiento;
        36 en total con `tests/test_entrega.py`.

## Etapa 4. Exploración que oriente decisiones

- [x] **EDA-01** Disponer de [01-exploracion.ipynb](libretas/01-exploracion.ipynb)
      con gráficas y salidas guardadas. Integra preprocesamiento, limpieza y
      exploración. Las tres libretas de origen se conservan como respaldo.
- [x] **EDA-02** Reejecutar y revisar la exploración con los datos disponibles.
  - [x] Analizar curvas, variabilidad por suelo y cobertura de fotografías.
  - [x] Comparar cámaras, escala y diferencias entre entrenamiento y prueba.
  - [x] Distinguir análisis descriptivos con etiquetas de atributos predictivos:
        los percentiles o grupos derivados del objetivo no son entradas de inferencia.
  - [x] Distinguir la clasificación exploratoria de texturas del objetivo final
        de regresión de curvas y su evaluación EMD.
- [x] **EDA-03** Convertir hallazgos en decisiones justificadas sobre partición,
      preprocesamiento y atributos; incluir las conclusiones en el README.
  - Evidencia (07/12/2026): ejecución completa de `03_eda.ipynb` sobre las tablas
    de la 01. Resultados y decisiones en las secciones 2 y 3 del README.

## Etapa 5. Métrica y protocolo de validación

- [x] **VAL-01** Documentar y tipar [src/metrica.py](src/metrica.py).
- [x] **VAL-02** Proteger dimensiones y valores finitos y convertir a flotantes
      antes de la resta, evitando desbordamientos de enteros sin signo.
- [x] **VAL-03** Añadir [pruebas de la métrica](tests/test_metrica.py).
      Evidencia: 12 pruebas y el ejemplo doctest pasaron, junto con Ruff del código
      cambiado y ty, durante la revisión de la métrica.
- [x] **VAL-04** Contrastar la implementación con la especificación oficial
      (08/12/2026).
  - Evidencia: [sección Evaluation de Kaggle](https://www.kaggle.com/competitions/soil-grain-size-from-photos/overview/evaluation)
    y [captura de su ecuación](docs/EMD_formula.png), cuyo origen confirmó el
    usuario. Coinciden los porcentajes acumulados, la suma de los diez errores
    absolutos ponderados por el ancho en `log10` y el promedio por suelo.
    Se comprobó el cálculo por separado con la curva constante sobre 24 suelos.
    El contraste corresponde a la especificación publicada.
- [x] **VAL-05** Definir un protocolo antes de comparar modelos.
  - [x] Separar por `sample_id` con cinco folds de cuatro o cinco suelos.
  - [x] Documentar que la validación mide transferencia a suelos nuevos con
        las cámaras de entrenamiento y que las cámaras de prueba son distintas.
  - [x] Guardar asignaciones y configuración en `datos/procesado/validacion/`.
        El reparto es determinista y se genera sin barajar ni usar semilla.
  - [x] Definir que los ajustes aprendidos se hagan dentro de cada fold de
        entrenamiento y que se promedien las predicciones de las fotos por suelo.
- [x] **VAL-06** Implementar el protocolo reutilizable en `src/` y presentarlo
      en una libreta de validación y línea base.
- [x] **VAL-07** Comprobar ausencia de solapamiento entre grupos y calcular
      EMD por partición, promedio, dispersión y errores por muestra.
  - Evidencia: ejecución de [02-validacion-y-linea-base.ipynb](libretas/02-validacion-y-linea-base.ipynb)
    con [src/validacion.py](src/validacion.py), 24 suelos y 48 predicciones de validación.

## Etapa 6. Línea base reproducible

- [x] **BASE-01** Implementar referencias simples con el mismo protocolo.
  - [x] Evaluar la curva constante descrita por la organización.
  - [x] Evaluar una curva promedio calculada solo con el entrenamiento de cada
        partición como referencia trivial del proyecto.
  - [x] Comparar resultados y guardar predicciones de validación.
- [x] **BASE-02** Probar el flujo con una ejecución pequeña antes de entrenar
      modelos costosos.
  - Evidencia: se ejecutaron ambas referencias con los 24 suelos sin usar redes.
- [x] **BASE-03** Registrar cada ejecución en `experimentos.csv`, respetando
      su esquema: partición, parámetros, transformaciones, semilla y resultados.
- [x] **BASE-04** Incorporar resultados medidos y limitaciones en el README.

## Etapa 7. Mejoras y selección del modelo

- [x] **MOD-01** Elegir hipótesis de mejora apoyadas por la exploración.
  - [x] Usar Ridge sobre atributos de imagen como primer candidato.
  - [x] Agregar fotos por suelo y documentar por qué el PPM nativo no basta
        para convertir los atributos de todas las fotos a escala física.
  - [x] Usar transferencia con ResNet18 de ImageNet y dejar el ajuste de
        `layer4` como opción según los recursos disponibles.
- [x] **MOD-02** Implementar candidatos en `src/` y explicar su uso en libretas.
  - Evidencia: [src/modelos.py](src/modelos.py) y
    [03-modelos.ipynb](libretas/03-modelos.ipynb).
- [x] **MOD-03** Evaluar mejoras una a una con el protocolo fijado.
  - [x] Ajustar `alpha` de Ridge por EMD con validación interna a cada fold.
  - [x] Registrar resultados negativos y coste de entrenamiento.
  - [x] Comparar todos los candidatos con la línea base y analizar variabilidad.
  - [x] Limitar la búsqueda inicial de Ridge a cuatro valores de `alpha`.
  - Evidencia: experimentos 4, 5, 6 y 8 evaluados sobre los mismos cinco folds
    guardados. `layer4` obtuvo 41.9637 de EMD por suelo frente a 57.1004 de
    Ridge. El ajuste de 20 épocas por fold y su predicción tomaron 1032.9 s
    en CPU. El experimento histórico 2 documenta el resultado desfavorable
    del ajuste de toda la red.
- [x] **MOD-04** Elegir y justificar el modelo final con hiperparámetros,
      transformaciones y posprocesamiento explícitos.
- [x] **MOD-05** Entrenar el modelo final, medir su duración y documentar cómo
      regenerar sus artefactos sin versionar pesos grandes.
  - Evidencia: experimento 9. ResNet18 con `layer4` y cabeza monótona ajustada
    durante 20 épocas con los 24 suelos, según la comparación del experimento 8.
    El ajuste final tomó 250.7 s en CPU. Se regenera con la libreta 04 y las
    duraciones se guardan en `datos/procesado/entrega/registro.json`.

## Etapa 8. Inferencia, entregas y evidencias

- [x] **SUB-01** Implementar inferencia reproducible hasta `submission.csv`.
  - [x] Aplicar transformaciones aprendidas y agregación por muestra.
  - [x] Justificar y validar el posprocesamiento de curvas.
  - [x] Comprobar columnas y orden contra `sample_submission.csv` real.
  - [x] Comprobar cobertura exacta de identificadores, sin duplicados ni extras.
  - [x] Comprobar valores finitos, rango 0–100, monotonía y final exactamente 100.
  - [x] Probar que las comprobaciones rechazan una entrega inválida.
  - Evidencia: CSV local validado con 10 filas y 12 columnas, registro con
    SHA-256 y casos inválidos cubiertos por `tests/test_entrega.py`.
- [x] **SUB-02** Documentar la generación del envío en
      [04-envio-final.ipynb](libretas/04-envio-final.ipynb), ejecutada de principio a fin.
- [ ] **SUB-03** Solicitar autorización antes de enviar a Kaggle; realizar y
      registrar al menos un envío válido cuando se autorice.
- [ ] **SUB-04** Relacionar cada envío con experimento, commit y puntuación local.
- [ ] **SUB-05** Comparar validación con leaderboard público en varios envíos
      autorizados y discutir discrepancias sin sobreajustar a la tabla.
- [ ] **SUB-06** Obtener puntuaciones pública/privada disponibles, tabla privada
      final, posición equivalente y número de equipos; justificar el cálculo.
- [ ] **SUB-07** Guardar capturas del mejor envío y la posición en `leaderboard/`.

## Etapa 9. Reporte académico y reproducción final

- [x] **REP-01** Crear el README con las nueve secciones pedidas por el profesor.
      La estructura existe, pero varias secciones siguen pendientes de resultados.
- [ ] **REP-02** Completar el reporte en el orden requerido.
  - [ ] Problema: objetivos, datos, métrica y por qué tiene sentido.
  - [ ] Datos: hallazgos exploratorios que cambiaron decisiones.
  - [ ] Validación: protocolo justificado y tabla local/leaderboard discutida.
  - [ ] Modelado: línea base, mejoras medidas y lo que no funcionó.
  - [ ] Modelo final: configuración, selección y tiempo de entrenamiento.
  - [ ] Resultado: puntuaciones, posición equivalente, equipos y capturas.
  - [ ] Trabajo futuro: propuestas ligadas a limitaciones observadas.
  - [ ] Equipo/IA: usuarios Kaggle, contribuciones y uso concreto de asistentes.
  - [ ] Reproducción: comandos ordenados desde clon limpio hasta el envío.
- [ ] **REP-03** Citar ideas, código, libretas y pesos externos utilizados.
- [ ] **REP-04** Corregir enlaces internos de `docs/` que aún apuntan a nombres
      ingleses ausentes (`overview_en.md`, `data_en.md`, `rules_en.md`).
- [ ] **REP-05** Revisar coherencia entre reporte, código, bitácora y evidencias;
      distinguir mediciones, hipótesis y trabajo pendiente.
- [ ] **REP-06** Reproducir el flujo final sin ajustes manuales ocultos y ejecutar
      pruebas, doctest, Ruff y ty. Registrar limitaciones si alguna etapa no corre.

## Etapa 10. Entrega y defensa

- [ ] **FIN-01** Revisar el repositorio público: licencia, integrantes, commits,
      fuentes, declaración de IA y ausencia de datos o secretos.
- [ ] **FIN-02** Preparar enlace de GitHub y capturas para Teams.
- [ ] **FIN-03** Verificar el commit que se entrega antes del corte del
      04/12/2026 a las 23:59, según las instrucciones académicas registradas.
- [ ] **FIN-04** Entregar en Teams y conservar comprobante; la preparación
      de este registro no autoriza publicaciones ni envíos externos.
- [ ] **FIN-05** Agendar la defensa del equipo.
- [ ] **FIN-06** Preparar a cada integrante para explicar cualquier parte.
  - [ ] Explicar la fórmula EMD y sus pruebas con un ejemplo numérico.
  - [ ] Justificar grupos, cambios de cámara y prevención de fuga.
  - [ ] Interpretar gráficas y experimentos, incluidos intentos fallidos.
  - [ ] Explicar hiperparámetros, posprocesamiento y limitaciones.
  - [ ] Poder ejecutar y explicar el código asistido por IA.
