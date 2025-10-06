# PRD: Aplicación Expense Tracker

## Introducción/Descripción General

El Expense Tracker es una aplicación web full-stack que permite a los usuarios registrarse, rastrear y analizar sus gastos personales. La aplicación proporciona autenticación segura de usuarios, gestión integral de gastos y capacidades de reportes detallados. Los usuarios pueden mantener sus propias cuentas, gestionar gastos con categorización detallada y obtener información a través de varios reportes y análisis.

Este proyecto sirve como un ejercicio práctico de aprendizaje para construir una aplicación lista para producción usando FastAPI, SQLAlchemy, autenticación JWT, pytest para pruebas y Docker para la contenedorización.

## Objetivos

1. Proporcionar una plataforma segura y fácil de usar para el seguimiento de gastos personales
2. Permitir a los usuarios categorizar y describir sus gastos en detalle
3. Entregar información significativa a través de reportes, gráficos y estadísticas
4. Demostrar mejores prácticas en desarrollo de API, pruebas y despliegue
5. Crear una arquitectura escalable que pueda extenderse con características adicionales

## Historias de Usuario

### Autenticación y Gestión de Usuarios
- **HU-1:** Como usuario nuevo, quiero registrarme con mi email, contraseña, nombre e información de perfil para poder comenzar a rastrear mis gastos
- **HU-2:** Como usuario registrado, quiero verificar mi dirección de email para que mi cuenta sea segura
- **HU-3:** Como usuario que olvidó su contraseña, quiero restablecerla vía email para poder recuperar el acceso a mi cuenta
- **HU-4:** Como usuario, quiero iniciar sesión de forma segura usando tokens JWT para que mis datos permanezcan privados

### Gestión de Gastos
- **HU-5:** Como usuario, quiero agregar un nuevo gasto con monto, categoría, fecha, descripción y método de pago para mantener registros detallados
- **HU-6:** Como usuario, quiero editar un gasto existente para corregir errores o actualizar información
- **HU-7:** Como usuario, quiero eliminar un gasto para remover entradas incorrectas o duplicadas
- **HU-8:** Como usuario, quiero ver todos mis gastos en una lista para poder ver mi historial de gastos
- **HU-9:** Como usuario, quiero crear categorías de gastos personalizadas además de las predefinidas para organizar los gastos según mis necesidades

### Reportes y Análisis
- **HU-10:** Como usuario, quiero ver un reporte mensual mostrando el total gastado y desglose por categoría con gráficos para entender mis patrones de gasto
- **HU-11:** Como usuario, quiero comparar gastos entre diferentes meses para rastrear tendencias a lo largo del tiempo
- **HU-12:** Como usuario, quiero filtrar gastos por rango de fechas personalizado para analizar períodos específicos
- **HU-13:** Como usuario, quiero filtrar gastos por monto (mayor/menor que un valor) para identificar gastos grandes o pequeños
- **HU-14:** Como usuario, quiero filtrar gastos por mes y categoría simultáneamente para realizar análisis detallados
- **HU-15:** Como usuario, quiero exportar mis datos de gastos en múltiples formatos (CSV, PDF) para usarlos en otras herramientas o para mantener registros

## Requerimientos Funcionales

### 1. Autenticación y Gestión de Usuarios

**RF-1.1:** El sistema debe permitir a los nuevos usuarios registrarse con la siguiente información:
- Email (único, formato validado)
- Contraseña (mínimo 8 caracteres, debe incluir mayúscula, minúscula, número y carácter especial)
- Nombre completo
- Opcional: Número de teléfono, moneda preferida, zona horaria

**RF-1.2:** El sistema debe enviar un email de verificación al registrarse con un token único válido por 24 horas

**RF-1.3:** El sistema debe validar las direcciones de email antes de permitir acceso completo a la aplicación

**RF-1.4:** El sistema debe implementar autenticación basada en JWT con access tokens (15 min de expiración) y refresh tokens (7 días de expiración)

**RF-1.5:** El sistema debe proporcionar una funcionalidad de "olvidé mi contraseña" que envíe un enlace de restablecimiento vía email

**RF-1.6:** El sistema debe permitir a los usuarios actualizar su información de perfil (excepto email)

**RF-1.7:** El sistema debe hashear todas las contraseñas usando bcrypt antes de almacenarlas

### 2. Gestión de Gastos

**RF-2.1:** El sistema debe permitir a los usuarios crear gastos con los siguientes campos:
- Monto (decimal, requerido)
- Categoría (requerida)
- Fecha (requerida, por defecto fecha actual)
- Descripción (opcional, máximo 500 caracteres)
- Método de pago (requerido: Cash, Credit Card, Debit Card, Bank Transfer, Other)

**RF-2.2:** El sistema debe proporcionar las siguientes categorías predefinidas:
- Comida y Restaurantes
- Transporte
- Compras
- Entretenimiento
- Facturas y Servicios
- Salud
- Educación
- Viajes
- Cuidado Personal
- Vivienda
- Otros

**RF-2.3:** El sistema debe permitir a los usuarios crear categorías personalizadas con un nombre y opcionalmente color/ícono

**RF-2.4:** El sistema debe permitir a los usuarios editar cualquier campo de sus propios gastos

**RF-2.5:** El sistema debe permitir a los usuarios eliminar sus propios gastos con capacidad de soft-delete (para propósitos de auditoría)

**RF-2.6:** El sistema debe garantizar que los usuarios solo puedan ver, editar o eliminar sus propios gastos

**RF-2.7:** El sistema debe soportar paginación al listar gastos (por defecto 50 por página, configurable)

**RF-2.8:** El sistema debe validar que los montos de gastos sean números positivos

**RF-2.9:** El sistema debe almacenar timestamps de creación y última modificación de los gastos

### 3. Reportes y Análisis

**RF-3.1:** El sistema debe proporcionar un reporte de resumen mensual conteniendo:
- Total de gastos del mes
- Desglose por categoría (monto y porcentaje)
- Número de transacciones
- Monto promedio de gasto
- Datos para visualización (gráficos)

**RF-3.2:** El sistema debe proporcionar un reporte de comparación entre dos o más meses mostrando:
- Gasto total por mes
- Comparación por categoría
- Cambio porcentual entre períodos
- Indicadores de tendencia (incremento/decremento)

**RF-3.3:** El sistema debe permitir filtrar gastos por:
- Rango de fechas (fechas de inicio y fin personalizadas)
- Mes y año
- Categoría (única o múltiple)
- Método de pago
- Rango de monto (mínimo y/o máximo)
- Cualquier combinación de los filtros anteriores

**RF-3.4:** El sistema debe generar datos adecuados para los siguientes tipos de gráficos:
- Gráfico de pastel (gastos por categoría)
- Gráfico de barras (comparación mensual)
- Gráfico de líneas (tendencias de gasto a lo largo del tiempo)

**RF-3.5:** El sistema debe permitir a los usuarios exportar datos de gastos en formato CSV con todos los campos de gasto

**RF-3.6:** El sistema debe permitir a los usuarios exportar reportes mensuales/filtrados como PDF con gráficos y resúmenes

**RF-3.7:** El sistema debe calcular y mostrar estadísticas incluyendo:
- Total gastado (todo el tiempo, anual, mensual)
- Categoría más costosa
- Gasto diario promedio
- Mayor gasto individual

### 4. API y Documentación

**RF-4.1:** El sistema debe exponer una API RESTful siguiendo la especificación OpenAPI 3.0

**RF-4.2:** El sistema debe proporcionar documentación interactiva de la API vía Swagger UI en `/docs`

**RF-4.3:** El sistema debe implementar códigos de estado HTTP apropiados y respuestas de error

**RF-4.4:** El sistema debe validar todos los datos de entrada con mensajes de error claros

**RF-4.5:** El sistema debe implementar rate limiting para prevenir abuso (100 solicitudes por minuto por usuario)

**RF-4.6:** El sistema debe soportar CORS para integración con el frontend

### 5. Frontend

**RF-5.1:** El sistema debe proporcionar una interfaz web responsive que funcione en dispositivos desktop y móviles

**RF-5.2:** El frontend debe incluir las siguientes páginas:
- Login/Register
- Dashboard (resumen de gastos recientes y estadísticas rápidas)
- Lista de gastos (con filtros y búsqueda)
- Formulario para agregar/editar gasto
- Página de reportes (mensual, comparación, filtros personalizados)
- Gestión de categorías
- Perfil de usuario/configuración

**RF-5.3:** El frontend debe mostrar gráficos y visualizaciones para los reportes

**RF-5.4:** El frontend debe proporcionar validación de formularios en tiempo real

**RF-5.5:** El frontend debe manejar el estado de autenticación y redirigir usuarios no autorizados al login

### 6. Pruebas

**RF-6.1:** El sistema debe tener pruebas unitarias cubriendo al menos el 80% del código backend

**RF-6.2:** El sistema debe tener pruebas de integración para todos los endpoints de la API

**RF-6.3:** El sistema debe tener pruebas para los flujos de autenticación

**RF-6.4:** El sistema debe tener pruebas para validación de datos y manejo de errores

**RF-6.5:** Todas las pruebas deben ser ejecutables vía pytest con un solo comando

### 7. Despliegue e Infraestructura

**RF-7.1:** El sistema debe estar completamente contenedorizado usando Docker

**RF-7.2:** El sistema debe proporcionar un docker-compose.yml que incluya:
- Aplicación FastAPI
- Base de datos PostgreSQL
- Redis (para caché y gestión de sesiones)
- Nginx (para servir frontend y reverse proxy)

**RF-7.3:** El sistema debe usar variables de entorno para toda la configuración (sin secretos hardcodeados)

**RF-7.4:** El sistema debe incluir scripts de migración de base de datos usando Alembic

**RF-7.5:** El sistema debe ser desplegable con un solo comando `docker-compose up`

## No Objetivos (Fuera del Alcance)

1. **Soporte multi-moneda:** La versión inicial soportará una sola moneda por usuario (configurable en el perfil)
2. **Seguimiento de presupuestos y alertas:** Esto se considerará para versiones futuras
3. **Gastos recurrentes:** No se incluye la creación automática de gastos recurrentes
4. **Compartir o dividir gastos:** Esta es una aplicación de usuario único
5. **Apps móviles nativas:** Solo interfaz web responsive, no apps iOS/Android
6. **Integración con cuentas bancarias:** No hay importación automática desde bancos
7. **Escaneo de recibos/OCR:** Solo entrada manual
8. **Soporte multi-idioma:** Solo inglés inicialmente
9. **Características sociales:** No hay características de compartir o colaboración
10. **Análisis avanzado:** No se incluyen predicciones de machine learning o detección de anomalías

## Consideraciones de Diseño

### Requerimientos UI/UX
- Interfaz limpia y moderna con navegación intuitiva
- Categorías codificadas por color para identificación visual
- Diseño responsive usando un framework como Bootstrap, Tailwind CSS o Material-UI
- Retroalimentación visual clara para todas las acciones (estados de carga, mensajes de éxito/error)
- Diseño accesible siguiendo las guías WCAG 2.1 cuando sea práctico

### Esquema de Colores
- Usar colores calmados y profesionales (azules, verdes para acciones positivas)
- Rojo para acciones de eliminar y advertencias
- Verde para tendencias positivas, rojo para indicadores de sobregasto

### Sugerencias de Tecnología Frontend
- React, Vue.js o JavaScript vanilla con una biblioteca de componentes
- Chart.js o Recharts para visualización de datos
- Axios para llamadas a la API
- Local storage para gestión de tokens JWT

## Consideraciones Técnicas

### Arquitectura Backend
- **Framework:** FastAPI (última versión estable)
- **ORM:** SQLAlchemy 2.0 con soporte async
- **Base de datos:** PostgreSQL 14+ (para producción), SQLite para pruebas
- **Autenticación:** JWT tokens usando python-jose
- **Hash de Contraseñas:** bcrypt via passlib
- **Email:** Soporte SMTP con envío asíncrono de emails (aiosmtplib)
- **Validación:** Modelos Pydantic v2
- **Pruebas:** pytest con pytest-asyncio, pytest-cov para cobertura

### Diseño del Esquema de Base de Datos
Tablas principales:
1. **users:** id, email, hashed_password, full_name, phone, currency, timezone, is_verified, created_at, updated_at
2. **expenses:** id, user_id (FK), amount, category_id (FK), date, description, payment_method, created_at, updated_at, deleted_at
3. **categories:** id, name, user_id (FK, nullable para categorías del sistema), color, icon, is_system
4. **password_reset_tokens:** id, user_id (FK), token, expires_at, used_at
5. **email_verification_tokens:** id, user_id (FK), token, expires_at, verified_at

### Estructura del Proyecto
```
expense-tracker/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── endpoints/
│   │   │   └── dependencies.py
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   ├── security.py
│   │   │   └── database.py
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── crud/
│   │   ├── services/
│   │   └── main.py
│   ├── tests/
│   ├── alembic/
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   ├── utils/
│   │   └── App.js
│   ├── public/
│   ├── package.json
│   └── Dockerfile
├── docker-compose.yml
├── .env.example
└── README.md
```

### Configuración de Docker
**Recomendación para Docker:** Usar **Docker Compose completo** con todos los servicios:
- **Servicio Backend:** Aplicación FastAPI con auto-reload en desarrollo
- **Servicio de Base de datos:** PostgreSQL con volumen persistente
- **Servicio Redis:** Para caché, rate limiting y almacenamiento de sesiones
- **Servicio Frontend:** Servidor de desarrollo (o Nginx para build de producción)
- **Servicio Nginx (opcional):** Reverse proxy para despliegue en producción

Esta configuración proporciona un entorno completo similar a producción que es fácil de desarrollar y puede ser desplegado en cualquier lugar.

### Consideraciones de Seguridad
- Todas las contraseñas deben ser hasheadas antes del almacenamiento
- Los tokens JWT deben ser validados en cada endpoint protegido
- Prevención de inyección SQL a través del ORM (sin queries crudas)
- Validación de entrada en todos los endpoints
- Rate limiting para prevenir ataques de fuerza bruta
- HTTPS requerido en producción (forzar vía Nginx)
- Headers seguros (CORS, CSP, etc.)

### Consideraciones de Rendimiento
- Índices de base de datos en campos consultados frecuentemente (user_id, date, category_id)
- Caché de listas de categorías y resúmenes mensuales en Redis
- Paginación para todos los endpoints de listado
- Async/await para todas las operaciones de I/O
- Connection pooling para la base de datos

## Métricas de Éxito

1. **Funcionalidad:** Todos los requerimientos funcionales implementados y probados
2. **Cobertura de Pruebas:** Mínimo 80% de cobertura de código en backend
3. **Rendimiento:** Tiempo de respuesta de API < 200ms para el 95% de las solicitudes
4. **Confiabilidad:** Cero excepciones no manejadas en código de producción
5. **Documentación:** Documentación completa de API y README con instrucciones de configuración
6. **Despliegue:** Despliegue exitoso con docker-compose en menos de 5 minutos
7. **Calidad de Código:** Código limpio siguiendo PEP 8 para Python, sin errores de linter
8. **Experiencia de Usuario:** UI intuitiva con no más de 3 clics para completar tareas comunes

## Preguntas Abiertas

1. **Servicio de Email:** ¿Qué proveedor de email se debe usar para enviar emails de verificación y restablecimiento? (SendGrid, AWS SES, Gmail SMTP, Mailgun)
2. **Hosting:** ¿Dónde se desplegará esto? (Solo desarrollo local, o despliegue real en AWS/GCP/Heroku/DigitalOcean?)
3. **Estrategia de Backup:** ¿Deberíamos implementar backups automáticos de base de datos?
4. **Logging:** ¿Qué nivel de logging y monitoreo se necesita? (¿Deberíamos integrar con servicios como Sentry?)
5. **Límites de Exportación:** ¿Debe haber límites en tamaños de archivo de exportación o rangos de fechas?
6. **Retención de Datos:** ¿Los gastos eliminados deben ser removidos permanentemente después de cierto período?
7. **Gestión de Sesiones:** ¿Los usuarios deberían poder ver sesiones activas y revocarlas?

---

**Versión del Documento:** 1.0  
**Última Actualización:** 6 de Octubre, 2025  
**Estado:** Listo para Implementación
