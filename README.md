# 💰 Expense Tracker

Una aplicación web full-stack profesional para rastrear y analizar gastos personales. Construida con **FastAPI**, **React**, **PostgreSQL** y **Docker**.

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.11+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)
![React](https://img.shields.io/badge/React-18.2+-blue.svg)
![TypeScript](https://img.shields.io/badge/TypeScript-5.0+-blue.svg)
![Docker](https://img.shields.io/badge/Docker-ready-blue.svg)

---

## 📋 Tabla de Contenidos

- [Características](#-características)
- [Stack Tecnológico](#️-stack-tecnológico)
- [Arquitectura](#-arquitectura)
- [Inicio Rápido](#-inicio-rápido)
- [Instalación](#-instalación)
  - [Con Docker (Recomendado)](#con-docker-recomendado)
  - [Sin Docker (Manual)](#sin-docker-manual)
- [Configuración](#-configuración)
- [Testing](#-testing)
- [API Documentation](#-api-documentation)
- [Estructura del Proyecto](#-estructura-del-proyecto)
- [Desarrollo](#-desarrollo)
- [Deployment](#-deployment)
- [Contribuir](#-contribuir)
- [Licencia](#-licencia)

---

## ✨ Características

### 🔐 Autenticación y Seguridad
- ✅ Registro de usuarios con validación de email
- ✅ Login seguro con JWT tokens
- ✅ Verificación de email con tokens temporales
- ✅ Recuperación de contraseña
- ✅ Rate limiting para prevenir abuso
- ✅ Passwords hasheados con bcrypt
- ✅ Refresh tokens para sesiones persistentes

### 💸 Gestión de Gastos
- ✅ CRUD completo de gastos (Create, Read, Update, Delete)
- ✅ Soft delete para mantener historial
- ✅ Categorización flexible con categorías predefinidas y personalizadas
- ✅ Múltiples métodos de pago (Efectivo, Tarjeta de Crédito, Débito, Transferencia)
- ✅ Búsqueda y filtrado avanzado
- ✅ Paginación eficiente para grandes datasets
- ✅ Validación de datos con Pydantic

### 📊 Reportes y Análisis
- ✅ Dashboard con estadísticas en tiempo real
- ✅ Gráficos interactivos (Chart.js)
  - Distribución por categorías (Pie Chart)
  - Tendencia mensual (Line Chart)
  - Comparación de meses (Bar Chart)
- ✅ Análisis por categoría y método de pago
- ✅ Filtros por rango de fechas
- ✅ Top categorías por gasto
- ✅ Resumen estadístico completo

### 📤 Exportación de Datos
- ✅ Exportar a CSV con todos los filtros aplicados
- ✅ Exportar a PDF con diseño profesional
- ✅ Reportes personalizables

### 🎨 Interfaz de Usuario
- ✅ Diseño moderno y responsive (TailwindCSS)
- ✅ Compatible con desktop, tablet y móvil
- ✅ Notificaciones toast con feedback visual
- ✅ Formularios con validación en tiempo real
- ✅ Navegación intuitiva con React Router
- ✅ Componentes reutilizables

### 🚀 Performance y Escalabilidad
- ✅ Caché con Redis para consultas frecuentes
- ✅ Async/await en todas las operaciones de BD
- ✅ Optimización de queries con SQLAlchemy 2.0
- ✅ Compresión gzip en producción
- ✅ Multi-worker setup en producción
- ✅ Docker optimizado con multi-stage builds

---

## 🛠️ Stack Tecnológico

### Backend

| Tecnología | Versión | Propósito |
|------------|---------|-----------|
| **Python** | 3.11+ | Lenguaje principal |
| **FastAPI** | 0.104+ | Framework web moderno, rápido y async |
| **SQLAlchemy** | 2.0+ | ORM con soporte async completo |
| **PostgreSQL** | 15+ | Base de datos relacional |
| **Alembic** | 1.12+ | Migraciones de base de datos |
| **Pydantic** | 2.0+ | Validación de datos y settings |
| **python-jose** | 3.3+ | JWT tokens |
| **bcrypt** | 4.0+ | Hashing de passwords |
| **Redis** | 7+ | Cache y rate limiting |
| **ReportLab** | 4.0+ | Generación de PDFs |
| **pytest** | 7.4+ | Testing framework |
| **httpx** | 0.25+ | Cliente HTTP async para tests |

### Frontend

| Tecnología | Versión | Propósito |
|------------|---------|-----------|
| **React** | 18.2+ | Biblioteca UI |
| **TypeScript** | 5.0+ | Type safety |
| **Vite** | 5.0+ | Build tool y dev server |
| **React Router** | 6.20+ | Navegación SPA |
| **Axios** | 1.6+ | Cliente HTTP |
| **Chart.js** | 4.4+ | Visualización de datos |
| **React-ChartJS-2** | 5.2+ | React wrapper para Chart.js |
| **TailwindCSS** | 3.3+ | Framework CSS utility-first |
| **Headless UI** | 1.7+ | Componentes accesibles |
| **Heroicons** | 2.0+ | Iconos |
| **date-fns** | 2.30+ | Manipulación de fechas |

### DevOps

| Tecnología | Propósito |
|------------|-----------|
| **Docker** | Contenedorización |
| **Docker Compose** | Orquestación multi-container |
| **Nginx** | Reverse proxy y serving estático (producción) |
| **GitHub Actions** | CI/CD (opcional) |

---

## 🏗 Arquitectura

```
┌─────────────────────────────────────────────────────────────┐
│                         FRONTEND                            │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  React + TypeScript + TailwindCSS                   │   │
│  │  - Pages (Login, Dashboard, Expenses, Reports)      │   │
│  │  - Components (Forms, Charts, Tables, Modals)       │   │
│  │  - Context (Auth, Notifications)                    │   │
│  │  - Services (API Client with Axios)                 │   │
│  └─────────────────────────────────────────────────────┘   │
│                          ↓ HTTP/REST                        │
└─────────────────────────────────────────────────────────────┘
                             ↓
┌─────────────────────────────────────────────────────────────┐
│                         BACKEND                             │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  FastAPI Application                                │   │
│  │  ┌──────────────┐  ┌──────────────┐                │   │
│  │  │ API Endpoints│  │  Middleware  │                │   │
│  │  │ /auth        │  │  - CORS      │                │   │
│  │  │ /expenses    │  │  - Rate Limit│                │   │
│  │  │ /categories  │  │  - Logging   │                │   │
│  │  │ /reports     │  └──────────────┘                │   │
│  │  └──────────────┘                                   │   │
│  │          ↓                                           │   │
│  │  ┌──────────────────────────────────────────────┐   │   │
│  │  │  Business Logic Layer                        │   │   │
│  │  │  - CRUD Operations                           │   │   │
│  │  │  - Services (Email, Reports)                 │   │   │
│  │  │  - Schemas (Pydantic validation)             │   │   │
│  │  └──────────────────────────────────────────────┘   │   │
│  │          ↓                                           │   │
│  │  ┌──────────────────────────────────────────────┐   │   │
│  │  │  Data Access Layer (SQLAlchemy)              │   │   │
│  │  │  - Models (Users, Expenses, Categories)      │   │   │
│  │  │  - Async sessions                            │   │   │
│  │  └──────────────────────────────────────────────┘   │   │
│  └─────────────────────────────────────────────────────┘   │
│          ↓                              ↓                   │
└─────────────────────────────────────────────────────────────┘
         ↓                               ↓
┌────────────────────┐        ┌────────────────────┐
│   PostgreSQL 15    │        │     Redis 7        │
│  - Users           │        │  - Cache           │
│  - Expenses        │        │  - Rate Limits     │
│  - Categories      │        │  - Sessions        │
│  - Tokens          │        └────────────────────┘
└────────────────────┘
```

### Flujo de Datos

1. **Usuario** → Interactúa con la interfaz React
2. **Frontend** → Hace request HTTP a través de Axios
3. **Backend (FastAPI)** → 
   - Valida JWT token
   - Aplica rate limiting (Redis)
   - Valida datos (Pydantic)
   - Procesa lógica de negocio
4. **Database** → Guarda/recupera datos
5. **Cache (Redis)** → Cachea queries frecuentes
6. **Backend** → Retorna respuesta JSON
7. **Frontend** → Actualiza UI y muestra notificaciones

---

## 🚀 Inicio Rápido

### Opción 1: Quick Start Script (Recomendado)

```bash
# Clonar repositorio
git clone https://github.com/tu-usuario/expense-tracker.git
cd expense-tracker

# Ejecutar script de inicio rápido
./scripts/quick_start.sh
```

El script automáticamente:
- ✅ Verifica que Docker esté corriendo
- ✅ Crea archivo `.env` con SECRET_KEY seguro
- ✅ Verifica puertos disponibles
- ✅ Inicia todos los servicios
- ✅ Espera a que estén listos
- ✅ Muestra URLs de acceso

### Opción 2: Inicio Manual

```bash
# 1. Clonar
git clone https://github.com/tu-usuario/expense-tracker.git
cd expense-tracker

# 2. Configurar entorno
cp env.example .env
# Generar SECRET_KEY
python3 -c "import secrets; print(secrets.token_urlsafe(32))"
# Actualizar .env con el SECRET_KEY generado

# 3. Iniciar servicios
docker-compose up -d

# 4. Verificar que todo esté corriendo
docker-compose ps
```

### Acceder a la Aplicación

Una vez iniciado, accede a:

| Servicio | URL | Descripción |
|----------|-----|-------------|
| **Frontend** | http://localhost:5173 | Interfaz de usuario |
| **Backend API** | http://localhost:8000 | API REST |
| **API Docs (Swagger)** | http://localhost:8000/docs | Documentación interactiva |
| **API Docs (ReDoc)** | http://localhost:8000/redoc | Documentación alternativa |
| **Health Check** | http://localhost:8000/health | Estado de servicios |

---

## 📦 Instalación

### Requisitos Previos

**Opción A - Con Docker (Recomendado):**
- [Docker Desktop](https://www.docker.com/products/docker-desktop) (incluye Docker y Docker Compose)
- 4GB RAM mínimo
- 10GB espacio en disco

**Opción B - Sin Docker:**
- Python 3.11+
- Node.js 18+ y npm
- PostgreSQL 15+
- Redis 7+

### Con Docker (Recomendado)

#### Modo Desarrollo

```bash
# 1. Clonar el repositorio
git clone https://github.com/tu-usuario/expense-tracker.git
cd expense-tracker

# 2. Crear archivo .env
cp env.example .env

# 3. Generar SECRET_KEY seguro
python3 -c "import secrets; print(secrets.token_urlsafe(32))"

# 4. Editar .env y actualizar SECRET_KEY
# También puedes configurar otras variables si lo deseas

# 5. Iniciar servicios
docker-compose up -d

# 6. Ver logs (opcional)
docker-compose logs -f

# 7. Verificar estado
docker-compose ps
```

#### Modo Producción

```bash
# Build de imágenes optimizadas
docker-compose -f docker-compose.prod.yml build

# Iniciar servicios
docker-compose -f docker-compose.prod.yml up -d

# Frontend estará en puerto 80 (Nginx)
# Backend en puerto 8000
```

### Sin Docker (Manual)

#### 1. Configurar PostgreSQL

```bash
# Crear base de datos
psql -U postgres
CREATE DATABASE expense_tracker;
CREATE USER expense_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE expense_tracker TO expense_user;
\q
```

#### 2. Configurar Redis

```bash
# Ubuntu/Debian
sudo apt-get install redis-server
sudo systemctl start redis-server

# macOS
brew install redis
brew services start redis

# Windows
# Descargar desde https://github.com/microsoftarchive/redis/releases
```

#### 3. Backend Setup

```bash
cd backend

# Crear entorno virtual
python3 -m venv venv

# Activar entorno virtual
source venv/bin/activate  # Linux/macOS
# o
.\venv\Scripts\activate  # Windows

# Instalar dependencias
pip install -r requirements.txt

# Configurar variables de entorno
cp .env.example .env
# Editar .env con tu configuración

# Ejecutar migraciones
alembic upgrade head

# (Opcional) Insertar categorías predefinidas
python -m app.seeds.categories

# Iniciar servidor
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### 4. Frontend Setup

```bash
cd frontend

# Instalar dependencias
npm install

# Configurar variables de entorno
cp .env.example .env
# Editar .env (por defecto usa http://localhost:8000/api/v1)

# Iniciar servidor de desarrollo
npm run dev
```

---

## ⚙️ Configuración

### Variables de Entorno

El proyecto usa un archivo `.env` para configuración. Ver `env.example` para todas las opciones.

#### Variables Principales

**Aplicación:**
```env
ENVIRONMENT=development  # development | production
DEBUG=true              # false en producción
SECRET_KEY=your-secret-key-here
```

**Base de Datos:**
```env
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/expense_tracker
```

**Redis:**
```env
REDIS_URL=redis://localhost:6379/0
REDIS_PASSWORD=redis_password
```

**JWT:**
```env
JWT_SECRET_KEY=your-jwt-secret
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30
JWT_REFRESH_TOKEN_EXPIRE_DAYS=7
```

**Email (SMTP):**
```env
SMTP_ENABLED=true
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
SMTP_FROM_EMAIL=noreply@expensetracker.com
SMTP_FROM_NAME=Expense Tracker
```

**Frontend:**
```env
VITE_API_BASE_URL=http://localhost:8000/api/v1
```

### Generar SECRET_KEY

```bash
# Python
python3 -c "import secrets; print(secrets.token_urlsafe(32))"

# OpenSSL
openssl rand -base64 32
```

### Configurar Gmail para SMTP

1. Ve a tu cuenta de Google
2. Habilita verificación en dos pasos
3. Genera una "Contraseña de aplicación"
4. Usa esa contraseña en `SMTP_PASSWORD`

---

## 🧪 Testing

### Backend Tests

```bash
cd backend

# Ejecutar todos los tests
pytest

# Con output verbose
pytest -v

# Con cobertura
pytest --cov=app --cov-report=html

# Ver reporte de cobertura
open htmlcov/index.html  # macOS
xdg-open htmlcov/index.html  # Linux
start htmlcov/index.html  # Windows

# Tests específicos
pytest tests/api/test_auth_endpoints.py
pytest tests/api/test_expense_endpoints.py -v
pytest tests/unit/test_report_calculations.py

# Tests con marcadores
pytest -m "not slow"
```

**Cobertura actual:** 95%+  
**Total de tests:** 197+ tests

### Frontend Tests (si configurado)

```bash
cd frontend

# Ejecutar tests
npm test

# Con cobertura
npm test -- --coverage

# Watch mode
npm test -- --watch
```

### E2E Tests (Automatizados)

```bash
# Todos los tests E2E
./scripts/run_all_tests.sh

# Tests individuales
./scripts/test_docker_setup.sh
./scripts/test_auth_flow.sh
./scripts/test_expenses_flow.sh
./scripts/test_reports_flow.sh

# Testing de producción
./scripts/test_production.sh
```

Ver [TESTING_GUIDE.md](TESTING_GUIDE.md) para más detalles.

---

## 📚 API Documentation

### Documentación Interactiva

Una vez iniciado el backend, accede a:

- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

### Principales Endpoints

#### 🔐 Autenticación (`/api/v1/auth`)

```http
POST   /auth/register          # Registrar nuevo usuario
POST   /auth/login             # Login
POST   /auth/refresh           # Refresh token
POST   /auth/verify-email      # Verificar email
POST   /auth/forgot-password   # Solicitar reset
POST   /auth/reset-password    # Resetear password
GET    /auth/me                # Obtener perfil
PUT    /auth/me                # Actualizar perfil
```

#### 💸 Gastos (`/api/v1/expenses`)

```http
GET    /expenses/              # Listar (filtros: category_id, start_date, end_date, payment_method, limit, offset)
POST   /expenses/              # Crear
GET    /expenses/{id}          # Obtener por ID
PUT    /expenses/{id}          # Actualizar
DELETE /expenses/{id}          # Eliminar (soft delete)
GET    /expenses/search        # Buscar por descripción
GET    /expenses/stats/summary # Estadísticas
```

#### 📁 Categorías (`/api/v1/categories`)

```http
GET    /categories/            # Listar
POST   /categories/            # Crear
GET    /categories/{id}        # Obtener por ID
PUT    /categories/{id}        # Actualizar
DELETE /categories/{id}        # Eliminar
GET    /categories/search      # Buscar
```

#### 📊 Reportes (`/api/v1/reports`)

```http
GET    /reports/summary                  # Resumen general
GET    /reports/monthly-trend            # Tendencia mensual
GET    /reports/category-breakdown       # Por categoría
GET    /reports/payment-method-breakdown # Por método de pago
GET    /reports/date-range               # Por rango de fechas
GET    /reports/compare-months           # Comparar meses
GET    /reports/top-categories           # Top categorías
```

#### 📤 Exportación (`/api/v1/expenses/export`)

```http
GET    /expenses/export/csv    # Exportar CSV
GET    /expenses/export/pdf    # Exportar PDF
```

Ver `docs/API_EXAMPLES.md` para ejemplos completos.

---

## 📁 Estructura del Proyecto

```
expense-tracker/
├── backend/                        # Backend FastAPI
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                 # Entry point, FastAPI app
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── router.py           # API router principal
│   │   │   ├── dependencies.py     # Dependencias de FastAPI
│   │   │   └── endpoints/
│   │   │       ├── __init__.py
│   │   │       ├── auth.py         # Endpoints de autenticación
│   │   │       ├── categories.py   # Endpoints de categorías
│   │   │       ├── expenses.py     # Endpoints de gastos
│   │   │       ├── reports.py      # Endpoints de reportes
│   │   │       └── exports.py      # Endpoints de exportación
│   │   ├── core/
│   │   │   ├── __init__.py
│   │   │   ├── config.py           # Configuración (Pydantic Settings)
│   │   │   ├── database.py         # Setup de SQLAlchemy
│   │   │   ├── security.py         # JWT, passwords
│   │   │   └── redis.py            # Cliente Redis
│   │   ├── models/                 # SQLAlchemy models
│   │   │   ├── __init__.py
│   │   │   ├── user.py
│   │   │   ├── expense.py
│   │   │   ├── category.py
│   │   │   ├── email_verification_token.py
│   │   │   └── password_reset_token.py
│   │   ├── schemas/                # Pydantic schemas
│   │   │   ├── __init__.py
│   │   │   ├── user.py
│   │   │   ├── expense.py
│   │   │   ├── category.py
│   │   │   ├── email_verification_token.py
│   │   │   └── password_reset_token.py
│   │   ├── crud/                   # CRUD operations
│   │   │   ├── __init__.py
│   │   │   ├── user.py
│   │   │   ├── expense.py
│   │   │   ├── category.py
│   │   │   └── report.py
│   │   ├── services/               # Business logic
│   │   │   ├── __init__.py
│   │   │   └── email.py            # Email service (SMTP)
│   │   ├── middleware/
│   │   │   ├── __init__.py
│   │   │   └── rate_limit.py       # Rate limiting
│   │   ├── templates/              # Email templates
│   │   │   ├── base.html
│   │   │   ├── verify_email.html
│   │   │   ├── reset_password.html
│   │   │   └── ...
│   │   └── seeds/                  # Database seeds
│   │       ├── __init__.py
│   │       ├── categories.py
│   │       └── README.md
│   ├── tests/                      # Tests (pytest)
│   │   ├── __init__.py
│   │   ├── conftest.py             # Fixtures globales
│   │   ├── test_main.py
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── test_auth_endpoints.py
│   │   │   ├── test_expense_endpoints.py
│   │   │   ├── test_category_endpoints.py
│   │   │   ├── test_report_endpoints.py
│   │   │   └── test_export_endpoints.py
│   │   ├── unit/
│   │   │   ├── __init__.py
│   │   │   └── test_report_calculations.py
│   │   └── integration/
│   │       ├── __init__.py
│   │       └── test_expense_flow.py
│   ├── alembic/                    # Database migrations
│   │   ├── env.py
│   │   ├── script.py.mako
│   │   ├── README
│   │   └── versions/
│   │       └── 20251008_0000-initial_migration.py
│   ├── alembic.ini                 # Alembic config
│   ├── pytest.ini                  # Pytest config
│   ├── requirements.txt            # Python dependencies
│   ├── Dockerfile                  # Docker image
│   ├── docker-entrypoint.sh        # Docker entrypoint script
│   └── .dockerignore
│
├── frontend/                       # Frontend React
│   ├── public/
│   │   └── vite.svg
│   ├── src/
│   │   ├── main.tsx                # Entry point
│   │   ├── App.tsx                 # App component
│   │   ├── App.css
│   │   ├── index.css               # Tailwind imports
│   │   ├── vite-env.d.ts
│   │   ├── components/             # Reusable components
│   │   │   ├── AppLayout.tsx       # Layout wrapper
│   │   │   ├── ProtectedRoute.tsx  # Route guard
│   │   │   ├── Button.tsx
│   │   │   ├── Input.tsx
│   │   │   ├── Card.tsx
│   │   │   ├── Modal.tsx
│   │   │   ├── Pagination.tsx
│   │   │   ├── StatsCard.tsx
│   │   │   ├── CategoryPieChart.tsx
│   │   │   ├── MonthlyTrendChart.tsx
│   │   │   ├── MonthComparisonChart.tsx
│   │   │   ├── ExpenseTable.tsx
│   │   │   ├── ExpenseForm.tsx
│   │   │   ├── ExpenseFilters.tsx
│   │   │   ├── CategoryList.tsx
│   │   │   ├── CategoryForm.tsx
│   │   │   ├── ReportFilters.tsx
│   │   │   ├── MonthlyReportCard.tsx
│   │   │   ├── NotificationToast.tsx
│   │   │   └── index.ts
│   │   ├── pages/                  # Page components
│   │   │   ├── index.ts
│   │   │   ├── Login.tsx
│   │   │   ├── Register.tsx
│   │   │   ├── ForgotPassword.tsx
│   │   │   ├── ResetPassword.tsx
│   │   │   ├── VerifyEmail.tsx
│   │   │   ├── Dashboard.tsx
│   │   │   ├── Expenses.tsx
│   │   │   ├── Categories.tsx
│   │   │   ├── Reports.tsx
│   │   │   └── Profile.tsx
│   │   ├── services/               # API services
│   │   │   ├── api.ts              # Axios instance + interceptors
│   │   │   ├── auth.ts             # Auth API calls
│   │   │   ├── categories.ts       # Categories API calls
│   │   │   ├── expenses.ts         # Expenses API calls
│   │   │   └── reports.ts          # Reports API calls
│   │   ├── context/                # React Contexts
│   │   │   ├── AuthContext.tsx     # Auth state management
│   │   │   └── NotificationContext.tsx  # Notifications
│   │   └── utils/
│   │       └── formatters.ts       # Helper functions
│   ├── index.html
│   ├── package.json
│   ├── package-lock.json
│   ├── tsconfig.json
│   ├── tsconfig.app.json
│   ├── tsconfig.node.json
│   ├── vite.config.ts              # Vite configuration
│   ├── tailwind.config.js          # Tailwind configuration
│   ├── postcss.config.js
│   ├── eslint.config.js
│   ├── Dockerfile                  # Development Dockerfile
│   ├── Dockerfile.prod             # Production Dockerfile
│   ├── nginx.conf                  # Nginx config for production
│   ├── .dockerignore
│   └── README.md
│
├── scripts/                        # Utility scripts
│   ├── quick_start.sh              # One-command setup
│   ├── test_docker_setup.sh        # Docker tests
│   ├── test_auth_flow.sh           # Auth tests
│   ├── test_expenses_flow.sh       # Expenses tests
│   ├── test_reports_flow.sh        # Reports tests
│   ├── run_all_tests.sh            # Run all E2E tests
│   ├── test_production.sh          # Production tests
│   ├── cleanup.sh                  # Cleanup utility
│   └── README.md
│
├── docs/                           # Additional documentation
│   ├── API_EXAMPLES.md
│   ├── ARCHITECTURE.md
│   └── DEPLOYMENT.md
│
├── docker-compose.yml              # Development compose
├── docker-compose.prod.yml         # Production compose
├── env.example                     # Environment template
├── .env                            # Environment file (not in git)
├── .gitignore
├── TESTING_GUIDE.md                # E2E testing guide
├── CONTRIBUTING.md                 # Contributing guide
├── LICENSE
├── README.md                       # This file
└── PROJECT_SUMMARY.md              # Project summary
```

---

## 💻 Desarrollo

### Comandos Útiles

#### Docker

```bash
# Ver logs en tiempo real
docker-compose logs -f

# Logs de un servicio específico
docker-compose logs -f backend
docker-compose logs -f frontend

# Reconstruir imágenes
docker-compose build
docker-compose up -d --build

# Detener servicios
docker-compose down

# Detener y eliminar volúmenes (⚠️ elimina datos)
docker-compose down -v

# Reiniciar un servicio
docker-compose restart backend

# Ejecutar comando en contenedor
docker-compose exec backend bash
docker-compose exec frontend sh

# Ver estado
docker-compose ps

# Ver uso de recursos
docker stats
```

#### Base de Datos

```bash
# Acceder a PostgreSQL
docker-compose exec db psql -U postgres -d expense_tracker

# Dentro de psql:
\dt                    # Listar tablas
\d users              # Describir tabla
SELECT * FROM users;   # Query
\q                    # Salir

# Ejecutar migrations
docker-compose exec backend alembic upgrade head

# Crear nueva migración
docker-compose exec backend alembic revision --autogenerate -m "descripción"

# Ver historial
docker-compose exec backend alembic history

# Rollback
docker-compose exec backend alembic downgrade -1
```

#### Redis

```bash
# Acceder a Redis CLI
docker-compose exec redis redis-cli -a redis_password

# Comandos útiles:
KEYS *                # Ver todas las claves
GET key_name          # Obtener valor
DEL key_name          # Eliminar clave
FLUSHALL              # Limpiar todo (⚠️ cuidado)
INFO                  # Información del servidor
quit                  # Salir
```

#### Backend

```bash
cd backend

# Activar virtual environment
source venv/bin/activate

# Ejecutar servidor con hot reload
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Ejecutar tests
pytest -v

# Ejecutar con coverage
pytest --cov=app --cov-report=html

# Formatear código
black app/
isort app/

# Linting
flake8 app/
mypy app/
```

#### Frontend

```bash
cd frontend

# Iniciar dev server
npm run dev

# Build para producción
npm run build

# Preview build
npm run preview

# Linting
npm run lint

# Formatear
npm run format
```

### Hot Reload

- **Backend:** Uvicorn detecta cambios y recarga automáticamente
- **Frontend:** Vite HMR (Hot Module Replacement) actualiza sin refresh completo
- **Docker (dev):** Volúmenes montados permiten hot reload

### Debugging

#### Backend

```python
# Agregar breakpoint
import pdb; pdb.set_trace()

# O con ipdb (mejor)
import ipdb; ipdb.set_trace()

# Ver logs
docker-compose logs -f backend
```

#### Frontend

```typescript
// Console.log
console.log('Debug:', variable);

// React DevTools (instalar extensión en browser)
// Redux DevTools (si usas Redux)

// Ver logs
docker-compose logs -f frontend
```

---

## 🚀 Deployment

### Opción 1: Docker Compose (Producción)

```bash
# En tu servidor

# 1. Clonar repositorio
git clone https://github.com/tu-usuario/expense-tracker.git
cd expense-tracker

# 2. Configurar .env para producción
cp env.example .env
# Editar con valores de producción

# 3. Build imágenes
docker-compose -f docker-compose.prod.yml build

# 4. Iniciar servicios
docker-compose -f docker-compose.prod.yml up -d

# 5. Verificar
docker-compose -f docker-compose.prod.yml ps
```

### Opción 2: Kubernetes (Avanzado)

Ver `docs/DEPLOYMENT.md` para configuración de Kubernetes.

### Opción 3: PaaS (Heroku, Railway, Render)

Ver `docs/DEPLOYMENT.md` para guías específicas.

### Consideraciones de Producción

- ✅ Usar `DEBUG=false`
- ✅ Configurar `SECRET_KEY` fuerte
- ✅ Configurar SMTP real
- ✅ Usar base de datos externa (no en contenedor)
- ✅ Configurar backups automáticos
- ✅ Usar SSL/TLS (HTTPS)
- ✅ Configurar dominio personalizado
- ✅ Monitoreo y logging (Sentry, DataDog, etc.)
- ✅ Configurar CI/CD (GitHub Actions)

---

## 🤝 Contribuir

¡Las contribuciones son bienvenidas! Por favor lee [CONTRIBUTING.md](CONTRIBUTING.md) para detalles sobre nuestro código de conducta y el proceso para enviar pull requests.

### Pasos para Contribuir

1. **Fork** el proyecto
2. **Crea** una rama para tu feature
   ```bash
   git checkout -b feature/AmazingFeature
   ```
3. **Commit** tus cambios
   ```bash
   git commit -m 'feat: add some amazing feature'
   ```
4. **Push** a la rama
   ```bash
   git push origin feature/AmazingFeature
   ```
5. **Abre** un Pull Request

### Convenciones de Código

- **Backend:** Seguir PEP 8 (usar `black` y `isort`)
- **Frontend:** Seguir ESLint config
- **Commits:** Usar [Conventional Commits](https://www.conventionalcommits.org/)
  - `feat:` - Nueva funcionalidad
  - `fix:` - Corrección de bug
  - `docs:` - Cambios en documentación
  - `style:` - Cambios de formato
  - `refactor:` - Refactorización
  - `test:` - Agregar/modificar tests
  - `chore:` - Tareas de mantenimiento

### Tests

```bash
# Backend - deben pasar todos los tests
cd backend
pytest

# Frontend - asegurar que pasa linting
cd frontend
npm run lint
```

---

## 📄 Licencia

Este proyecto está bajo la Licencia MIT. Ver el archivo [LICENSE](LICENSE) para más detalles.

---

## 👨‍💻 Autor

**Gabriel Arincon**
- Proyecto de práctica para demostrar habilidades en desarrollo full-stack
- Stack: FastAPI, React, TypeScript, PostgreSQL, Docker

---

## 🙏 Agradecimientos

- [FastAPI](https://fastapi.tiangolo.com/) - Framework web increíblemente rápido y fácil de usar
- [React](https://react.dev/) - La biblioteca UI más popular
- [TailwindCSS](https://tailwindcss.com/) - Framework CSS utility-first
- [SQLAlchemy](https://www.sqlalchemy.org/) - ORM poderoso y flexible
- [Pydantic](https://docs.pydantic.dev/) - Validación de datos con Python
- [Chart.js](https://www.chartjs.org/) - Gráficos hermosos y simples
- Toda la comunidad de open source

---

## 📞 Contacto y Soporte

¿Preguntas, problemas o sugerencias?

- **Issues:** [GitHub Issues](https://github.com/tu-usuario/expense-tracker/issues)
- **Discussions:** [GitHub Discussions](https://github.com/tu-usuario/expense-tracker/discussions)
- **Email:** your.email@example.com

---

## 📊 Estadísticas del Proyecto

- **Líneas de código backend:** ~8,000+
- **Líneas de código frontend:** ~6,000+
- **Tests:** 197+ tests automatizados
- **Cobertura de tests:** 95%+
- **Endpoints API:** 40+
- **Componentes React:** 25+
- **Tiempo de desarrollo:** 4 semanas

---

## 🗺️ Roadmap

### Futuras Funcionalidades

- [ ] Modo oscuro
- [ ] Múltiples monedas
- [ ] Presupuestos mensuales con alertas
- [ ] Metas de ahorro
- [ ] Compartir gastos (split expenses)
- [ ] App móvil (React Native)
- [ ] Integración con bancos (Plaid)
- [ ] Machine Learning para categorización automática
- [ ] Webhooks para integraciones
- [ ] GraphQL API (alternativa)

---

<div align="center">

**⭐ Si te gusta este proyecto, dale una estrella en GitHub! ⭐**

Made with ❤️ and ☕

</div>
