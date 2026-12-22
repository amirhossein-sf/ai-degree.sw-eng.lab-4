# Previsión de demanda eléctrica (REE / MLSoft)

Aplicación Python con interfaz Streamlit para cargar y validar un CSV de demanda eléctrica, preprocesar valores nulos, dividir la serie de forma cronológica, entrenar modelos de previsión, evaluarlos con MAE/RMSE/MAPE, optimizar por rejilla y persistir el modelo con joblib.

> **Curso:** Ingeniería del Software · **Práctica:** 5 · **Grupo:** L
> **Fecha:** 2026-12-22 · **Repositorio:** `amirhossein-sf/ai-degree.sw-eng.lab-4`
> **Memoria académica:** `docs/memoria-5/` (PDF con `quarto render docs/memoria-5 --to typst`, salida `_book/practica-5/Grupo_L_Memoria_Practica_5_V1.0.pdf`)

---

## Qué hace la aplicación

El flujo completo vive en `src/`; la GUI es una capa fina sobre esos módulos:

- **Carga y validación** (`src/data/loader.py`): detecta el formato del CSV, exige las columnas `Hora` y `Real`, convierte tipos y ordena por fecha.
- **Preprocesado** (`src/data/preprocessing.py`): filtra a `Hora`/`Real`, informa de nulos y los trata con `drop`, `mean`, `rolling_median` (ventana) o `constant`.
- **División** (`src/data/splitter.py`): separación temporal entrenamiento/test, siempre ordenada y sin barajar; acepta tamaños en filas o en duración (`30d`, `24h`, `12M`...).
- **Modelos** (`src/models/forecast_models.py`): `Naive`, `SeasonalNaive(k)`, `MovingAverage(k)`, `ExponentialSmoothing(alpha)` y `LinearRegressor(lags)`. El periodo estacional es `k × paso detectado`, nunca un 288 fijo.
- **Métricas** (`src/evaluation/metrics.py`): MAE y RMSE primarias; MAPE secundario zero-safe en porcentaje (excluye las observaciones con objetivo cero y devuelve 0 si todas son cero).
- **Optimización** (`src/evaluation/optimizer.py`): rejilla completa con selección por mínimo MAPE y RMSE como desempate.
- **Persistencia** (`src/models/persistence.py`): guardar y cargar modelos `.joblib`, y reentrenar conservando clase y parámetros.
- **GUI** (`src/ui/app.py`): una única página Streamlit con seis apartados.

---

## Requisitos e instalación

Python 3.12, la versión que fija la CI del repositorio (ver `.github/workflows/ci.yml`). Las dependencias están declaradas en `requirements.txt`: `pandas`, `numpy`, `scikit-learn`, `statsmodels`, `joblib`, `streamlit`, `pytest` y `pytest-cov`.

```bash
# 1. Crear y activar el entorno virtual (desde la raíz del repositorio)
python3 -m venv .venv
source .venv/bin/activate        # En Windows: .venv\Scripts\activate

# 2. Instalar las dependencias
pip install -r requirements.txt
```

---

## Arranque rápido

```bash
# GUI Streamlit (src/ui/app.py) en el navegador local
python -m src

# Equivalente directo
streamlit run src/ui/app.py

# Smoke del pipeline: entrena la rejilla, guarda/carga el óptimo y lo reentrena
python -m src.evaluation.pipeline --smoke

# Pruebas
pytest
```

`python -m src` ejecuta `src/__main__.py`, que arranca Streamlit sobre `src/ui/app.py`. No se necesitan servicios externos.

---

## Comparar dos modelos por consola

Desde la raíz, con el entorno virtual activo, ejecuta uno de estos ejemplos.

```bash
python -m src.cli data/sample/dataset_demo.csv --train 140 --test 60
python -m src.cli /ruta/Dataset_Prevision_Demanda.csv --train 12M --test 1M
```

Omite ambas opciones para introducir las ventanas en consola. Usa dos tamaños en filas o dos duraciones. La primera ventana empieza en el primer registro válido. La segunda comienza al acabar la primera.

Si faltan datos, el menú solicita una estrategia y confirmación. La media histórica y la mediana de la ventana anterior evitan usar observaciones futuras. Si falta historial al inicio, elimina las filas o indica una constante. Las fechas duplicadas requieren corregir el CSV.

La consola muestra el MAE de entrenamiento del suavizado a un paso y compara la regresión y el suavizado sobre el mismo test mediante MAE, RMSE y MAPE. Solo puntúa consumos observados. Un pronóstico mensual se genera de una vez, sin actualizar el modelo con consumos del mes.

## Manual de la GUI

`python -m src` abre una única página con seis apartados numerados. Las capturas son de la propia GUI, tomadas el 2026-12-16 sobre una porción demo de 5000 filas del dataset real.

### 1. Cargar datos

Sube un CSV con el selector de ficheros o escribe una ruta local y pulsa «Cargar CSV». El loader exige las columnas `Hora` y `Real` (formato detallado en [Usar tus propios datos](#usar-tus-propios-datos)). Si el fichero es inválido, el error se muestra en pantalla sin interrumpir la aplicación.

![Carga de CSV](docs/shared/assets/screenshots/app-us2-01-carga.png)

### 2. Informe de nulos y preprocesado

Tras cargar se muestran la vista previa (texto y tabla) y cuatro métricas del informe de nulos: filas totales, nulos en `Hora`, nulos en `Real` y filas afectadas. Elige la estrategia (`drop`, `mean`, `rolling_median` con su ventana o `constant` con su valor), marca la casilla de confirmación y pulsa «Aplicar preprocesado»; sin confirmación el botón permanece deshabilitado.

![Estrategia de preprocesado](docs/shared/assets/screenshots/app-us2-03-preprocesado.png)

### 3. División cronológica train/test

Aparece solo tras el preprocesado. Indica las filas de entrenamiento y de test (por defecto 70/30) y pulsa «Dividir (cronológico)». La división es temporal, nunca aleatoria, y muestra los tamaños resultantes.

![División cronológica](docs/shared/assets/screenshots/app-us2-04-division.png)

### 4. Modelo y horizonte

Elige el modelo: `Naive`, `SeasonalNaive` (con `k` estacional), `MovingAverage` (con ventana `k`), suavizado exponencial simple (peso del último dato entre 0,01 y 1) o `LinearRegressor` (con retardos separados por comas). Indica el horizonte de pronóstico y pulsa «Entrenar modelo seleccionado». Se muestran la tabla MAE/RMSE/MAPE sobre test, el gráfico de la serie real frente a la predicha y el pronóstico futuro del horizonte elegido.

![Modelo, entrenamiento y métricas](docs/shared/assets/screenshots/app-us2-02-entrenamiento.png)

### 5. Optimización por rejilla

La rejilla compara 12 candidatos. Incluye `Naive`, `SeasonalNaive` (k = 1, 12 y 288), `MovingAverage` (k = 1, 3, 6 y 12), `LinearRegressor` (uno, dos o tres retardos consecutivos) y suavizado exponencial simple (alpha = 0,3). Pulsa «Optimizar (rejilla completa)» para ver la clasificación por MAPE con desempate por RMSE.

![Modelo optimizado](docs/shared/assets/screenshots/app-us2-05-optimizacion.png)

### 6. Guardar, cargar y reentrenar

Con la ruta `.joblib` indicada puedes guardar el modelo actual (optimizado, entrenado o cargado), cargarlo de nuevo o reentrenarlo sobre los datos preprocesados. La metadata del modelo cargado se muestra en JSON.

![Guardar, cargar y reentrenar](docs/shared/assets/screenshots/app-us2-06-persistencia.png)

---

## Usar tus propios datos

`load_demand_csv` acepta:

- Extensión `.csv` y codificación UTF-8.
- Separador detectado automáticamente entre coma, punto y coma, tabulador y barra vertical; la primera fila es la cabecera.
- Columnas obligatorias: `Hora` (fecha/hora convertible con pandas) y `Real` (numérica).
- Columnas opcionales numéricas: `Prevista` y `Programada` (se cargan, pero nunca se usan como predictoras).
- Las filas se ordenan por `Hora`. Las fechas no convertibles quedan como `NaT` y los valores no numéricos como `NaN`, que el preprocesado trata después como nulos.
- Un fichero vacío, sin cabecera válida o con extensión distinta de `.csv` produce un error visible en la GUI.

---

## Datos de demostración

`data/sample/dataset_demo.csv` contiene la cabecera y las primeras 200 filas de datos de `Dataset_Prevision_Demanda.csv`:

```text
Hora,Real,Prevista,Programada
```

Para probar la aplicación con él: en «1. Cargar datos» escribe `data/sample/dataset_demo.csv` en el campo de ruta y pulsa «Cargar CSV». Después aplica un preprocesado, divide (con 200 filas, los valores por defecto son 140 de entrenamiento y 60 de test) y entrena u optimiza. El smoke del pipeline no usa este fichero: genera datos sintéticos en memoria.

---

## Pruebas

`requirements.txt` declara `pytest` y `pytest-cov`, así que la suite puede ejecutarse con o sin cobertura:

```bash
pytest
pytest --cov=src --cov-report=term-missing
```

`pyproject.toml` fija `testpaths = ["tests"]`. Alcance actual de la suite:

- `tests/test_cli.py`: flujo por consola (`src/cli.py`), imputación causal y validación de ventanas.
- `tests/test_loader.py`: carga, conversión de tipos, previsualización y errores de CSV.
- `tests/test_metrics.py`: MAE, RMSE y política zero-safe de MAPE.
- `tests/test_models_forecast.py`: los cuatro modelos iniciales (`Naive`, `SeasonalNaive`, `MovingAverage`, `LinearRegressor`) y el contrato de datos.
- `tests/test_pipeline.py`: optimizador, persistencia, reentrenamiento y smoke del pipeline.
- `tests/test_preprocessing.py`: estrategias de tratamiento de nulos y sus errores.
- `tests/test_smoothing.py`: `ExponentialSmoothing`, persistencia, reentrenamiento y validación de `alpha`.
- `tests/test_splitter.py`: división temporal por filas y por duración, y `parse_window_spec`.

No hay pruebas automatizadas de la GUI Streamlit (`src/ui/app.py`).

---

## Integración continua (CI)

El flujo está definido en `.github/workflows/ci.yml` (GitHub Actions). Su primera ejecución en verde registrada fue el run `49946862786` (commit `6cc2eee`, Python 3.12.16: 38 tests aprobados y 62 % de cobertura total; ver `docs/memoria-5/chapters/03-flujo-ci.qmd`), y tras la PR #27 la batería completa pasa **49 tests** en 8 ficheros (ver `docs/memoria-5/chapters/02-plan-de-pruebas.qmd`).

**Disparadores:** push a `main` y `develop`, y pull requests hacia `main`.

**Fases del manual y su paso en el workflow:**

1. Preparar el entorno: `actions/checkout@v4` descarga el repositorio.
2. Configurar Python: `actions/setup-python@v5` con Python 3.12 y caché de `pip`.
3. Instalar dependencias: `pip install -r requirements.txt pytest pytest-cov`.
4. Verificar y probar: `python -m compileall src` comprueba que el código compila y `pytest --cov=src --cov-report=term-missing` ejecuta la suite con cobertura.

Para reproducirlo en local basta ejecutar la misma orden de pruebas:

```bash
pytest --cov=src --cov-report=term-missing
```

La rama `main` está protegida por `.github/workflows/main-guard.yml`, que revierte cualquier push directo no autorizado y conserva el commit en una rama `rescue/`.

---

## Estructura del proyecto

```text
.
├── README.md
├── requirements.txt
├── data/sample/          # CSV de demostración (cabecera + 200 filas)
├── src/
│   ├── __main__.py       # Punto de entrada para `python -m src`
│   ├── cli.py            # Flujo comparativo por consola (`python -m src.cli`)
│   ├── data/             # loader.py, preprocessing.py, splitter.py
│   ├── models/           # base.py, forecast_models.py, persistence.py
│   ├── evaluation/       # metrics.py, optimizer.py, pipeline.py
│   └── ui/               # app.py (GUI Streamlit)
├── tests/                # Suite pytest
├── docs/                 # Memorias Quarto memoria-4/ y memoria-5/ + archivo compartido (shared/)
└── scripts/              # check-placeholders.sh, check-ci-workflow.py, ...
```
