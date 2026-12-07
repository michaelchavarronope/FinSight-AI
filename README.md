# FinSight AI

**Plataforma de inteligencia financiera con IA para PYMEs**

FinSight AI es una plataforma full-stack que permite a pequeñas y medianas empresas analizar sus finanzas, detectar patrones, predecir tendencias y obtener insights accionables a través de un asistente inteligente con lenguaje natural.

## Tecnologías

| Capa | Stack |
|------|-------|
| **Backend** | Python 3.12, FastAPI, SQLAlchemy (async), Alembic |
| **Frontend** | Streamlit, Plotly, Pandas |
| **Base de datos** | PostgreSQL 16 |
| **ML/AI** | Prophet (series de tiempo), scikit-learn (detección de anomalías) |
| **Infraestructura** | Docker, Docker Compose |
| **Testing** | pytest, pytest-asyncio, httpx (ASGI transport) |
| **Seguridad** | JWT (python-jose), bcrypt, slowapi (rate limiting) |

## Arquitectura

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   Streamlit UI  │────▶│  FastAPI REST    │────▶│  PostgreSQL 16  │
│   (puerto 8501) │     │  (puerto 8000)   │     │  (puerto 5432)  │
└─────────────────┘     └────────┬────────┘     └─────────────────┘
                                 │
                        ┌────────┴────────┐
                        │  ML / Analytics │
                        │  Prophet, IsoF  │
                        └─────────────────┘
```

## Funcionalidades

### Dashboard Financiero
- KPIs en tiempo real: ingresos, gastos, utilidad neta, margen
- Evolución mensual con gráficos interactivos
- Top gastos por categoría (donut chart)
- Variación vs periodo anterior

### Importación de Datos (ETL)
- Carga de archivos CSV y Excel
- Validación de columnas y detección de duplicados
- Historial de importaciones con estado

### Análisis Exploratorio
- Estadísticas descriptivas (media, mediana, desviación estándar, IQR)
- Análisis de estacionalidad con índices mensuales
- Análisis de tendencia con regresión lineal (R²)
- Correlación ingresos vs gastos (Pearson)
- Pivot table de categorías por mes

### Predicciones (ML)
- Modelos Prophet para ingresos, gastos y flujo de caja
- Pronósticos de 1 a 24 meses con intervalos de confianza
- Métricas de evaluación: MAE, RMSE, MAPE

### Detección de Anomalías
- Isolation Forest con contaminación configurable (1-20%)
- Clasificación por severidad (alta, media, baja)
- Historial de detecciones con revisión

### Liquidez y Riesgo
- Flujo de caja acumulado mensual
- Runway estimado (meses de operación)
- Indicadores de riesgo: volatilidad, concentración, déficit
- Nivel de riesgo automático (bajo/medio/alto)

### Asistente IA
- Chat en lenguaje natural sobre finanzas
- 10 intenciones detectadas: dashboard, KPIs, gastos por categoría, tendencia, estacionalidad, correlación, anomalías, liquidez, riesgo, predicciones
- Respuestas enriquecidas con métricas y alertas contextuales
- Motor de reglas (sin dependencia de API LLM externa)

### Gestión
- Autenticación JWT con roles (admin, analyst, viewer)
- CRUD de cuentas financieras y categorías
- Gestión de perfil, empresa y contraseña
- Sistema de alertas con contador de no leídas

## Inicio Rápido

### Prerequisitos

- Docker y Docker Compose
- (Opcional para desarrollo local) Python 3.12+, PostgreSQL 16

### Con Docker Compose (recomendado)

```bash
# Clonar el repositorio
git clone <repo-url>
cd FinSight-AI

# Copiar variables de entorno
cp .env.example .env

# Levantar los 3 servicios
docker compose up --build -d
```

La aplicación estará disponible en:
- **Frontend**: http://localhost:8501
- **Backend API**: http://localhost:8000/api/v1/docs
- **Base de datos**: localhost:5432

### Desarrollo Local

```bash
# 1. Base de datos (Docker)
docker compose up db -d

# 2. Backend
cd backend
pip install -r requirements.txt
alembic upgrade head
python scripts/seed_data.py    # Datos de ejemplo
uvicorn app.main:app --reload --port 8000

# 3. Frontend (otra terminal)
cd frontend
pip install -r requirements.txt
streamlit run app.py --server.port 8501
```

### Credenciales Demo

| Campo | Valor |
|-------|-------|
| Email | `admin@techsolutions.com` |
| Contraseña | `demo1234` |

## Estructura del Proyecto

```
FinSight-AI/
├── backend/
│   ├── app/
│   │   ├── api/v1/          # 13 routers REST
│   │   ├── core/            # Config, seguridad, middleware
│   │   ├── database/        # Session factory, engine
│   │   ├── models/          # 11 modelos SQLAlchemy
│   │   ├── schemas/         # Pydantic schemas
│   │   └── services/        # Lógica de negocio y ML
│   ├── alembic/             # Migraciones de BD
│   ├── scripts/             # Seed data
│   ├── tests/               # 23 tests (pytest)
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── app.py               # Login page
│   ├── pages/               # 8 páginas Streamlit
│   │   ├── 1_dashboard.py
│   │   ├── 2_datos.py
│   │   ├── 3_analisis.py
│   │   ├── 4_predicciones.py
│   │   ├── 5_anomalias.py
│   │   ├── 6_liquidez.py
│   │   ├── 7_configuracion.py
│   │   └── 8_asistente.py
│   ├── components/          # Sidebar compartido
│   ├── utils/               # API client, auth, charts
│   ├── Dockerfile
│   └── requirements.txt
├── docker-compose.yml
└── .env.example
```

## API Endpoints

### Autenticación
| Método | Ruta | Descripción |
|--------|------|-------------|
| POST | `/auth/login` | Login (rate limited: 10/min) |

### Usuarios y Empresa
| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/users/me` | Perfil del usuario actual |
| PUT | `/users/me` | Actualizar perfil |
| POST | `/users/me/change-password` | Cambiar contraseña |
| POST | `/users/register` | Registrar usuario (admin) |
| GET | `/users/company` | Datos de la empresa |
| PUT | `/users/company` | Actualizar empresa (admin) |

### Dashboard
| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/dashboard/summary` | KPIs, evolución, top gastos, variación |

### Analytics
| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/analytics/summary` | KPIs financieros |
| GET | `/analytics/monthly-evolution` | Evolución mensual |
| GET | `/analytics/expense-by-category` | Gastos por categoría |
| GET | `/analytics/income-by-category` | Ingresos por categoría |
| GET | `/analytics/descriptive-stats` | Estadísticas descriptivas |
| GET | `/analytics/category-monthly-pivot` | Pivot categoría/mes |

### Análisis Exploratorio
| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/analytics/seasonality` | Estacionalidad |
| GET | `/analytics/trend` | Tendencia |
| GET | `/analytics/correlation` | Correlación ingresos/gastos |

### Importación y Transacciones
| Método | Ruta | Descripción |
|--------|------|-------------|
| POST | `/imports/upload` | Subir CSV/Excel |
| GET | `/imports/` | Historial de importaciones |
| GET | `/transactions/` | Listar transacciones (filtros, paginación) |

### Predicciones (ML)
| Método | Ruta | Descripción |
|--------|------|-------------|
| POST | `/predictions/train` | Entrenar modelo Prophet |
| POST | `/predictions/forecast` | Generar pronóstico |
| GET | `/predictions/evaluations` | Métricas de modelos |

### Anomalías
| Método | Ruta | Descripción |
|--------|------|-------------|
| POST | `/anomalies/detect` | Detectar anomalías |
| GET | `/anomalies/` | Listar anomalías |
| PUT | `/anomalies/{id}` | Revisar anomalía |

### Liquidez y Riesgo
| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/liquidity/report` | Reporte de liquidez |
| GET | `/liquidity/risk` | Indicadores de riesgo |

### Cuentas y Categorías
| Método | Ruta | Descripción |
|--------|------|-------------|
| CRUD | `/accounts/` | Cuentas financieras |
| CRUD | `/categories/` | Categorías (ingreso/gasto) |

### Alertas
| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/alerts/` | Listar alertas |
| GET | `/alerts/count` | Contador de no leídas |
| PUT | `/alerts/{id}` | Marcar como leída |
| POST | `/alerts/mark-all-read` | Marcar todas leídas |

### Asistente IA
| Método | Ruta | Descripción |
|--------|------|-------------|
| POST | `/assistant/query` | Consulta en lenguaje natural |

## Testing

```bash
cd backend
python -m pytest tests/ -v
```

**23 tests** cubriendo:
- Autenticación (login, tokens, protección de endpoints)
- Seguridad (hashing bcrypt, JWT encode/decode)
- Dashboard (summary, acceso no autenticado)
- Usuarios (perfil, empresa, cambio de contraseña)
- Asistente IA (6 intenciones + fallback)
- Health check

## Seguridad

- Autenticación JWT con bcrypt (sin passlib)
- Rate limiting en login: 10 peticiones/minuto por IP
- Security headers: `X-Content-Type-Options`, `X-Frame-Options`, `X-XSS-Protection`
- CORS restringido a orígenes permitidos
- `Cache-Control: no-store` en todas las respuestas
- Aislamiento multi-tenant por `company_id`
- Roles de usuario: admin, analyst, viewer

## Fases de Desarrollo

| Fase | Descripción | Commit |
|------|-------------|--------|
| 1 | Estructura del proyecto | `9e792be` |
| 2 | Modelos de BD y migraciones Alembic | `6f3cc20` |
| 3 | ETL, autenticación, API endpoints, datos seed | `73a597a` |
| 4 | Motor de analytics y análisis exploratorio | `2293cb5` |
| 5 | Modelos ML: Prophet + Isolation Forest | `b67128c` |
| 6 | API REST completa: usuarios, cuentas, dashboard, liquidez | `5afa056` |
| 7 | Frontend Streamlit con 7 páginas | `4bda004` |
| 8 | Asistente IA con detección de intenciones | `0da1fce` |
| 9 | Testing, seguridad y Docker Compose | `3ea10f7` |
| 10 | Documentación y README | — |

## Autor

**Michael Chavarro**
Ingeniería de Sistemas — 8vo semestre

## Licencia

Este proyecto es un trabajo académico de portafolio.
