# 🧪 Guía de Testing End-to-End - Expense Tracker

Esta guía te ayudará a verificar que toda la aplicación funciona correctamente en Docker.

## 📋 Pre-requisitos

1. **Docker Desktop** debe estar instalado y ejecutándose
2. El archivo `.env` debe estar configurado (ya está listo)
3. Puertos `5432`, `6379`, `8000`, y `5173` deben estar disponibles

## 🚀 Paso 1: Iniciar la Aplicación

### Iniciar servicios en modo desarrollo:

```bash
cd /Users/gabrielarincon/Study/projects-gaby/expense-tracker

# Iniciar todos los servicios
docker-compose up -d

# Ver logs en tiempo real
docker-compose logs -f

# Ver logs de un servicio específico
docker-compose logs -f backend
docker-compose logs -f frontend
```

### Verificar que los servicios estén corriendo:

```bash
# Ver estado de los contenedores
docker-compose ps

# Deberías ver 4 servicios corriendo:
# - db (PostgreSQL) - puerto 5432
# - redis (Redis) - puerto 6379
# - backend (FastAPI) - puerto 8000
# - frontend (React/Vite) - puerto 5173
```

### Verificar health checks:

```bash
# Backend health check
curl http://localhost:8000/health

# Debería responder:
# {"status":"healthy","database":"connected","redis":"connected"}
```

## 🧪 T33.1: Flujo de Registro y Login

### Opción A: Pruebas con el Frontend (http://localhost:5173)

1. **Acceder a la aplicación:**
   - Abrir navegador en: `http://localhost:5173`
   - Deberías ver la página de Login

2. **Registrar un nuevo usuario:**
   - Click en "Create an account"
   - Llenar el formulario:
     - Email: `test@example.com`
     - Nombre: `Test User`
     - Password: `TestPass123!`
     - Confirmar Password: `TestPass123!`
   - Click en "Sign Up"
   - Deberías ver un mensaje de éxito y ser redirigido al Dashboard

3. **Verificar Dashboard:**
   - Deberías ver:
     - Sidebar con navegación
     - Stats cards (0 expenses, $0.00 total)
     - Gráfico de categorías (vacío)
     - Tabla de gastos recientes (vacía)

4. **Logout y Login:**
   - Click en el menú de usuario (arriba derecha)
   - Click en "Sign Out"
   - Deberías ser redirigido a Login
   - Login con las credenciales:
     - Email: `test@example.com`
     - Password: `TestPass123!`
   - Deberías volver al Dashboard

5. **Verificar "Remember Me":**
   - Logout nuevamente
   - Login sin marcar "Remember Me"
   - Cerrar y abrir el navegador
   - Deberías tener que hacer login de nuevo
   - Login marcando "Remember Me"
   - Cerrar y abrir el navegador
   - Deberías seguir logueado

### Opción B: Pruebas con API (usando el script)

```bash
# Ejecutar script de pruebas de autenticación
cd /Users/gabrielarincon/Study/projects-gaby/expense-tracker
./scripts/test_auth_flow.sh
```

### Opción C: Pruebas con curl

```bash
# 1. Registrar usuario
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "name": "Test User",
    "password": "TestPass123!"
  }'

# Guarda el access_token de la respuesta

# 2. Login
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "TestPass123!"
  }'

# 3. Verificar perfil (usa el token obtenido)
curl -X GET http://localhost:8000/api/v1/auth/me \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

## 💰 T33.2: Flujo de Crear, Editar y Eliminar Gastos

### Con el Frontend:

1. **Crear una categoría primero:**
   - Ir a "Categories" en el sidebar
   - Click en "New Category"
   - Nombre: `Groceries`
   - Color: `#10B981` (verde)
   - Click en "Create"

2. **Crear un gasto:**
   - Ir a "Expenses"
   - Click en "New Expense"
   - Llenar el formulario:
     - Amount: `50.00`
     - Category: `Groceries`
     - Description: `Weekly grocery shopping`
     - Payment Method: `Credit Card`
     - Date: (hoy)
   - Click en "Create Expense"
   - Deberías ver el gasto en la tabla

3. **Editar el gasto:**
   - Click en el botón de editar (lápiz) en el gasto
   - Cambiar el monto a `55.00`
   - Cambiar descripción a `Weekly grocery shopping (updated)`
   - Click en "Update Expense"
   - Los cambios deberían reflejarse

4. **Eliminar el gasto:**
   - Click en el botón de eliminar (papelera) en el gasto
   - Confirmar la eliminación
   - El gasto debería desaparecer de la tabla

5. **Verificar en Dashboard:**
   - Ir a "Dashboard"
   - Las estadísticas deberían reflejar los cambios

### Con el script:

```bash
./scripts/test_expenses_flow.sh
```

## 📊 T33.3: Flujo de Generación de Reportes

### Con el Frontend:

1. **Crear datos de prueba:**
   - Crear al menos 3 categorías diferentes
   - Crear al menos 10 gastos en diferentes:
     - Meses (mes actual y anterior)
     - Categorías
     - Métodos de pago

2. **Ver reportes:**
   - Ir a "Reports" en el sidebar
   - Deberías ver:
     - Sección "Total Spending"
     - Gráfico de tendencia mensual
     - Tabla de gastos por categoría
     - Gráfico de comparación de meses

3. **Filtrar reportes:**
   - Usar los filtros:
     - Date Range: "Last 3 Months"
     - Category: "All Categories"
     - Payment Method: "All Methods"
   - Click en "Apply Filters"
   - Los gráficos deberían actualizarse

4. **Comparar meses:**
   - Seleccionar dos meses diferentes
   - Ver la comparación visual
   - Verificar los porcentajes de cambio

### Con el script:

```bash
./scripts/test_reports_flow.sh
```

## 📤 T33.4: Flujo de Exportación de Datos

### Exportar CSV:

1. **En la página de Reports:**
   - Click en "Export CSV"
   - Debería descargarse un archivo `expenses_export_YYYYMMDD.csv`
   - Abrir el archivo en Excel/Google Sheets
   - Verificar que contenga:
     - Todas las columnas (Date, Amount, Category, Description, Payment Method)
     - Todos los gastos filtrados

2. **Con filtros aplicados:**
   - Aplicar filtros (ej: solo "Groceries")
   - Export CSV
   - Verificar que solo exporte los gastos filtrados

### Exportar PDF:

1. **En la página de Reports:**
   - Click en "Export PDF"
   - Debería descargarse un archivo `expenses_report_YYYYMMDD.pdf`
   - Abrir el PDF
   - Verificar que contenga:
     - Header con título y fecha
     - Resumen de estadísticas
     - Tabla de gastos
     - Footer con paginación

### Con curl:

```bash
# Exportar CSV
curl -X GET "http://localhost:8000/api/v1/expenses/export/csv" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  --output expenses.csv

# Exportar PDF
curl -X GET "http://localhost:8000/api/v1/expenses/export/pdf" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  --output expenses.pdf
```

## 🐳 T33.5: Verificar Funcionamiento en Docker

### 1. Verificar Persistencia de Datos:

```bash
# 1. Crear algunos datos (gastos, categorías)
# 2. Detener los contenedores
docker-compose down

# 3. Iniciar de nuevo
docker-compose up -d

# 4. Verificar que los datos siguen ahí
# Login y verificar en el frontend
```

### 2. Verificar Health Checks:

```bash
# Ver health de todos los servicios
docker-compose ps

# Todos deberían mostrar "healthy" en la columna STATUS
```

### 3. Verificar Logs:

```bash
# Ver logs del backend
docker-compose logs backend | tail -50

# Deberías ver:
# - Startup messages
# - Database connection
# - Redis connection
# - Alembic migrations

# Ver logs de la base de datos
docker-compose logs db | tail -20
```

### 4. Verificar Volúmenes:

```bash
# Listar volúmenes
docker volume ls | grep expense-tracker

# Deberías ver:
# - expense-tracker_postgres_data
# - expense-tracker_redis_data
```

### 5. Verificar Red:

```bash
# Inspeccionar la red
docker network inspect expense-tracker_default

# Deberías ver los 4 servicios conectados
```

### 6. Verificar Variables de Entorno:

```bash
# Ver variables en el contenedor backend
docker-compose exec backend env | grep -E "DATABASE|REDIS|SECRET"

# Deberías ver las variables del .env
```

### 7. Acceder a la Base de Datos:

```bash
# Conectar a PostgreSQL
docker-compose exec db psql -U postgres -d expense_tracker

# Ejecutar queries:
# \dt  -- Listar tablas
# SELECT COUNT(*) FROM users;
# SELECT COUNT(*) FROM expenses;
# \q   -- Salir
```

### 8. Acceder a Redis:

```bash
# Conectar a Redis
docker-compose exec redis redis-cli -a redis_password

# Ejecutar comandos:
# KEYS *  -- Ver todas las claves
# INFO    -- Ver información del servidor
# quit    -- Salir
```

### 9. Probar Hot Reload (Desarrollo):

```bash
# 1. Con docker-compose corriendo, editar un archivo del backend
# Ej: backend/app/main.py - cambiar el título de la API

# 2. Ver logs
docker-compose logs -f backend

# Deberías ver que Uvicorn detecta el cambio y recarga

# 3. Verificar en http://localhost:8000/docs
# El título debería haberse actualizado
```

### 10. Prueba de Stress (Opcional):

```bash
# Instalar apache-bench si no lo tienes
# brew install apache-bench

# Hacer 1000 requests concurrentes
ab -n 1000 -c 10 \
  -H "Authorization: Bearer YOUR_TOKEN" \
  http://localhost:8000/api/v1/expenses/

# Verificar que el servidor responda sin errores
```

## 🔍 Verificación de Producción (docker-compose.prod.yml)

### 1. Build y start en modo producción:

```bash
# Build todas las imágenes
docker-compose -f docker-compose.prod.yml build

# Iniciar en modo producción
docker-compose -f docker-compose.prod.yml up -d

# Ver logs
docker-compose -f docker-compose.prod.yml logs -f
```

### 2. Verificar diferencias de producción:

- Frontend debería servirse desde Nginx en puerto 80
- Backend debería tener múltiples workers
- Debug debería estar desactivado
- Compresión gzip debería estar activa

### 3. Probar frontend de producción:

```bash
# El frontend debería estar en http://localhost:80
curl -I http://localhost/

# Verificar headers:
# - Content-Encoding: gzip
# - X-Frame-Options: DENY
# - X-Content-Type-Options: nosniff
```

## ✅ Checklist de Verificación

### T33.1: Registro y Login
- [ ] Registro de nuevo usuario funciona
- [ ] Email validation funciona
- [ ] Password strength validation funciona
- [ ] Login con credenciales correctas funciona
- [ ] Login con credenciales incorrectas falla apropiadamente
- [ ] Token JWT es generado y guardado
- [ ] "Remember Me" persiste la sesión
- [ ] Logout limpia el token
- [ ] Protected routes redirigen a login
- [ ] Verificar email endpoint funciona (si SMTP habilitado)

### T33.2: CRUD de Gastos
- [ ] Crear categoría funciona
- [ ] Crear gasto con categoría válida funciona
- [ ] Validación de monto funciona (no negativo, no cero)
- [ ] Validación de fecha funciona
- [ ] Editar gasto actualiza correctamente
- [ ] Eliminar gasto (soft delete) funciona
- [ ] Listar gastos con paginación funciona
- [ ] Filtrar gastos por categoría funciona
- [ ] Filtrar gastos por fecha funciona
- [ ] Buscar gastos por descripción funciona

### T33.3: Reportes
- [ ] Dashboard muestra estadísticas correctas
- [ ] Gráfico de categorías se renderiza
- [ ] Tendencia mensual se calcula correctamente
- [ ] Comparación de meses funciona
- [ ] Filtros de reportes aplican correctamente
- [ ] Expense breakdown por categoría es correcto
- [ ] Expense breakdown por método de pago es correcto
- [ ] Date range filter funciona

### T33.4: Exportación
- [ ] Export CSV genera archivo correcto
- [ ] CSV contiene todas las columnas
- [ ] CSV respeta filtros aplicados
- [ ] Export PDF genera archivo correcto
- [ ] PDF tiene formato profesional
- [ ] PDF contiene estadísticas
- [ ] PDF respeta filtros aplicados

### T33.5: Docker
- [ ] Todos los servicios inician correctamente
- [ ] Health checks pasan
- [ ] Base de datos persiste después de restart
- [ ] Redis funciona correctamente
- [ ] Migraciones se ejecutan automáticamente
- [ ] Volúmenes mantienen datos
- [ ] Hot reload funciona en desarrollo
- [ ] Producción sirve archivos estáticos correctamente
- [ ] Nginx comprime respuestas
- [ ] Security headers están presentes

## 🐛 Troubleshooting

### Puerto ya en uso:
```bash
# Encontrar proceso usando el puerto
lsof -i :8000  # o 5173, 5432, 6379

# Matar el proceso
kill -9 PID
```

### Docker no inicia:
```bash
# Limpiar todo y empezar de nuevo
docker-compose down -v
docker system prune -a
docker-compose up -d --build
```

### Migraciones fallan:
```bash
# Ejecutar migraciones manualmente
docker-compose exec backend alembic upgrade head

# Ver estado de migraciones
docker-compose exec backend alembic current
```

### Base de datos corrupta:
```bash
# Resetear base de datos
docker-compose down -v
docker volume rm expense-tracker_postgres_data
docker-compose up -d
```

### Frontend no se conecta al backend:
```bash
# Verificar VITE_API_BASE_URL en .env
# Debe ser: VITE_API_BASE_URL=http://localhost:8000/api/v1

# Rebuild frontend
docker-compose restart frontend
```

## 📝 Notas

- Todos los tests deben pasar antes de considerar T33 completo
- Documentar cualquier bug encontrado
- Tomar screenshots de errores para debugging
- Verificar en diferentes navegadores (Chrome, Firefox, Safari)
- Probar en modo responsive (mobile, tablet)

## 🎉 Completado

Una vez que todos los checklist items estén marcados, T33 está completo y listo para documentación final (T34).

