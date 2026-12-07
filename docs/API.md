# FinSight AI — Documentación API

Base URL: `http://localhost:8000/api/v1`

Documentación interactiva (Swagger): `http://localhost:8000/api/v1/docs`

## Autenticación

Todas las rutas (excepto `/auth/login` y `/health`) requieren un token JWT en el header:

```
Authorization: Bearer <token>
```

### Obtener Token

```
POST /auth/login
Content-Type: application/x-www-form-urlencoded

username=admin@techsolutions.com&password=demo1234
```

Respuesta:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer"
}
```

**Rate limit**: 10 peticiones por minuto por IP.

## Modelos de Datos

### Transacción Financiera
```
id: UUID
date: date
description: string
amount: decimal
type: "income" | "expense"
category_id: UUID
account_id: UUID
company_id: UUID
```

### KPI Summary
```json
{
  "total_income": 150000000,
  "total_expense": 120000000,
  "net_profit": 30000000,
  "profit_margin": 20.0,
  "cash_flow": 30000000,
  "transaction_count": 892
}
```

### Liquidity Report
```json
{
  "current_cash": "45000000",
  "avg_monthly_income": "12500000",
  "avg_monthly_expense": "10000000",
  "avg_monthly_net": "2500000",
  "months_runway": null,
  "cashflow_history": [
    {
      "period": "2024-01",
      "income": "11000000",
      "expenses": "9500000",
      "net": "1500000",
      "cumulative": "1500000"
    }
  ]
}
```

### Risk Indicators
```json
{
  "expense_concentration": 35.2,
  "income_volatility": 22.1,
  "expense_volatility": 18.5,
  "top_expense_category": "Nomina",
  "top_expense_pct": 35.2,
  "deficit_months": 2,
  "total_months": 12,
  "risk_level": "medio",
  "risk_factors": ["Alta volatilidad de ingresos (>25%)"]
}
```

### Asistente IA
```
POST /assistant/query
{
  "message": "¿Cómo va mi empresa?"
}

Respuesta:
{
  "answer": "📊 **Resumen General**\n• Ingresos totales: $150.0M\n...",
  "intent": "dashboard",
  "data": { ... }
}
```

Intenciones soportadas:
- `help` — Ayuda y comandos disponibles
- `dashboard` — Resumen general de la empresa
- `kpis` — Indicadores financieros clave
- `expenses_by_category` — Desglose de gastos por categoría
- `trend` — Análisis de tendencia
- `seasonality` — Estacionalidad de ingresos
- `correlation` — Correlación ingresos vs gastos
- `anomalies` — Estado de anomalías detectadas
- `liquidity` — Reporte de liquidez
- `risk` — Indicadores de riesgo financiero
- `forecast` — Estado de modelos de predicción
- `unknown` — Pregunta no reconocida

## Códigos de Error

| Código | Descripción |
|--------|-------------|
| 401 | Token inválido o ausente |
| 403 | Sin permisos (rol insuficiente) |
| 404 | Recurso no encontrado |
| 422 | Datos de entrada inválidos |
| 429 | Rate limit excedido |
| 500 | Error interno del servidor |

## Multi-tenancy

Todos los datos están aislados por `company_id`. Cada usuario pertenece a una empresa y solo puede acceder a los datos de su empresa. El `company_id` se extrae automáticamente del token JWT.
