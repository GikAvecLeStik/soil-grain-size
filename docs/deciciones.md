# Registro de decisiones

Este documento conserva el motivo de las decisiones del proyecto, las
alternativas y sus consecuencias. Las tareas están en [TODOS.md](../TODOS.md)
y los resultados medidos, en [experimentos.csv](../experimentos.csv).

Estados: **adoptada**, **propuesta** o **sustituida**. Una propuesta no equivale
a una implementación ni a un resultado. Al cambiar una decisión, conservar
su entrada y enlazar la que la sustituye.

## DEC-001. Gestionar el entorno con uv

- **Estado:** adoptada.
- **Decisión:** declarar dependencias en `pyproject.toml`, conservar `uv.lock`
  y ejecutar los flujos reproducibles con `uv run --locked`.
- **Motivo:** mantener un entorno trazable y detectar diferencias entre el
  manifiesto y el bloqueo antes de ejecutar.
- **Alternativas:** instalaciones manuales sin bloqueo o un entorno gestionado
  únicamente mediante `requirements.txt`.
- **Consecuencias:** revisar manifiesto y bloqueo juntos; registrar las versiones
  de Python y uv por experimento. No se fija un intérprete de un equipo personal.
- **Evidencia:** [pyproject.toml](../pyproject.toml), [uv.lock](../uv.lock) y
  [DEVELOPMENT.md](../DEVELOPMENT.md).

## DEC-002. Separar herramientas y bibliotecas de redes

- **Estado:** adoptada.
- **Decisión:** incluir `dev` y `notebooks` por defecto y activar `vision`
  explícitamente cuando haga falta.
- **Motivo:** permitir trabajar con datos y modelos clásicos sin instalar
  obligatoriamente las bibliotecas de redes.
- **Alternativa:** instalar siempre todas las dependencias.
- **Consecuencias:** conservar `--group vision` al ejecutar los flujos que lo
  requieran. La disponibilidad de estas bibliotecas no implica que se haya
  seleccionado o entrenado un modelo de redes.
- **Evidencia:** [configuración de grupos](../pyproject.toml).

## DEC-003. Separar cálculo de la métrica y validez de una entrega

- **Estado:** adoptada.
- **Decisión:** calcular la suma discreta local con pesos logarítmicos exactos,
  usando float64 y validando formas, muestras no vacías y valores finitos.
  Comprobar rango, monotonía y valor final en el futuro flujo de entrega.
- **Motivo:** medir también predicciones sin posprocesar sin corregirlas
  silenciosamente, evitando errores por broadcasting o enteros sin signo.
- **Alternativas:** corregir curvas dentro de la métrica o aceptar cualquier
  forma que NumPy pueda combinar implícitamente.
- **Consecuencias:** un error EMD calculable no demuestra que un CSV sea válido.
  El último punto cierra el intervalo y no aporta un sumando de error.
- **Evidencia:** [métrica documentada](../src/metrica.py) y
  [pruebas analíticas](../tests/test_metrica.py) y [contraste con la
  especificación de Kaggle](overview.md#evaluación).

## DEC-004. Usar comprobaciones estáticas y pruebas sin nuevas dependencias

- **Estado:** adoptada.
- **Decisión:** Ruff para lint y formato, ty para tipos, y `unittest` y
  `doctest` de Python para las pruebas actuales de la métrica.
- **Motivo:** detectar errores y documentar comportamientos calculables sin
  añadir un framework de pruebas para el alcance actual.
- **Alternativa:** incorporar un framework adicional desde el inicio.
- **Consecuencias:** las comprobaciones estáticas apuntan a Python 3.11,
  mínimo declarado; no garantizan la reproducción de libretas ni la ausencia
  de fuga de información. Existen hallazgos pendientes en las libretas.
- **Evidencia:** [configuración](../pyproject.toml), [pruebas](../tests/test_metrica.py)
  y [comandos de desarrollo](../DEVELOPMENT.md).

## DEC-005. Validar por muestra de suelo

- **Estado:** adoptada para la validación local.
- **Decisión:** usar cinco folds de `GroupKFold` sin barajar, mantener todas las
  fotografías de cada suelo en el mismo fold y evaluar una curva por suelo.
  Las cámaras de prueba son distintas, por lo que esta validación mide el
  rendimiento en suelos nuevos con las cámaras de entrenamiento.
- **Motivo:** fotografías relacionadas comparten etiqueta; separarlas
  aleatoriamente puede dar una evaluación demasiado optimista.
- **Alternativa descartada como protocolo principal:** partición aleatoria
  por fotografía sin respetar el suelo de origen.
- **Consecuencias:** el reparto queda guardado por suelo. Los modelos deberán
  ajustar transformaciones con el entrenamiento de cada fold y promediar
  las predicciones de sus fotografías antes de calcular la EMD.
- **Evidencia:** [libreta de validación y línea base](../libretas/02-validacion-y-linea-base.ipynb).

## DEC-006. Aplicar una licencia abierta al trabajo propio

- **Estado:** adoptada el 3 de diciembre de 2026, a petición del usuario.
- **Decisión:** usar la [licencia MIT](../LICENSE), conforme al requisito
  académico de contar con una licencia abierta.
- **Motivo:** permitir reutilizar el código y su documentación bajo términos
  conocidos, conservando el aviso de autoría y licencia.
- **Alternativas:** otras licencias abiertas; no se necesitó introducir
  condiciones adicionales para el trabajo propio.
- **Consecuencias:** los datos de Kaggle y los materiales de terceros conservan
  sus propias condiciones. Registrar sus fuentes y licencias cuando se usen.
- **Fuente:** [texto MIT de Open Source Initiative](https://opensource.org/license/mit).

## Decisiones pendientes

- Protocolo concreto de particiones y tratamiento del cambio de cámara.
- Línea base del proyecto y primeros atributos de imagen.
- Uso de escala física, redimensionado y agregación de fotografías.
- Búsqueda de hiperparámetros y selección final mediante validación.
- Posprocesamiento para producir curvas válidas.

Para nuevas entradas, usar el siguiente identificador `DEC-007` y documentar
estado, decisión, motivo, alternativas, consecuencias y evidencia. Añadir
la fecha de adopción cuando se conozca, sin reconstruir fechas no registradas.
Este registro inicial se preparó con asistencia de IA a partir del código y
las decisiones de trabajo documentadas; no acredita experimentos adicionales.
