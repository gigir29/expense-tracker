# 📚 API Examples

Ejemplos prácticos de uso de la API del Expense Tracker.

## 📋 Tabla de Contenidos

- [Autenticación](#-autenticación)
- [Gestión de Gastos](#-gestión-de-gastos)
- [Categorías](#-categorías)
- [Reportes](#-reportes)
- [Exportación](#-exportación)

---

## 🔐 Autenticación

### Registrar un nuevo usuario

**Request:**
```http
POST /api/v1/auth/register
Content-Type: application/json

{
  "email": "john.doe@example.com",
  "name": "John Doe",
  "password": "SecurePass123!"
}
```

**Response (201 Created):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "user": {
    "id": 1,
    "email": "john.doe@example.com",
    "name": "John Doe",
    "is_active": true,
    "is_verified": false,
    "created_at": "2024-10-14T12:00:00Z"
  }
}
```

**cURL:**
```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john.doe@example.com",
    "name": "John Doe",
    "password": "SecurePass123!"
  }'
```

---

### Login

**Request:**
```http
POST /api/v1/auth/login
Content-Type: application/json

{
  "email": "john.doe@example.com",
  "password": "SecurePass123!"
}
```

**Response (200 OK):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "user": {
    "id": 1,
    "email": "john.doe@example.com",
    "name": "John Doe",
    "is_active": true,
    "is_verified": true
  }
}
```

**cURL:**
```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john.doe@example.com",
    "password": "SecurePass123!"
  }'
```

---

### Obtener perfil de usuario

**Request:**
```http
GET /api/v1/auth/me
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

**Response (200 OK):**
```json
{
  "id": 1,
  "email": "john.doe@example.com",
  "name": "John Doe",
  "is_active": true,
  "is_verified": true,
  "created_at": "2024-10-14T12:00:00Z",
  "updated_at": "2024-10-14T12:00:00Z"
}
```

**cURL:**
```bash
curl -X GET http://localhost:8000/api/v1/auth/me \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

---

### Actualizar perfil

**Request:**
```http
PUT /api/v1/auth/me
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json

{
  "name": "John M. Doe"
}
```

**Response (200 OK):**
```json
{
  "id": 1,
  "email": "john.doe@example.com",
  "name": "John M. Doe",
  "is_active": true,
  "is_verified": true,
  "created_at": "2024-10-14T12:00:00Z",
  "updated_at": "2024-10-14T14:30:00Z"
}
```

---

### Forgot Password

**Request:**
```http
POST /api/v1/auth/forgot-password
Content-Type: application/json

{
  "email": "john.doe@example.com"
}
```

**Response (200 OK):**
```json
{
  "message": "If the email exists, a password reset link has been sent"
}
```

---

### Reset Password

**Request:**
```http
POST /api/v1/auth/reset-password
Content-Type: application/json

{
  "token": "abc123...",
  "new_password": "NewSecurePass123!"
}
```

**Response (200 OK):**
```json
{
  "message": "Password has been reset successfully"
}
```

---

## 💸 Gestión de Gastos

### Crear un gasto

**Request:**
```http
POST /api/v1/expenses/
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json

{
  "amount": 125.50,
  "category_id": 3,
  "description": "Weekly grocery shopping at Whole Foods",
  "expense_date": "2024-10-14",
  "payment_method": "Credit Card"
}
```

**Response (201 Created):**
```json
{
  "id": 42,
  "amount": "125.50",
  "category_id": 3,
  "category": {
    "id": 3,
    "name": "Groceries",
    "color": "#10B981",
    "icon": "🛒"
  },
  "description": "Weekly grocery shopping at Whole Foods",
  "expense_date": "2024-10-14",
  "payment_method": "Credit Card",
  "user_id": 1,
  "is_deleted": false,
  "created_at": "2024-10-14T15:30:00Z",
  "updated_at": "2024-10-14T15:30:00Z"
}
```

**cURL:**
```bash
curl -X POST http://localhost:8000/api/v1/expenses/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "amount": 125.50,
    "category_id": 3,
    "description": "Weekly grocery shopping at Whole Foods",
    "expense_date": "2024-10-14",
    "payment_method": "Credit Card"
  }'
```

---

### Listar gastos (con filtros y paginación)

**Request:**
```http
GET /api/v1/expenses/?category_id=3&start_date=2024-10-01&end_date=2024-10-31&limit=10&offset=0
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

**Query Parameters:**
- `category_id` (opcional) - Filtrar por categoría
- `start_date` (opcional) - Fecha inicial (YYYY-MM-DD)
- `end_date` (opcional) - Fecha final (YYYY-MM-DD)
- `payment_method` (opcional) - Método de pago
- `min_amount` (opcional) - Monto mínimo
- `max_amount` (opcional) - Monto máximo
- `limit` (opcional, default: 50) - Número de resultados
- `offset` (opcional, default: 0) - Offset para paginación

**Response (200 OK):**
```json
{
  "expenses": [
    {
      "id": 42,
      "amount": "125.50",
      "category_id": 3,
      "category": {
        "id": 3,
        "name": "Groceries",
        "color": "#10B981",
        "icon": "🛒"
      },
      "description": "Weekly grocery shopping at Whole Foods",
      "expense_date": "2024-10-14",
      "payment_method": "Credit Card",
      "created_at": "2024-10-14T15:30:00Z"
    },
    {
      "id": 41,
      "amount": "89.99",
      "category_id": 3,
      "category": {
        "id": 3,
        "name": "Groceries",
        "color": "#10B981",
        "icon": "🛒"
      },
      "description": "Organic vegetables and fruits",
      "expense_date": "2024-10-10",
      "payment_method": "Debit Card",
      "created_at": "2024-10-10T10:15:00Z"
    }
  ],
  "total": 2,
  "limit": 10,
  "offset": 0
}
```

**cURL:**
```bash
curl -X GET "http://localhost:8000/api/v1/expenses/?category_id=3&limit=10" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

---

### Obtener un gasto específico

**Request:**
```http
GET /api/v1/expenses/42
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

**Response (200 OK):**
```json
{
  "id": 42,
  "amount": "125.50",
  "category_id": 3,
  "category": {
    "id": 3,
    "name": "Groceries",
    "color": "#10B981",
    "icon": "🛒"
  },
  "description": "Weekly grocery shopping at Whole Foods",
  "expense_date": "2024-10-14",
  "payment_method": "Credit Card",
  "user_id": 1,
  "is_deleted": false,
  "created_at": "2024-10-14T15:30:00Z",
  "updated_at": "2024-10-14T15:30:00Z"
}
```

---

### Actualizar un gasto

**Request:**
```http
PUT /api/v1/expenses/42
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json

{
  "amount": 135.75,
  "description": "Weekly grocery shopping at Whole Foods (updated total)"
}
```

**Response (200 OK):**
```json
{
  "id": 42,
  "amount": "135.75",
  "category_id": 3,
  "category": {
    "id": 3,
    "name": "Groceries",
    "color": "#10B981",
    "icon": "🛒"
  },
  "description": "Weekly grocery shopping at Whole Foods (updated total)",
  "expense_date": "2024-10-14",
  "payment_method": "Credit Card",
  "user_id": 1,
  "is_deleted": false,
  "created_at": "2024-10-14T15:30:00Z",
  "updated_at": "2024-10-14T16:45:00Z"
}
```

---

### Eliminar un gasto (soft delete)

**Request:**
```http
DELETE /api/v1/expenses/42
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

**Response (200 OK):**
```json
{
  "message": "Expense deleted successfully",
  "id": 42
}
```

---

### Buscar gastos por descripción

**Request:**
```http
GET /api/v1/expenses/search/?q=grocery&limit=10
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

**Response (200 OK):**
```json
{
  "expenses": [
    {
      "id": 42,
      "amount": "135.75",
      "category": {
        "id": 3,
        "name": "Groceries"
      },
      "description": "Weekly grocery shopping at Whole Foods",
      "expense_date": "2024-10-14"
    }
  ],
  "total": 1
}
```

---

### Obtener estadísticas de gastos

**Request:**
```http
GET /api/v1/expenses/stats/summary
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

**Response (200 OK):**
```json
{
  "total_amount": "3542.50",
  "total_expenses": 47,
  "average_expense": "75.37",
  "max_expense": "850.00",
  "min_expense": "5.99",
  "this_month_total": "1234.56",
  "last_month_total": "987.65"
}
```

---

## 📁 Categorías

### Listar todas las categorías

**Request:**
```http
GET /api/v1/categories/
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

**Response (200 OK):**
```json
{
  "categories": [
    {
      "id": 1,
      "name": "Food & Dining",
      "description": "Restaurants, groceries, and food delivery",
      "color": "#EF4444",
      "icon": "🍔",
      "is_default": true,
      "user_id": null,
      "created_at": "2024-10-01T00:00:00Z"
    },
    {
      "id": 2,
      "name": "Transportation",
      "description": "Gas, public transport, uber, parking",
      "color": "#3B82F6",
      "icon": "🚗",
      "is_default": true,
      "user_id": null,
      "created_at": "2024-10-01T00:00:00Z"
    },
    {
      "id": 15,
      "name": "Pet Care",
      "description": "Vet, food, toys for my dog",
      "color": "#F59E0B",
      "icon": "🐕",
      "is_default": false,
      "user_id": 1,
      "created_at": "2024-10-12T10:30:00Z"
    }
  ],
  "total": 15
}
```

---

### Crear una categoría personalizada

**Request:**
```http
POST /api/v1/categories/
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json

{
  "name": "Pet Care",
  "description": "Vet, food, toys for my dog",
  "color": "#F59E0B",
  "icon": "🐕"
}
```

**Response (201 Created):**
```json
{
  "id": 15,
  "name": "Pet Care",
  "description": "Vet, food, toys for my dog",
  "color": "#F59E0B",
  "icon": "🐕",
  "is_default": false,
  "user_id": 1,
  "created_at": "2024-10-12T10:30:00Z",
  "updated_at": "2024-10-12T10:30:00Z"
}
```

---

### Actualizar una categoría

**Request:**
```http
PUT /api/v1/categories/15
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json

{
  "name": "Pet Care & Vet",
  "color": "#FB923C"
}
```

**Response (200 OK):**
```json
{
  "id": 15,
  "name": "Pet Care & Vet",
  "description": "Vet, food, toys for my dog",
  "color": "#FB923C",
  "icon": "🐕",
  "is_default": false,
  "user_id": 1,
  "created_at": "2024-10-12T10:30:00Z",
  "updated_at": "2024-10-14T14:20:00Z"
}
```

---

### Eliminar una categoría

**Request:**
```http
DELETE /api/v1/categories/15
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

**Response (200 OK):**
```json
{
  "message": "Category deleted successfully"
}
```

**Note:** No se pueden eliminar categorías predefinidas (is_default=true) ni categorías que tienen gastos asociados.

---

## 📊 Reportes

### Resumen general

**Request:**
```http
GET /api/v1/reports/summary
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

**Response (200 OK):**
```json
{
  "total_amount": "3542.50",
  "total_expenses": 47,
  "average_expense": "75.37",
  "total_categories": 8,
  "this_month": {
    "total": "1234.56",
    "count": 18,
    "average": "68.59"
  },
  "last_month": {
    "total": "987.65",
    "count": 15,
    "average": "65.84"
  },
  "change_percentage": 25.0
}
```

---

### Tendencia mensual

**Request:**
```http
GET /api/v1/reports/monthly-trend?months=6
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

**Query Parameters:**
- `months` (opcional, default: 6) - Número de meses a incluir

**Response (200 OK):**
```json
{
  "trend": [
    {
      "month": "2024-05",
      "total_amount": "892.30",
      "total_expenses": 12,
      "average": "74.36"
    },
    {
      "month": "2024-06",
      "total_amount": "1105.45",
      "total_expenses": 16,
      "average": "69.09"
    },
    {
      "month": "2024-07",
      "total_amount": "950.20",
      "total_expenses": 14,
      "average": "67.87"
    },
    {
      "month": "2024-08",
      "total_amount": "1045.80",
      "total_expenses": 15,
      "average": "69.72"
    },
    {
      "month": "2024-09",
      "total_amount": "987.65",
      "total_expenses": 15,
      "average": "65.84"
    },
    {
      "month": "2024-10",
      "total_amount": "1234.56",
      "total_expenses": 18,
      "average": "68.59"
    }
  ]
}
```

---

### Desglose por categoría

**Request:**
```http
GET /api/v1/reports/category-breakdown?start_date=2024-10-01&end_date=2024-10-31
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

**Response (200 OK):**
```json
{
  "breakdown": [
    {
      "category": "Groceries",
      "category_id": 3,
      "total_amount": "485.20",
      "total_expenses": 6,
      "percentage": 39.3,
      "color": "#10B981"
    },
    {
      "category": "Transportation",
      "category_id": 2,
      "total_amount": "320.45",
      "total_expenses": 8,
      "percentage": 26.0,
      "color": "#3B82F6"
    },
    {
      "category": "Entertainment",
      "category_id": 5,
      "total_amount": "185.30",
      "total_expenses": 3,
      "percentage": 15.0,
      "color": "#8B5CF6"
    },
    {
      "category": "Utilities",
      "category_id": 7,
      "total_amount": "243.61",
      "total_expenses": 1,
      "percentage": 19.7,
      "color": "#F59E0B"
    }
  ],
  "total_amount": "1234.56"
}
```

---

### Desglose por método de pago

**Request:**
```http
GET /api/v1/reports/payment-method-breakdown
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

**Response (200 OK):**
```json
{
  "breakdown": [
    {
      "payment_method": "Credit Card",
      "total_amount": "724.35",
      "total_expenses": 10,
      "percentage": 58.7
    },
    {
      "payment_method": "Debit Card",
      "total_amount": "312.40",
      "total_expenses": 5,
      "percentage": 25.3
    },
    {
      "payment_method": "Cash",
      "total_amount": "197.81",
      "total_expenses": 3,
      "percentage": 16.0
    }
  ],
  "total_amount": "1234.56"
}
```

---

### Comparación de meses

**Request:**
```http
GET /api/v1/reports/compare-months?month1=2024-10&month2=2024-09
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

**Response (200 OK):**
```json
{
  "month1": {
    "month": "2024-10",
    "total_amount": "1234.56",
    "total_expenses": 18,
    "average": "68.59"
  },
  "month2": {
    "month": "2024-09",
    "total_amount": "987.65",
    "total_expenses": 15,
    "average": "65.84"
  },
  "difference": {
    "amount": "246.91",
    "expenses": 3,
    "percentage_change": 25.0
  }
}
```

---

### Top categorías

**Request:**
```http
GET /api/v1/reports/top-categories?limit=5
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

**Response (200 OK):**
```json
{
  "categories": [
    {
      "category": "Groceries",
      "category_id": 3,
      "total_amount": "1845.90",
      "total_expenses": 24,
      "average": "76.91",
      "color": "#10B981"
    },
    {
      "category": "Transportation",
      "category_id": 2,
      "total_amount": "1024.65",
      "total_expenses": 31,
      "average": "33.05",
      "color": "#3B82F6"
    },
    {
      "category": "Utilities",
      "category_id": 7,
      "total_amount": "731.22",
      "total_expenses": 3,
      "average": "243.74",
      "color": "#F59E0B"
    },
    {
      "category": "Entertainment",
      "category_id": 5,
      "total_amount": "542.30",
      "total_expenses": 8,
      "average": "67.79",
      "color": "#8B5CF6"
    },
    {
      "category": "Healthcare",
      "category_id": 8,
      "total_amount": "398.43",
      "total_expenses": 4,
      "average": "99.61",
      "color": "#EC4899"
    }
  ]
}
```

---

## 📤 Exportación

### Exportar a CSV

**Request:**
```http
GET /api/v1/expenses/export/csv?start_date=2024-10-01&end_date=2024-10-31
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

**Response (200 OK):**
```csv
Date,Amount,Category,Description,Payment Method
2024-10-14,125.50,Groceries,"Weekly grocery shopping at Whole Foods",Credit Card
2024-10-13,45.00,Transportation,"Uber to downtown",Debit Card
2024-10-12,89.99,Entertainment,"Movie tickets and popcorn",Credit Card
...
```

**Headers:**
- `Content-Type: text/csv`
- `Content-Disposition: attachment; filename=expenses_export_20241014.csv`

**cURL:**
```bash
curl -X GET "http://localhost:8000/api/v1/expenses/export/csv" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  --output expenses.csv
```

---

### Exportar a PDF

**Request:**
```http
GET /api/v1/expenses/export/pdf?start_date=2024-10-01&end_date=2024-10-31
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

**Response (200 OK):**
Binary PDF file

**Headers:**
- `Content-Type: application/pdf`
- `Content-Disposition: attachment; filename=expenses_report_20241014.pdf`

**cURL:**
```bash
curl -X GET "http://localhost:8000/api/v1/expenses/export/pdf" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  --output expenses.pdf
```

---

## 🔒 Manejo de Errores

Todos los endpoints pueden retornar los siguientes errores:

### 400 Bad Request
```json
{
  "detail": "Validation error message"
}
```

### 401 Unauthorized
```json
{
  "detail": "Not authenticated"
}
```

### 403 Forbidden
```json
{
  "detail": "Not enough permissions"
}
```

### 404 Not Found
```json
{
  "detail": "Resource not found"
}
```

### 422 Unprocessable Entity
```json
{
  "detail": [
    {
      "loc": ["body", "amount"],
      "msg": "ensure this value is greater than 0",
      "type": "value_error.number.not_gt"
    }
  ]
}
```

### 429 Too Many Requests
```json
{
  "detail": "Rate limit exceeded. Try again in 60 seconds"
}
```

### 500 Internal Server Error
```json
{
  "detail": "Internal server error"
}
```

---

## 🔄 Rate Limiting

La API implementa rate limiting para prevenir abuso:

- **Registro:** 5 requests por hora por IP
- **Login:** 10 requests por 5 minutos por IP
- **General:** 100 requests por minuto por usuario autenticado

Cuando se excede el límite:
```http
HTTP/1.1 429 Too Many Requests
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 0
X-RateLimit-Reset: 1697290800

{
  "detail": "Rate limit exceeded. Try again in 42 seconds"
}
```

---

## 🎯 Best Practices

1. **Almacenar tokens de forma segura:** Nunca los guardes en localStorage en producción (usa httpOnly cookies si es posible)

2. **Refresh tokens:** Usa el refresh token para obtener nuevos access tokens sin requerir login

3. **Manejo de errores:** Siempre verifica el status code y maneja errores apropiadamente

4. **Paginación:** Usa limit y offset para grandes datasets

5. **Filtros:** Aprovecha los query parameters para filtrar datos en el servidor

6. **Validación:** El backend valida todos los inputs con Pydantic

7. **Headers requeridos:**
   ```
   Authorization: Bearer <token>
   Content-Type: application/json
   ```

---

## 🧪 Testing con Postman

1. Importa la colección desde: `docs/postman/expense-tracker.postman_collection.json`
2. Configura el environment con:
   - `base_url`: http://localhost:8000/api/v1
   - `access_token`: (se auto-populate después de login)

---

Para más ejemplos, visita la documentación interactiva en http://localhost:8000/docs

