# FinSight AI — Guía de Instalación y Demo

## Opción 1: Docker Compose (Producción / Demo)

### Requisitos
- Docker Desktop 4.0+
- Docker Compose v2+

### Pasos

```bash
# 1. Clonar y entrar al proyecto
git clone <repo-url>
cd FinSight-AI

# 2. Configurar variables de entorno
cp .env.example .env
# Editar .env si se desean cambiar credenciales de BD o SECRET_KEY

# 3. Levantar toda la plataforma
docker compose up --build -d

# 4. Ejecutar migraciones de BD
docker compose exec backend alembic upgrade head

# 5. Cargar datos de ejemplo
docker compose exec backend python scripts/seed_data.py
```

### Acceso
- **Aplicación web**: http://localhost:8501
- **API Swagger**: http://localhost:8000/api/v1/docs
- **PostgreSQL**: localhost:5432 (user: finsight, pass: finsight_dev)

### Comandos útiles

```bash
# Ver logs
docker compose logs -f backend
docker compose logs -f frontend

# Detener servicios
docker compose down

# Detener y eliminar datos
docker compose down -v

# Reconstruir después de cambios
docker compose up --build -d
```

## Opción 2: Desarrollo Local

### Requisitos
- Python 3.12+
- PostgreSQL 16 (o Docker solo para la BD)
- pip

### Paso 1: Base de datos

```bash
# Usar Docker solo para PostgreSQL
docker compose up db -d
```

O instalar PostgreSQL localmente y crear la BD:
```sql
CREATE USER finsight WITH PASSWORD 'finsight_dev';
CREATE DATABASE finsight_db OWNER finsight;
```

### Paso 2: Backend

```bash
cd backend

# Crear entorno virtual (recomendado)
python -m venv venv
venv\Scripts\activate      # Windows
# source venv/bin/activate  # Linux/Mac

# Instalar dependencias
pip install -r requirements.txt

# Ejecutar migraciones
alembic upgrade head

# Cargar datos demo
python scripts/seed_data.py

# Iniciar servidor
uvicorn app.main:app --reload --port 8000
```

### Paso 3: Frontend

```bash
# En otra terminal
cd frontend

# Instalar dependencias
pip install -r requirements.txt

# Iniciar Streamlit
streamlit run app.py --server.port 8501
```

### Paso 4: Tests

```bash
cd backend
python -m pytest tests/ -v
```

## Demo Walkthrough

### 1. Login
- Abrir http://localhost:8501
- Ingresar con `admin@techsolutions.com` / `demo1234`

### 2. Dashboard
- Ver KPIs principales: ingresos, gastos, utilidad neta, margen
- Revisar evolución mensual y distribución de gastos por categoría
- Observar variación vs periodo anterior

### 3. Importar Datos
- Ir a **Datos** > pestaña **Cargar Archivo**
- Subir un CSV con columnas: date, description, amount, type, category, account
- Verificar en pestaña **Transacciones** con filtros

### 4. Análisis
- Explorar las 5 pestañas: Estadísticas, Estacionalidad, Tendencia, Correlación, Categorías/Mes
- En **Tendencia**: observar la pendiente y R² del modelo lineal
- En **Estacionalidad**: identificar mejores y peores meses

### 5. Predicciones
- En **Entrenar**: seleccionar tipo (income/expense/cashflow) y entrenar
- En **Pronóstico**: ajustar horizonte (1-24 meses) y visualizar con bandas de confianza

### 6. Anomalías
- En **Detectar**: ajustar contaminación (1-20%) y ejecutar
- Revisar transacciones marcadas por severidad

### 7. Liquidez
- En **Flujo de Caja**: ver KPIs y gráfico de flujo mensual
- En **Indicadores de Riesgo**: revisar nivel de riesgo y factores

### 8. Asistente IA
- Ir a **Asistente IA**
- Probar preguntas como:
  - "¿Cómo va mi empresa?"
  - "¿Dónde gasto más?"
  - "¿Cuál es mi nivel de riesgo?"
  - "¿Cuál es la tendencia de ingresos?"
  - "¿Cuánto efectivo tengo?"
- Usar los botones de sugerencias en el sidebar

## Competencias Demostradas

| Área | Tecnologías y Técnicas |
|------|----------------------|
| **Data Engineering** | ETL pipeline, validación de datos, PostgreSQL, SQLAlchemy async |
| **Analytics** | KPIs, estadísticas descriptivas, estacionalidad, tendencia, correlación |
| **Machine Learning** | Prophet (time series), Isolation Forest (anomaly detection), métricas de evaluación |
| **AI** | NLP básico (detección de intenciones), asistente conversacional |
| **Backend** | FastAPI, JWT auth, rate limiting, security headers, multi-tenancy |
| **Frontend** | Streamlit, Plotly, diseño responsive, session state management |
| **DevOps** | Docker, Docker Compose, healthchecks, restart policies |
| **Testing** | pytest, pytest-asyncio, ASGI transport testing |
| **Software Design** | Layered architecture, service pattern, schema validation |
