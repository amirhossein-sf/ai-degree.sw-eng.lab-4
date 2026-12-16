# Desarrollo Ágil con Scrum — Práctica 4 (Grupo L)

> **Universidad de Santiago de Compostela · Grado en Inteligencia Artificial (`2026–2027`)**  
> **Materia:** Ingeniería del Software · **Entrega:** `2026-12-22 23:59`

Aplicación Python con interfaz gráfica para predicción de series temporales (caso **REE / MLSoft**) desarrollada bajo el marco **Scrum** con **Taiga**, **Git** y **GitHub**.

---

## Guía de Instalación y Despliegue *(Entregable Software)*

**Requisitos:** Python 3.12 o superior y `pip`.

```bash
# 1. Crear y activar el entorno virtual (en el directorio raíz del repositorio)
python3 -m venv .venv
source .venv/bin/activate        # En Windows: .venv\Scripts\activate

# 2. Instalar las dependencias declaradas
pip install -r requirements.txt

# 3. Ejecutar la aplicación (comando exacto, desde la raíz del repositorio)
python -m src
```

El comando `python -m src` lanza la interfaz Streamlit (`src/ui/app.py`) en el navegador local. Como alternativa equivalente: `streamlit run src/ui/app.py`. Las funcionalidades de datos, modelos y evaluación viven en `src/data`, `src/models` y `src/evaluation` y no requieren servicios externos.

---

## Manual de Usuario *(Entregable Software)*

La aplicación es una única página Streamlit con seis apartados numerados (1 a 6). Las capturas se incorporan desde `docs/shared/assets/screenshots/`; su captura queda pendiente del slice de evidencias (se indica bajo cada funcionalidad).

### 1. Carga de CSV

Sube un archivo CSV de demanda con el selector de ficheros o escribe la ruta a un CSV en este equipo y pulsa «Cargar CSV». El archivo debe contener al menos las columnas `Hora` y `Real`. Si los datos son inválidos, la aplicación muestra el error en pantalla sin interrumpirse.

![Carga de CSV](docs/shared/assets/screenshots/app-carga-csv.png)

*Captura pendiente: `docs/shared/assets/screenshots/app-carga-csv.png`.*

### 2. Vista previa e informe de nulos

Tras cargar, la vista previa muestra las primeras filas. El informe de nulos cuenta los valores ausentes en `Hora` y en `Real` y el número de filas afectadas.

![Vista previa e informe de nulos](docs/shared/assets/screenshots/app-vista-previa.png)

*Captura pendiente: `docs/shared/assets/screenshots/app-vista-previa.png`.*

### 3. Estrategia de preprocesado

Elige una estrategia (eliminar filas, rellenar con la media, rellenar con mediana móvil indicando la ventana, o rellenar con una constante indicando el valor), marca la casilla de confirmación y pulsa «Aplicar preprocesado». Sin confirmación, el botón permanece deshabilitado.

![Estrategia de preprocesado](docs/shared/assets/screenshots/app-estrategia-preprocesado.png)

*Captura pendiente: `docs/shared/assets/screenshots/app-estrategia-preprocesado.png`.*

### 4. División cronológica

Indica el número de filas de entrenamiento y de test y pulsa «Dividir». La división es temporal y cronológica (nunca aleatoria) y muestra los tamaños resultantes.

![División cronológica](docs/shared/assets/screenshots/app-division-cronologica.png)

*Captura pendiente: `docs/shared/assets/screenshots/app-division-cronologica.png`.*

### 5. Modelo, horizonte, entrenamiento y métricas

Elige el modelo (Naive, SeasonalNaive con su `k` estacional, MovingAverage con su ventana `k`, o LinearRegressor con sus retardos), indica el horizonte de pronóstico y pulsa «Entrenar modelo seleccionado». La tabla de métricas muestra MAE, RMSE y MAPE en validación, junto al gráfico de la serie real frente a la predicha y el pronóstico futuro del horizonte elegido.

![Modelo, entrenamiento y métricas](docs/shared/assets/screenshots/app-entrenamiento-metricas.png)

*Captura pendiente: `docs/shared/assets/screenshots/app-entrenamiento-metricas.png` y `docs/shared/assets/screenshots/app-grafico-real-prediccion.png`.*

### 6. Optimización, guardado, carga y reentrenamiento

Con «Optimizar (rejilla completa)» se entrena la rejilla de modelos y se muestra la tabla ordenada de métricas y el modelo optimizado (mínimo MAPE, con RMSE como desempate). Después puedes guardar el modelo en una ruta `.joblib`, cargarlo de nuevo o reentrenarlo sobre los datos preprocesados cargados.

![Modelo optimizado y persistencia](docs/shared/assets/screenshots/app-modelo-optimizado.png)

*Capturas pendientes: `docs/shared/assets/screenshots/app-modelo-optimizado.png` y `docs/shared/assets/screenshots/app-guardar-cargar-reentrenar.png`.*

---

## Estructura del Repositorio

```text
.
├── README.md        # Guía de instalación y manual de usuario del software
├── src/             # Código fuente de la aplicación Python + GUI
├── tests/           # Pruebas del software (Python)
└── docs/
    ├── index.qmd    # Portada Quarto
    ├── book/        # Preliminares, capítulos y anexos del PDF
    ├── shared/      # Activos y bibliografía compartidos
    ├── web-only/    # Referencias y avisos excluidos del PDF
    ├── scrum/       # Archivo HTML por sesiones y materiales generales
    └── _extensions/ # Extensiones Quarto del proyecto
```

Dentro de `docs/scrum/`, las actas se agrupan en `sessions/YYYY-MM-DD/`, el
calendario en `sessions/`, las plantillas en `general/` y los PDF locales
ignorados por Git en `pdfs/`.

## Compilación de la Memoria (`docs/`)

```bash
# Vista HTML de trabajo (incluye referencias oficiales y guías internas)
quarto preview docs --profile web --to quarto-kit-html

# Compilar memoria oficial en PDF vía Typst (_book/Grupo_L_Memoria_Practica_4_V1.0.pdf)
quarto render docs --to typst
```

## Flujo de Colaboración

- **Scrum (Taiga):** Toda la planificación y ejecución del desarrollo software (`US #1`–`#7`, Sprints, tareas y *Burndown*) se gestiona en Taiga.
- **Memoria académica (GitHub Issues):** Los *Issues* de GitHub se reservan exclusivamente para los entregables de `docs/` y la gestión global.
- **Pull Requests (código y documentación):** Trabajar en ramas dedicadas (`feat/...`, `fix/...`, `docs/...`), usar prefijos *Conventional Commits* y abrir **Pull Request** hacia `main` utilizando `.github/pull_request_template.md`.
