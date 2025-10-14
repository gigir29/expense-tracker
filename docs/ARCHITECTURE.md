# 🏗️ Arquitectura del Proyecto

Documentación técnica detallada de la arquitectura del Expense Tracker.

## 📋 Tabla de Contenidos

- [Visión General](#-visión-general)
- [Arquitectura de Alto Nivel](#-arquitectura-de-alto-nivel)
- [Backend Architecture](#-backend-architecture)
- [Frontend Architecture](#-frontend-architecture)
- [Base de Datos](#-base-de-datos)
- [Seguridad](#-seguridad)
- [Performance](#-performance)
- [Escalabilidad](#-escalabilidad)

---

## 🎯 Visión General

El Expense Tracker sigue una arquitectura **full-stack moderna** con separación clara de responsabilidades:

- **Frontend:** SPA React con TypeScript
- **Backend:** API REST con FastAPI
- **Base de Datos:** PostgreSQL con SQLAlchemy ORM
- **Cache:** Redis para performance
- **Infraestructura:** Docker para containerización

### Principios Arquitectónicos

1. **Separation of Concerns** - Cada capa tiene responsabilidades específicas
2. **API-First** - Backend como servicio independiente
3. **Stateless** - Backend no mantiene estado de sesión
4. **Async-First** - Operaciones asíncronas para mejor performance
5. **Security by Design** - Seguridad integrada desde el diseño
6. **Testability** - Arquitectura que facilita testing

---

## 🏛️ Arquitectura de Alto Nivel

```
┌─────────────────────────────────────────────────────────────────┐
│                        CLIENT LAYER                             │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐ │
│  │   Web Browser   │  │   Mobile App    │  │   API Client    │ │
│  │   (React SPA)   │  │  (Future)       │  │   (Postman)     │ │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
                              │ HTTPS/REST API
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                      PRESENTATION LAYER                        │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │                FastAPI Application                      │   │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐     │   │
│  │  │ Middleware  │  │   Routes    │  │   Docs      │     │   │
│  │  │ - CORS      │  │ - Auth      │  │ - Swagger   │     │   │
│  │  │ - Rate Limit│  │ - Expenses  │  │ - ReDoc     │     │   │
│  │  │ - Logging   │  │ - Reports   │  │ - Health    │     │   │
│  │  └─────────────┘  └─────────────┘  └─────────────┘     │   │
│  └─────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                              │
┌─────────────────────────────────────────────────────────────────┐
│                      BUSINESS LOGIC LAYER                      │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐ │
│  │   Services      │  │   CRUD Ops      │  │   Validators    │ │
│  │ - Email         │  │ - Users         │  │ - Pydantic      │ │
│  │ - Reports       │  │ - Expenses      │  │ - Business      │ │
│  │ - Auth          │  │ - Categories    │  │   Rules         │ │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
                              │
┌─────────────────────────────────────────────────────────────────┐
│                       DATA ACCESS LAYER                        │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐ │
│  │   SQLAlchemy    │  │     Redis        │  │   File System   │ │
│  │   ORM Models    │  │   Cache/Session  │  │   Static Files  │ │
│  │   Migrations    │  │   Rate Limiting  │  │   Logs          │ │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
                              │
┌─────────────────────────────────────────────────────────────────┐
│                        INFRASTRUCTURE                          │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐ │
│  │   PostgreSQL    │  │      Redis       │  │     Docker      │ │
│  │   Database      │  │     Cache        │  │   Containers    │ │
│  │   Persistence   │  │   Sessions       │  │   Orchestration │ │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🔧 Backend Architecture

### FastAPI Application Structure

```
backend/app/
├── main.py                    # Application entry point
├── api/
│   ├── router.py             # Main API router
│   ├── dependencies.py       # Shared dependencies
│   └── endpoints/            # Route handlers
│       ├── auth.py           # Authentication endpoints
│       ├── expenses.py       # Expense management
│       ├── categories.py    # Category management
│       ├── reports.py       # Analytics & reporting
│       └── exports.py       # Data export
├── core/
│   ├── config.py            # Configuration management
│   ├── database.py          # Database connection
│   ├── security.py          # JWT & password handling
│   └── redis.py             # Redis client
├── models/                  # SQLAlchemy ORM models
├── schemas/                 # Pydantic validation schemas
├── crud/                    # Database operations
├── services/                # Business logic services
└── middleware/              # Custom middleware
```

### Request Flow

```
1. HTTP Request → FastAPI Router
2. Middleware (CORS, Rate Limiting, Logging)
3. Dependency Injection (Auth, DB Session)
4. Route Handler (Endpoint)
5. Business Logic (Service/CRUD)
6. Data Access (SQLAlchemy/Redis)
7. Response Serialization (Pydantic)
8. HTTP Response
```

### Key Components

#### 1. Configuration Management (`core/config.py`)

```python
class Settings(BaseSettings):
    # Application
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    SECRET_KEY: str
    
    # Database
    DATABASE_URL: str
    
    # Redis
    REDIS_URL: str
    
    # JWT
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # SMTP
    SMTP_ENABLED: bool = False
    SMTP_HOST: str
    SMTP_USER: str
    SMTP_PASSWORD: str
    
    class Config:
        env_file = ".env"
```

#### 2. Database Layer (`core/database.py`)

```python
# Async SQLAlchemy setup
engine = create_async_engine(DATABASE_URL)
async_session = sessionmaker(engine, class_=AsyncSession)

# Dependency for getting DB session
async def get_db() -> AsyncSession:
    async with async_session() as session:
        try:
            yield session
        finally:
            await session.close()
```

#### 3. Authentication (`core/security.py`)

```python
# JWT token management
def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

# Password hashing
def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

# Password verification
def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))
```

#### 4. CRUD Operations Pattern

```python
class CRUDBase(Generic[ModelType, CreateSchemaType, UpdateSchemaType]):
    def __init__(self, model: Type[ModelType]):
        self.model = model
    
    async def get(self, db: AsyncSession, id: Any) -> Optional[ModelType]:
        result = await db.execute(select(self.model).where(self.model.id == id))
        return result.scalar_one_or_none()
    
    async def create(self, db: AsyncSession, *, obj_in: CreateSchemaType) -> ModelType:
        obj_data = obj_in.dict()
        db_obj = self.model(**obj_data)
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj
    
    async def update(
        self, 
        db: AsyncSession, 
        *, 
        db_obj: ModelType, 
        obj_in: Union[UpdateSchemaType, Dict[str, Any]]
    ) -> ModelType:
        obj_data = db_obj.dict()
        if isinstance(obj_in, dict):
            update_data = obj_in
        else:
            update_data = obj_in.dict(exclude_unset=True)
        
        for field in obj_data:
            if field in update_data:
                setattr(db_obj, field, update_data[field])
        
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj
```

---

## 🎨 Frontend Architecture

### React Application Structure

```
frontend/src/
├── main.tsx                 # Application entry point
├── App.tsx                  # Root component
├── components/              # Reusable UI components
│   ├── AppLayout.tsx        # Main layout wrapper
│   ├── ProtectedRoute.tsx   # Route protection
│   ├── Button.tsx           # Button component
│   ├── Input.tsx            # Input component
│   ├── Modal.tsx            # Modal component
│   ├── StatsCard.tsx        # Statistics card
│   ├── ExpenseTable.tsx     # Expense table
│   ├── ExpenseForm.tsx      # Expense form
│   ├── CategoryPieChart.tsx # Chart components
│   └── ...
├── pages/                   # Page components
│   ├── Login.tsx            # Login page
│   ├── Register.tsx         # Registration page
│   ├── Dashboard.tsx        # Dashboard page
│   ├── Expenses.tsx         # Expenses management
│   ├── Categories.tsx      # Categories management
│   ├── Reports.tsx          # Reports page
│   └── Profile.tsx          # User profile
├── services/                # API services
│   ├── api.ts               # Axios instance & interceptors
│   ├── auth.ts              # Authentication API
│   ├── expenses.ts          # Expenses API
│   ├── categories.ts        # Categories API
│   └── reports.ts           # Reports API
├── context/                 # React Context providers
│   ├── AuthContext.tsx      # Authentication state
│   └── NotificationContext.tsx # Notifications
└── utils/                   # Utility functions
    └── formatters.ts        # Data formatting helpers
```

### State Management

#### 1. Authentication Context

```typescript
interface AuthContextType {
  user: User | null;
  token: string | null;
  login: (email: string, password: string) => Promise<void>;
  logout: () => void;
  register: (userData: RegisterData) => Promise<void>;
  isLoading: boolean;
}

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null);
  const [token, setToken] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  // Authentication methods...
  
  return (
    <AuthContext.Provider value={{ user, token, login, logout, register, isLoading }}>
      {children}
    </AuthContext.Provider>
  );
};
```

#### 2. API Service Layer

```typescript
// Axios instance with interceptors
const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL,
  timeout: 10000,
});

// Request interceptor - Add auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor - Handle token refresh
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    if (error.response?.status === 401) {
      // Handle token refresh or redirect to login
    }
    return Promise.reject(error);
  }
);
```

#### 3. Component Architecture

```typescript
// Example: ExpenseForm component
interface ExpenseFormProps {
  onSubmit: (expense: ExpenseCreate) => Promise<void>;
  initialData?: Expense;
  categories: Category[];
}

export const ExpenseForm: React.FC<ExpenseFormProps> = ({
  onSubmit,
  initialData,
  categories
}) => {
  // State management
  const [formData, setFormData] = useState<ExpenseCreate>({
    amount: initialData?.amount || '',
    category_id: initialData?.category_id || '',
    description: initialData?.description || '',
    expense_date: initialData?.expense_date || format(new Date(), 'yyyy-MM-dd'),
    payment_method: initialData?.payment_method || 'Cash'
  });
  
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [isSubmitting, setIsSubmitting] = useState(false);

  // Form handlers
  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSubmitting(true);
    
    try {
      await onSubmit(formData);
      // Success handling
    } catch (error) {
      // Error handling
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      {/* Form fields */}
    </form>
  );
};
```

---

## 🗄️ Base de Datos

### Entity Relationship Diagram

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│      Users      │    │   Categories    │    │    Expenses     │
├─────────────────┤    ├─────────────────┤    ├─────────────────┤
│ id (PK)         │    │ id (PK)         │    │ id (PK)         │
│ email (UNIQUE)  │    │ name            │    │ amount          │
│ name            │    │ description     │    │ category_id (FK)│
│ password_hash   │    │ color           │    │ description     │
│ is_active       │    │ icon            │    │ expense_date    │
│ is_verified     │    │ is_default      │    │ payment_method  │
│ created_at      │    │ user_id (FK)    │    │ user_id (FK)    │
│ updated_at      │    │ created_at      │    │ is_deleted      │
└─────────────────┘    │ updated_at      │    │ created_at      │
         │              └─────────────────┘    │ updated_at      │
         │                       │              └─────────────────┘
         │                       │                       │
         │                       └───────────────────────┘
         │
         │
┌─────────────────┐    ┌─────────────────┐
│Email Verification│    │Password Reset   │
│     Tokens      │    │     Tokens      │
├─────────────────┤    ├─────────────────┤
│ id (PK)         │    │ id (PK)         │
│ user_id (FK)    │    │ user_id (FK)    │
│ token           │    │ token           │
│ expires_at      │    │ expires_at      │
│ created_at      │    │ created_at      │
└─────────────────┘    └─────────────────┘
```

### Database Design Principles

1. **Normalization** - 3NF to reduce redundancy
2. **Soft Delete** - Logical deletion for audit trails
3. **Timestamps** - Created/updated tracking
4. **Foreign Keys** - Referential integrity
5. **Indexes** - Performance optimization
6. **Constraints** - Data validation at DB level

### Migration Strategy

```python
# Alembic migration example
def upgrade():
    # Create users table
    op.create_table('users',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('email', sa.String(255), nullable=False),
        sa.Column('name', sa.String(100), nullable=False),
        sa.Column('password_hash', sa.String(255), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False, default=True),
        sa.Column('is_verified', sa.Boolean(), nullable=False, default=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('email')
    )
    
    # Create indexes
    op.create_index('ix_users_email', 'users', ['email'])
    op.create_index('ix_users_created_at', 'users', ['created_at'])
```

---

## 🔒 Seguridad

### Authentication & Authorization

#### JWT Token Strategy

```python
# Access Token (short-lived)
{
  "sub": "user_id",
  "exp": 1697290800,
  "iat": 1697287200,
  "type": "access"
}

# Refresh Token (long-lived)
{
  "sub": "user_id", 
  "exp": 1697895600,
  "iat": 1697287200,
  "type": "refresh"
}
```

#### Password Security

```python
# Password hashing with bcrypt
def hash_password(password: str) -> str:
    salt = bcrypt.gensalt(rounds=12)
    return bcrypt.hashpw(password.encode('utf-8'), salt)

# Password validation
def validate_password(password: str) -> bool:
    # Minimum 8 characters
    # At least one uppercase letter
    # At least one lowercase letter  
    # At least one digit
    # At least one special character
    pattern = r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]{8,}$'
    return bool(re.match(pattern, password))
```

#### Rate Limiting

```python
# Redis-based rate limiting
async def check_rate_limit(key: str, limit: int, window: int) -> bool:
    current = await redis.incr(key)
    if current == 1:
        await redis.expire(key, window)
    return current <= limit

# Endpoint decorator
@limiter.limit("10/minute")
async def login_endpoint(request: Request, ...):
    # Login logic
```

### Data Protection

1. **Input Validation** - Pydantic schemas
2. **SQL Injection Prevention** - SQLAlchemy ORM
3. **XSS Protection** - Input sanitization
4. **CSRF Protection** - SameSite cookies
5. **HTTPS Only** - TLS encryption
6. **CORS Configuration** - Controlled origins

---

## ⚡ Performance

### Caching Strategy

#### Redis Cache Layers

```python
# Query result caching
async def get_user_expenses(user_id: int, cache_key: str):
    # Try cache first
    cached = await redis.get(cache_key)
    if cached:
        return json.loads(cached)
    
    # Query database
    expenses = await crud.expense.get_by_user(db, user_id)
    
    # Cache result
    await redis.setex(
        cache_key, 
        300,  # 5 minutes
        json.dumps([expense.dict() for expense in expenses])
    )
    
    return expenses
```

#### Frontend Optimization

```typescript
// React Query for data caching
const { data: expenses, isLoading } = useQuery({
  queryKey: ['expenses', filters],
  queryFn: () => expensesService.getExpenses(filters),
  staleTime: 5 * 60 * 1000, // 5 minutes
  cacheTime: 10 * 60 * 1000, // 10 minutes
});

// Component memoization
export const ExpenseCard = React.memo<ExpenseCardProps>(({ expense }) => {
  return (
    <div className="expense-card">
      {/* Component content */}
    </div>
  );
});
```

### Database Optimization

```sql
-- Indexes for common queries
CREATE INDEX idx_expenses_user_date ON expenses(user_id, expense_date);
CREATE INDEX idx_expenses_category ON expenses(category_id);
CREATE INDEX idx_expenses_amount ON expenses(amount);
CREATE INDEX idx_expenses_payment_method ON expenses(payment_method);

-- Partial indexes for soft delete
CREATE INDEX idx_expenses_active ON expenses(user_id, expense_date) 
WHERE is_deleted = false;
```

---

## 📈 Escalabilidad

### Horizontal Scaling

#### Backend Scaling

```yaml
# docker-compose.prod.yml
services:
  backend:
    image: expense-tracker-backend:latest
    deploy:
      replicas: 3
    environment:
      - DATABASE_URL=postgresql://user:pass@db:5432/expense_tracker
      - REDIS_URL=redis://redis:6379/0
```

#### Database Scaling

1. **Read Replicas** - Separate read/write operations
2. **Connection Pooling** - SQLAlchemy pool configuration
3. **Query Optimization** - Efficient queries and indexes
4. **Partitioning** - Table partitioning by date/user

#### Cache Scaling

```python
# Redis Cluster configuration
REDIS_CLUSTER_NODES = [
    {"host": "redis-1", "port": 6379},
    {"host": "redis-2", "port": 6379},
    {"host": "redis-3", "port": 6379},
]
```

### Load Balancing

```nginx
# Nginx load balancer configuration
upstream backend {
    server backend-1:8000;
    server backend-2:8000;
    server backend-3:8000;
}

server {
    listen 80;
    location /api/ {
        proxy_pass http://backend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

---

## 🔄 Deployment Architecture

### Development Environment

```
┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐
│   Frontend  │  │   Backend   │  │ PostgreSQL  │  │    Redis    │
│   (Vite)    │  │ (FastAPI)   │  │             │  │             │
│   Port 5173 │  │  Port 8000  │  │  Port 5432  │  │  Port 6379  │
└─────────────┘  └─────────────┘  └─────────────┘  └─────────────┘
```

### Production Environment

```
┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐
│    Nginx    │  │   Backend   │  │ PostgreSQL  │  │    Redis    │
│ (Load Bal.) │  │ (Multiple   │  │ (External   │  │ (External   │
│   Port 80   │  │  Workers)   │  │   Service)  │  │   Service)  │
└─────────────┘  └─────────────┘  └─────────────┘  └─────────────┘
```

### CI/CD Pipeline

```yaml
# GitHub Actions workflow
name: CI/CD Pipeline

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Run Backend Tests
        run: |
          cd backend
          pip install -r requirements.txt
          pytest --cov=app
      - name: Run Frontend Tests
        run: |
          cd frontend
          npm install
          npm test

  deploy:
    needs: test
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'
    steps:
      - name: Deploy to Production
        run: |
          docker-compose -f docker-compose.prod.yml up -d
```

---

## 📊 Monitoring & Observability

### Logging Strategy

```python
# Structured logging
import structlog

logger = structlog.get_logger()

# Request logging
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    
    logger.info(
        "request_processed",
        method=request.method,
        url=str(request.url),
        status_code=response.status_code,
        process_time=process_time
    )
    
    return response
```

### Health Checks

```python
@app.get("/health")
async def health_check():
    # Check database
    try:
        await db.execute(text("SELECT 1"))
        db_status = "healthy"
    except Exception:
        db_status = "unhealthy"
    
    # Check Redis
    try:
        await redis.ping()
        redis_status = "healthy"
    except Exception:
        redis_status = "unhealthy"
    
    return {
        "status": "healthy" if db_status == "healthy" and redis_status == "healthy" else "unhealthy",
        "database": db_status,
        "redis": redis_status,
        "timestamp": datetime.utcnow().isoformat()
    }
```

---

Esta arquitectura proporciona una base sólida, escalable y mantenible para el Expense Tracker, siguiendo las mejores prácticas de desarrollo moderno.

