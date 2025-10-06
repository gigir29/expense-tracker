# Expense Tracker

Una aplicación web full-stack para rastrear y analizar gastos personales. Construida con FastAPI, React, PostgreSQL y Docker.

## 🚀 Características

- **Autenticación segura:** Registro, login, verificación de email y recuperación de contraseña con JWT
- **Gestión de gastos:** Crear, editar, eliminar y listar gastos con categorización detallada
- **Categorías personalizadas:** Además de las categorías predefinidas, los usuarios pueden crear las suyas propias
- **Reportes avanzados:** Análisis mensual, comparación entre períodos, gráficos y estadísticas
- **Filtros potentes:** Por fecha, categoría, monto y método de pago
- **Exportación de datos:** CSV y PDF con reportes detallados
- **Interfaz responsive:** Funciona en desktop y móviles
- **API RESTful:** Documentada con OpenAPI/Swagger

## 🛠️ Stack Tecnológico

### Backend
- **FastAPI** - Framework web moderno y rápido
- **SQLAlchemy 2.0** - ORM con soporte async
- **PostgreSQL** - Base de datos
- **Alembic** - Migraciones de base de datos
- **JWT (python-jose)** - Autenticación
- **Pydantic v2** - Validación de datos
- **pytest** - Testing
- **Redis** - Caché y rate limiting

### Frontend
- **React** - Biblioteca UI
- **React Router** - Navegación
- **Axios** - Cliente HTTP
- **Chart.js** - Visualización de datos
- **TailwindCSS** - Estilos

### DevOps
- **Docker** - Contenedorización
- **Docker Compose** - Orquestación
- **Nginx** - Reverse proxy (producción)

## 📋 Requisitos Previos

- **Docker** y **Docker Compose** (recomendado)
- O alternativamente:
  - Python 3.11+
  - Node.js 18+
  - PostgreSQL 14+
  - Redis 7+

## 🚀 Inicio Rápido con Docker

### 1. Clonar el repositorio

```bash
git clone https://github.com/tu-usuario/expense-tracker.git
cd expense-tracker
```

### 2. Configurar variables de entorno

```bash
cp .env.example .env
```

Edita el archivo `.env` con tus configuraciones.

### 3. Levantar los servicios

```bash
# Modo desarrollo
docker-compose up -d

# Modo producción
docker-compose -f docker-compose.prod.yml up -d
```

### 4. Acceder a la aplicación

- **Frontend:** http://localhost:3000
- **Backend API:** http://localhost:8000
- **API Docs (Swagger):** http://localhost:8000/docs
- **API Docs (ReDoc):** http://localhost:8000/redoc

## 💻 Instalación Local (Sin Docker)

### Backend

```bash
cd backend

# Crear entorno virtual
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt

# Configurar variables de entorno
cp .env.example .env
# Edita .env con tus configuraciones

# Ejecutar migraciones
alembic upgrade head

# Iniciar servidor de desarrollo
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend

```bash
cd frontend

# Instalar dependencias
npm install

# Configurar variables de entorno
cp .env.example .env
# Edita .env con tus configuraciones

# Iniciar servidor de desarrollo
npm run dev
```

## 🗄️ Base de Datos

### Migraciones

```bash
# Crear una nueva migración
alembic revision --autogenerate -m "descripción del cambio"

# Aplicar migraciones
alembic upgrade head

# Revertir última migración
alembic downgrade -1

# Ver historial de migraciones
alembic history
```

### Seed Data

Para insertar las categorías predefinidas:

```bash
python -m app.seeds.categories
```

## 🧪 Testing

### Backend

```bash
cd backend

# Ejecutar todos los tests
pytest

# Con cobertura
pytest --cov=app --cov-report=html

# Tests específicos
pytest tests/test_auth.py
pytest tests/test_expenses.py -v
```

### Frontend

```bash
cd frontend

# Ejecutar tests
npm test

# Con cobertura
npm test -- --coverage
```

## 📚 Documentación de la API

Una vez que el backend esté corriendo, puedes acceder a la documentación interactiva:

- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

### Endpoints Principales

#### Autenticación
- `POST /api/auth/register` - Registrar nuevo usuario
- `POST /api/auth/login` - Iniciar sesión
- `POST /api/auth/refresh` - Refrescar token
- `POST /api/auth/verify-email` - Verificar email
- `POST /api/auth/forgot-password` - Solicitar reset de contraseña
- `POST /api/auth/reset-password` - Resetear contraseña
- `GET /api/auth/me` - Obtener usuario actual
- `PUT /api/auth/me` - Actualizar perfil

#### Gastos
- `GET /api/expenses` - Listar gastos (con filtros y paginación)
- `POST /api/expenses` - Crear gasto
- `GET /api/expenses/{id}` - Obtener gasto específico
- `PUT /api/expenses/{id}` - Actualizar gasto
- `DELETE /api/expenses/{id}` - Eliminar gasto

#### Categorías
- `GET /api/categories` - Listar categorías
- `POST /api/categories` - Crear categoría personalizada
- `PUT /api/categories/{id}` - Actualizar categoría
- `DELETE /api/categories/{id}` - Eliminar categoría

#### Reportes
- `GET /api/reports/monthly` - Reporte mensual
- `GET /api/reports/comparison` - Comparación entre meses
- `GET /api/reports/statistics` - Estadísticas generales
- `GET /api/reports/by-category` - Análisis por categoría

#### Exportación
- `GET /api/exports/csv` - Exportar a CSV
- `GET /api/exports/pdf` - Exportar a PDF

## 🔧 Configuración

### Variables de Entorno

Consulta el archivo `.env.example` para ver todas las variables disponibles. Las más importantes:

**Backend:**
- `DATABASE_URL` - URL de conexión a PostgreSQL
- `SECRET_KEY` - Clave secreta para JWT
- `SMTP_HOST` - Servidor SMTP para emails
- `SMTP_USER` - Usuario SMTP
- `SMTP_PASSWORD` - Contraseña SMTP
- `REDIS_URL` - URL de conexión a Redis

**Frontend:**
- `VITE_API_URL` - URL del backend API

## 🐳 Docker

### Comandos Útiles

```bash
# Ver logs
docker-compose logs -f

# Ver logs de un servicio específico
docker-compose logs -f backend

# Reconstruir imágenes
docker-compose build

# Detener servicios
docker-compose down

# Detener y eliminar volúmenes
docker-compose down -v

# Ejecutar comando en contenedor
docker-compose exec backend bash
docker-compose exec frontend sh

# Ver estado de servicios
docker-compose ps
```

## 📊 Estructura del Proyecto

```
expense-tracker/
├── backend/                    # Backend FastAPI
│   ├── app/
│   │   ├── api/
│   │   │   ├── endpoints/     # Endpoints de la API
│   │   │   └── dependencies.py
│   │   ├── core/              # Configuración core
│   │   │   ├── config.py
│   │   │   ├── database.py
│   │   │   ├── security.py
│   │   │   └── redis.py
│   │   ├── models/            # Modelos SQLAlchemy
│   │   ├── schemas/           # Schemas Pydantic
│   │   ├── crud/              # Operaciones CRUD
│   │   ├── services/          # Servicios (email, etc.)
│   │   └── main.py
│   ├── tests/                 # Tests
│   ├── alembic/               # Migraciones
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/                   # Frontend React
│   ├── src/
│   │   ├── components/        # Componentes reutilizables
│   │   ├── pages/             # Páginas
│   │   ├── services/          # Servicios (API, auth)
│   │   ├── context/           # React contexts
│   │   └── utils/             # Utilidades
│   ├── public/
│   ├── package.json
│   └── Dockerfile
├── docker-compose.yml         # Docker Compose desarrollo
├── docker-compose.prod.yml    # Docker Compose producción
├── .env.example               # Template de variables de entorno
├── .gitignore
└── README.md
```

## 🤝 Contribuir

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'feat: add some amazing feature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

### Convenciones de Commits

Usamos [Conventional Commits](https://www.conventionalcommits.org/):

- `feat:` - Nueva característica
- `fix:` - Corrección de bug
- `docs:` - Cambios en documentación
- `style:` - Cambios de formato (no afectan el código)
- `refactor:` - Refactorización de código
- `test:` - Agregar o modificar tests
- `chore:` - Tareas de mantenimiento

## 📝 Licencia

Este proyecto es un ejercicio de aprendizaje y está disponible bajo la licencia MIT.

## 👨‍💻 Autor

Creado como proyecto de práctica para demostrar habilidades en desarrollo full-stack con FastAPI y React.

## 🙏 Agradecimientos

- FastAPI por su excelente framework
- La comunidad de React
- Todos los contribuidores de las librerías open source utilizadas

---

**¿Preguntas o problemas?** Abre un issue en el repositorio.

