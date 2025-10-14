# 🚀 Deployment Guide

Guía completa para desplegar el Expense Tracker en diferentes entornos.

## 📋 Tabla de Contenidos

- [Preparación](#-preparación)
- [Docker Compose (Recomendado)](#-docker-compose-recomendado)
- [Cloud Platforms](#-cloud-platforms)
- [VPS/Dedicated Server](#-vpsdedicated-server)
- [Kubernetes](#-kubernetes)
- [Monitoring](#-monitoring)
- [Troubleshooting](#-troubleshooting)

---

## 🛠️ Preparación

### Requisitos del Sistema

**Mínimo:**
- CPU: 2 cores
- RAM: 4GB
- Storage: 20GB SSD
- OS: Linux (Ubuntu 20.04+), macOS, Windows

**Recomendado:**
- CPU: 4+ cores
- RAM: 8GB+
- Storage: 50GB+ SSD
- OS: Ubuntu 22.04 LTS

### Software Requerido

```bash
# Docker & Docker Compose
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER

# Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Git
sudo apt update && sudo apt install git
```

### Variables de Entorno de Producción

```bash
# Copiar template
cp env.example .env.prod

# Editar con valores de producción
nano .env.prod
```

**Variables críticas para producción:**

```env
# Application
ENVIRONMENT=production
DEBUG=false
SECRET_KEY=your-super-secure-secret-key-here

# Database (usar servicio externo en producción)
DATABASE_URL=postgresql+asyncpg://user:password@your-db-host:5432/expense_tracker

# Redis (usar servicio externo en producción)
REDIS_URL=redis://your-redis-host:6379/0
REDIS_PASSWORD=your-redis-password

# SMTP (configurar servicio real)
SMTP_ENABLED=true
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password

# Security
CORS_ORIGINS=["https://yourdomain.com"]
TRUSTED_HOSTS=["yourdomain.com", "www.yourdomain.com"]

# Frontend
VITE_API_BASE_URL=https://api.yourdomain.com/api/v1
```

---

## 🐳 Docker Compose (Recomendado)

### Desarrollo Local

```bash
# Clonar repositorio
git clone https://github.com/tu-usuario/expense-tracker.git
cd expense-tracker

# Configurar entorno
cp env.example .env
# Editar .env con tus configuraciones

# Iniciar servicios
docker-compose up -d

# Verificar estado
docker-compose ps
docker-compose logs -f
```

### Producción con Docker Compose

```bash
# 1. Preparar archivo de producción
cp env.example .env.prod
# Editar .env.prod con valores de producción

# 2. Build imágenes de producción
docker-compose -f docker-compose.prod.yml build

# 3. Iniciar servicios
docker-compose -f docker-compose.prod.yml up -d

# 4. Verificar deployment
docker-compose -f docker-compose.prod.yml ps
curl http://localhost/health
```

### Configuración de Producción

**docker-compose.prod.yml optimizado:**

```yaml
version: '3.8'

services:
  db:
    image: postgres:15-alpine
    environment:
      POSTGRES_DB: expense_tracker
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    restart: always
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 30s
      timeout: 10s
      retries: 3

  redis:
    image: redis:7-alpine
    command: redis-server --requirepass ${REDIS_PASSWORD}
    volumes:
      - redis_data:/data
    restart: always
    healthcheck:
      test: ["CMD", "redis-cli", "--raw", "incr", "ping"]
      interval: 30s
      timeout: 10s
      retries: 3

  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    environment:
      - DATABASE_URL=postgresql+asyncpg://postgres:${DB_PASSWORD}@db:5432/expense_tracker
      - REDIS_URL=redis://:${REDIS_PASSWORD}@redis:6379/0
      - SECRET_KEY=${SECRET_KEY}
      - ENVIRONMENT=production
      - DEBUG=false
    depends_on:
      db:
        condition: service_healthy
      redis:
        condition: service_healthy
    restart: always
    deploy:
      replicas: 2
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3

  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile.prod
    depends_on:
      - backend
    restart: always
    healthcheck:
      test: ["CMD", "wget", "--quiet", "--tries=1", "--spider", "http://localhost/health"]
      interval: 30s
      timeout: 10s
      retries: 3

  nginx:
    image: nginx:1.25-alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx/nginx.conf:/etc/nginx/nginx.conf
      - ./nginx/ssl:/etc/nginx/ssl
      - frontend_dist:/usr/share/nginx/html
    depends_on:
      - frontend
      - backend
    restart: always

volumes:
  postgres_data:
  redis_data:
  frontend_dist:
```

---

## ☁️ Cloud Platforms

### Railway

```bash
# 1. Instalar Railway CLI
npm install -g @railway/cli

# 2. Login
railway login

# 3. Inicializar proyecto
railway init

# 4. Configurar variables
railway variables set SECRET_KEY=your-secret-key
railway variables set DATABASE_URL=postgresql://...
railway variables set REDIS_URL=redis://...

# 5. Deploy
railway up
```

**railway.json:**
```json
{
  "build": {
    "builder": "DOCKERFILE",
    "dockerfilePath": "Dockerfile"
  },
  "deploy": {
    "startCommand": "uvicorn app.main:app --host 0.0.0.0 --port $PORT",
    "healthcheckPath": "/health",
    "healthcheckTimeout": 100,
    "restartPolicyType": "ON_FAILURE"
  }
}
```

### Render

**render.yaml:**
```yaml
services:
  - type: web
    name: expense-tracker-backend
    env: docker
    dockerfilePath: ./backend/Dockerfile
    plan: starter
    envVars:
      - key: SECRET_KEY
        sync: false
      - key: DATABASE_URL
        fromDatabase:
          name: expense-tracker-db
          property: connectionString
    healthCheckPath: /health

  - type: web
    name: expense-tracker-frontend
    env: docker
    dockerfilePath: ./frontend/Dockerfile.prod
    plan: starter
    envVars:
      - key: VITE_API_BASE_URL
        value: https://expense-tracker-backend.onrender.com/api/v1

databases:
  - name: expense-tracker-db
    plan: starter
```

### Heroku

**Procfile:**
```
web: uvicorn app.main:app --host 0.0.0.0 --port $PORT
worker: python -m app.workers.email_worker
```

**heroku.yml:**
```yaml
build:
  docker:
    web: backend/Dockerfile
    worker: backend/Dockerfile.worker
run:
  web: uvicorn app.main:app --host 0.0.0.0 --port $PORT
  worker: python -m app.workers.email_worker
```

```bash
# Deploy
heroku container:push web worker
heroku container:release web worker
```

---

## 🖥️ VPS/Dedicated Server

### Ubuntu 22.04 Setup

```bash
# 1. Actualizar sistema
sudo apt update && sudo apt upgrade -y

# 2. Instalar Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER

# 3. Instalar Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# 4. Configurar firewall
sudo ufw allow 22
sudo ufw allow 80
sudo ufw allow 443
sudo ufw enable

# 5. Clonar aplicación
git clone https://github.com/tu-usuario/expense-tracker.git
cd expense-tracker

# 6. Configurar entorno
cp env.example .env.prod
nano .env.prod

# 7. Deploy
docker-compose -f docker-compose.prod.yml up -d
```

### Nginx Reverse Proxy

**nginx.conf:**
```nginx
events {
    worker_connections 1024;
}

http {
    upstream backend {
        server backend:8000;
    }

    upstream frontend {
        server frontend:80;
    }

    server {
        listen 80;
        server_name yourdomain.com www.yourdomain.com;

        # Redirect HTTP to HTTPS
        return 301 https://$server_name$request_uri;
    }

    server {
        listen 443 ssl http2;
        server_name yourdomain.com www.yourdomain.com;

        # SSL Configuration
        ssl_certificate /etc/nginx/ssl/cert.pem;
        ssl_certificate_key /etc/nginx/ssl/key.pem;
        ssl_protocols TLSv1.2 TLSv1.3;
        ssl_ciphers ECDHE-RSA-AES256-GCM-SHA512:DHE-RSA-AES256-GCM-SHA512;
        ssl_prefer_server_ciphers off;

        # Security headers
        add_header X-Frame-Options DENY;
        add_header X-Content-Type-Options nosniff;
        add_header X-XSS-Protection "1; mode=block";
        add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;

        # API routes
        location /api/ {
            proxy_pass http://backend;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }

        # Frontend routes
        location / {
            proxy_pass http://frontend;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }

        # Health check
        location /health {
            proxy_pass http://backend/health;
        }
    }
}
```

### SSL con Let's Encrypt

```bash
# Instalar Certbot
sudo apt install certbot python3-certbot-nginx

# Obtener certificado
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com

# Auto-renewal
sudo crontab -e
# Agregar: 0 12 * * * /usr/bin/certbot renew --quiet
```

---

## ☸️ Kubernetes

### Namespace y ConfigMap

**k8s/namespace.yaml:**
```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: expense-tracker
```

**k8s/configmap.yaml:**
```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: expense-tracker-config
  namespace: expense-tracker
data:
  ENVIRONMENT: "production"
  DEBUG: "false"
  JWT_ALGORITHM: "HS256"
  JWT_ACCESS_TOKEN_EXPIRE_MINUTES: "30"
```

### Secrets

**k8s/secrets.yaml:**
```yaml
apiVersion: v1
kind: Secret
metadata:
  name: expense-tracker-secrets
  namespace: expense-tracker
type: Opaque
data:
  SECRET_KEY: <base64-encoded-secret>
  DATABASE_URL: <base64-encoded-db-url>
  REDIS_URL: <base64-encoded-redis-url>
  SMTP_PASSWORD: <base64-encoded-smtp-password>
```

### Database (PostgreSQL)

**k8s/postgres.yaml:**
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: postgres
  namespace: expense-tracker
spec:
  replicas: 1
  selector:
    matchLabels:
      app: postgres
  template:
    metadata:
      labels:
        app: postgres
    spec:
      containers:
      - name: postgres
        image: postgres:15-alpine
        env:
        - name: POSTGRES_DB
          value: expense_tracker
        - name: POSTGRES_USER
          value: postgres
        - name: POSTGRES_PASSWORD
          valueFrom:
            secretKeyRef:
              name: expense-tracker-secrets
              key: DB_PASSWORD
        ports:
        - containerPort: 5432
        volumeMounts:
        - name: postgres-storage
          mountPath: /var/lib/postgresql/data
      volumes:
      - name: postgres-storage
        persistentVolumeClaim:
          claimName: postgres-pvc
---
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: postgres-pvc
  namespace: expense-tracker
spec:
  accessModes:
    - ReadWriteOnce
  resources:
    requests:
      storage: 10Gi
---
apiVersion: v1
kind: Service
metadata:
  name: postgres-service
  namespace: expense-tracker
spec:
  selector:
    app: postgres
  ports:
  - port: 5432
    targetPort: 5432
```

### Backend Deployment

**k8s/backend.yaml:**
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: backend
  namespace: expense-tracker
spec:
  replicas: 3
  selector:
    matchLabels:
      app: backend
  template:
    metadata:
      labels:
        app: backend
    spec:
      containers:
      - name: backend
        image: expense-tracker-backend:latest
        ports:
        - containerPort: 8000
        envFrom:
        - configMapRef:
            name: expense-tracker-config
        - secretRef:
            name: expense-tracker-secrets
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 5
---
apiVersion: v1
kind: Service
metadata:
  name: backend-service
  namespace: expense-tracker
spec:
  selector:
    app: backend
  ports:
  - port: 8000
    targetPort: 8000
```

### Frontend Deployment

**k8s/frontend.yaml:**
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: frontend
  namespace: expense-tracker
spec:
  replicas: 2
  selector:
    matchLabels:
      app: frontend
  template:
    metadata:
      labels:
        app: frontend
    spec:
      containers:
      - name: frontend
        image: expense-tracker-frontend:latest
        ports:
        - containerPort: 80
        env:
        - name: VITE_API_BASE_URL
          value: "https://api.yourdomain.com/api/v1"
---
apiVersion: v1
kind: Service
metadata:
  name: frontend-service
  namespace: expense-tracker
spec:
  selector:
    app: frontend
  ports:
  - port: 80
    targetPort: 80
```

### Ingress

**k8s/ingress.yaml:**
```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: expense-tracker-ingress
  namespace: expense-tracker
  annotations:
    kubernetes.io/ingress.class: nginx
    cert-manager.io/cluster-issuer: letsencrypt-prod
    nginx.ingress.kubernetes.io/ssl-redirect: "true"
spec:
  tls:
  - hosts:
    - yourdomain.com
    - www.yourdomain.com
    secretName: expense-tracker-tls
  rules:
  - host: yourdomain.com
    http:
      paths:
      - path: /api
        pathType: Prefix
        backend:
          service:
            name: backend-service
            port:
              number: 8000
      - path: /
        pathType: Prefix
        backend:
          service:
            name: frontend-service
            port:
              number: 80
```

### Deploy Commands

```bash
# Aplicar todas las configuraciones
kubectl apply -f k8s/

# Verificar deployment
kubectl get pods -n expense-tracker
kubectl get services -n expense-tracker
kubectl get ingress -n expense-tracker

# Ver logs
kubectl logs -f deployment/backend -n expense-tracker
```

---

## 📊 Monitoring

### Health Checks

```python
# backend/app/main.py
@app.get("/health")
async def health_check():
    checks = {
        "database": await check_database(),
        "redis": await check_redis(),
        "timestamp": datetime.utcnow().isoformat()
    }
    
    overall_status = "healthy" if all(
        status == "healthy" for status in checks.values() 
        if isinstance(status, str)
    ) else "unhealthy"
    
    return {
        "status": overall_status,
        "checks": checks
    }
```

### Logging

```python
# Structured logging
import structlog

logger = structlog.get_logger()

# Request logging middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    
    logger.info(
        "request_completed",
        method=request.method,
        url=str(request.url),
        status_code=response.status_code,
        process_time=process_time,
        user_agent=request.headers.get("user-agent"),
        client_ip=request.client.host
    )
    
    return response
```

### Prometheus Metrics

```python
# metrics.py
from prometheus_client import Counter, Histogram, generate_latest

REQUEST_COUNT = Counter('http_requests_total', 'Total HTTP requests', ['method', 'endpoint', 'status'])
REQUEST_DURATION = Histogram('http_request_duration_seconds', 'HTTP request duration')

@app.get("/metrics")
async def metrics():
    return Response(generate_latest(), media_type="text/plain")
```

---

## 🔧 Troubleshooting

### Problemas Comunes

#### 1. Database Connection Issues

```bash
# Verificar conexión
docker-compose exec backend python -c "
import asyncio
from app.core.database import engine
async def test():
    async with engine.begin() as conn:
        result = await conn.execute(text('SELECT 1'))
        print('DB OK:', result.scalar())
asyncio.run(test())
"

# Verificar logs
docker-compose logs db
```

#### 2. Redis Connection Issues

```bash
# Verificar Redis
docker-compose exec redis redis-cli ping

# Verificar desde backend
docker-compose exec backend python -c "
import asyncio
from app.core.redis import redis
async def test():
    result = await redis.ping()
    print('Redis OK:', result)
asyncio.run(test())
"
```

#### 3. Frontend Build Issues

```bash
# Rebuild frontend
docker-compose build --no-cache frontend

# Verificar variables de entorno
docker-compose exec frontend env | grep VITE
```

#### 4. SSL Certificate Issues

```bash
# Verificar certificado
openssl x509 -in /etc/nginx/ssl/cert.pem -text -noout

# Renovar certificado
sudo certbot renew --dry-run
```

### Performance Issues

#### 1. Slow Database Queries

```sql
-- Verificar queries lentas
SELECT query, mean_time, calls 
FROM pg_stat_statements 
ORDER BY mean_time DESC 
LIMIT 10;

-- Verificar índices
SELECT schemaname, tablename, indexname, indexdef 
FROM pg_indexes 
WHERE tablename = 'expenses';
```

#### 2. High Memory Usage

```bash
# Verificar uso de memoria
docker stats

# Verificar logs de memoria
docker-compose logs backend | grep -i memory
```

### Backup & Recovery

#### Database Backup

```bash
# Backup
docker-compose exec db pg_dump -U postgres expense_tracker > backup_$(date +%Y%m%d).sql

# Restore
docker-compose exec -T db psql -U postgres expense_tracker < backup_20241014.sql
```

#### Application Backup

```bash
# Backup volumes
docker run --rm -v expense-tracker_postgres_data:/data -v $(pwd):/backup alpine tar czf /backup/postgres_backup.tar.gz -C /data .
docker run --rm -v expense-tracker_redis_data:/data -v $(pwd):/backup alpine tar czf /backup/redis_backup.tar.gz -C /data .
```

---

## 🚀 Deployment Checklist

### Pre-deployment

- [ ] Variables de entorno configuradas
- [ ] SECRET_KEY generado y seguro
- [ ] Base de datos externa configurada
- [ ] Redis externo configurado
- [ ] SMTP configurado
- [ ] Dominio configurado
- [ ] SSL certificado obtenido
- [ ] Tests pasando
- [ ] Documentación actualizada

### Post-deployment

- [ ] Health checks funcionando
- [ ] SSL certificado válido
- [ ] Base de datos conectada
- [ ] Redis conectado
- [ ] Frontend cargando
- [ ] API respondiendo
- [ ] Logs sin errores críticos
- [ ] Performance aceptable
- [ ] Backup configurado
- [ ] Monitoring configurado

---

Esta guía cubre los escenarios de deployment más comunes. Para casos específicos, consulta la documentación de la plataforma elegida o abre un issue en el repositorio.

