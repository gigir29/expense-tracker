# 🤝 Contributing to Expense Tracker

¡Gracias por tu interés en contribuir! Este documento te guiará a través del proceso.

## 📋 Tabla de Contenidos

- [Código de Conducta](#código-de-conducta)
- [Cómo Contribuir](#cómo-contribuir)
- [Desarrollo Local](#desarrollo-local)
- [Convenciones](#convenciones)
- [Pull Request Process](#pull-request-process)
- [Reportar Bugs](#reportar-bugs)
- [Sugerir Features](#sugerir-features)

---

## 📜 Código de Conducta

Este proyecto adhiere a un código de conducta. Al participar, se espera que mantengas este código.

### Nuestros Compromisos

- Usar lenguaje acogedor e inclusivo
- Respetar diferentes puntos de vista y experiencias
- Aceptar críticas constructivas con gracia
- Enfocarnos en lo mejor para la comunidad
- Mostrar empatía hacia otros miembros

---

## 🚀 Cómo Contribuir

### 1. Fork del Repositorio

```bash
# Fork en GitHub, luego:
git clone https://github.com/TU_USUARIO/expense-tracker.git
cd expense-tracker
git remote add upstream https://github.com/ORIGINAL_OWNER/expense-tracker.git
```

### 2. Crear una Rama

```bash
# Actualizar main
git checkout main
git pull upstream main

# Crear rama para tu feature/fix
git checkout -b feature/mi-nueva-feature
# o
git checkout -b fix/correccion-bug
```

### 3. Hacer Cambios

- Escribe código limpio y bien documentado
- Sigue las convenciones del proyecto
- Agrega tests para nuevo código
- Actualiza documentación si es necesario

### 4. Commit

```bash
git add .
git commit -m "feat: descripción concisa del cambio"
```

Ver [Conventional Commits](#conventional-commits) para el formato.

### 5. Push

```bash
git push origin feature/mi-nueva-feature
```

### 6. Crear Pull Request

- Ve a GitHub y crea un Pull Request
- Llena el template con toda la información
- Espera revisión

---

## 💻 Desarrollo Local

### Setup Inicial

```bash
# Opción 1: Docker (Recomendado)
./scripts/quick_start.sh

# Opción 2: Manual
# Ver README.md para setup manual completo
```

### Ejecutar Tests

```bash
# Backend tests
cd backend
source venv/bin/activate
pytest -v

# E2E tests
./scripts/run_all_tests.sh

# Tests específicos
pytest tests/api/test_auth_endpoints.py::test_register_user -v
```

### Verificar Cambios

```bash
# Linting backend
cd backend
black app/
isort app/
flake8 app/
mypy app/

# Linting frontend
cd frontend
npm run lint
```

---

## 📝 Convenciones

### Conventional Commits

Usamos [Conventional Commits](https://www.conventionalcommits.org/) para mensajes de commit:

**Formato:**
```
<type>(<scope>): <description>

[optional body]

[optional footer]
```

**Types:**
- `feat`: Nueva funcionalidad
- `fix`: Corrección de bug
- `docs`: Cambios en documentación
- `style`: Formato, falta de punto y coma, etc (no afecta código)
- `refactor`: Refactorización de código
- `perf`: Mejoras de performance
- `test`: Agregar o modificar tests
- `chore`: Tareas de mantenimiento, dependencias, etc
- `ci`: Cambios en CI/CD
- `build`: Cambios en sistema de build

**Ejemplos:**
```bash
feat(auth): add OAuth2 login support
fix(expenses): correct calculation in monthly report
docs(api): update authentication examples
test(categories): add integration tests for CRUD
chore(deps): update FastAPI to 0.104.1
```

**Scope (opcional):**
- `auth` - Autenticación
- `expenses` - Gastos
- `categories` - Categorías
- `reports` - Reportes
- `api` - API endpoints
- `db` - Base de datos
- `ui` - Interfaz de usuario
- `docs` - Documentación

### Python Style Guide

Seguimos **PEP 8** con algunas modificaciones:

```python
# Imports
import asyncio
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.schemas.user import UserCreate, UserResponse

# Constantes
MAX_RETRY_ATTEMPTS = 3
DEFAULT_PAGE_SIZE = 50

# Funciones async
async def get_user(
    user_id: int,
    db: AsyncSession = Depends(get_db),
) -> UserResponse:
    """
    Retrieve user by ID.
    
    Args:
        user_id: User identifier
        db: Database session
        
    Returns:
        UserResponse: User data
        
    Raises:
        HTTPException: If user not found
    """
    user = await crud.user.get(db, id=user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

# Type hints siempre
def calculate_total(expenses: List[Expense]) -> Decimal:
    return sum(expense.amount for expense in expenses)

# Nombres descriptivos
is_valid_email = validate_email(email)  # ✅ Good
x = val_em(e)  # ❌ Bad
```

**Herramientas:**
- `black` - Formateo automático
- `isort` - Ordenar imports
- `flake8` - Linting
- `mypy` - Type checking

```bash
# Ejecutar todas
black app/
isort app/
flake8 app/
mypy app/
```

### TypeScript/React Style Guide

```typescript
// Componentes funcionales con TypeScript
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
  // Hooks primero
  const [amount, setAmount] = useState<string>('');
  const [errors, setErrors] = useState<Record<string, string>>({});
  const { showNotification } = useNotification();

  // Handlers
  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    // ...
  };

  // Render
  return (
    <form onSubmit={handleSubmit}>
      {/* ... */}
    </form>
  );
};

// Tipos explícitos
type PaymentMethod = 'Cash' | 'Credit Card' | 'Debit Card' | 'Transfer';

// Interfaces para props
interface ButtonProps {
  variant?: 'primary' | 'secondary' | 'danger';
  size?: 'sm' | 'md' | 'lg';
  children: React.ReactNode;
  onClick?: () => void;
}
```

**Herramientas:**
- ESLint - Linting
- Prettier - Formateo (si configurado)

```bash
npm run lint
npm run lint:fix
```

### Git Branch Naming

```
feature/nombre-descriptivo
fix/descripcion-del-bug
docs/que-se-documenta
refactor/que-se-refactoriza
test/que-se-testea
chore/tarea-de-mantenimiento
```

**Ejemplos:**
```
feature/oauth-login
feature/dark-mode
fix/pagination-bug
fix/date-filter-error
docs/api-examples
docs/deployment-guide
refactor/expense-service
test/report-calculations
chore/update-dependencies
```

---

## 🔄 Pull Request Process

### Antes de Crear el PR

1. ✅ **Tests pasan:**
   ```bash
   pytest -v
   npm test
   ```

2. ✅ **Linting OK:**
   ```bash
   black app/ && isort app/ && flake8 app/
   npm run lint
   ```

3. ✅ **Documentación actualizada** si es necesario

4. ✅ **Commits siguiendo Conventional Commits**

5. ✅ **Branch actualizado con main:**
   ```bash
   git checkout main
   git pull upstream main
   git checkout feature/mi-feature
   git rebase main
   ```

### Template del PR

Al crear el PR, usa este template:

```markdown
## Descripción
Breve descripción de los cambios

## Tipo de Cambio
- [ ] Bug fix (cambio que corrige un issue)
- [ ] Nueva feature (cambio que agrega funcionalidad)
- [ ] Breaking change (fix o feature que causa que funcionalidad existente no funcione)
- [ ] Documentación

## ¿Cómo se ha testeado?
Describe los tests que ejecutaste

## Checklist
- [ ] Mi código sigue las convenciones del proyecto
- [ ] He realizado una auto-revisión de mi código
- [ ] He comentado mi código, especialmente en áreas difíciles
- [ ] He actualizado la documentación correspondiente
- [ ] Mis cambios no generan nuevas warnings
- [ ] He agregado tests que prueban que mi fix funciona o que mi feature funciona
- [ ] Tests unitarios nuevos y existentes pasan localmente
- [ ] Cualquier cambio dependiente ha sido mergeado y publicado

## Screenshots (si aplica)
```

### Proceso de Revisión

1. **Automático:**
   - CI/CD corre tests automáticamente
   - Linting verificado
   - Coverage reportado

2. **Manual:**
   - Al menos 1 reviewer debe aprobar
   - Todos los comentarios deben ser resueltos
   - No debe tener conflictos con main

3. **Merge:**
   - Squash commits si tiene muchos commits pequeños
   - Usar merge commit si son múltiples features relacionadas
   - Rebase si es un solo commit limpio

---

## 🐛 Reportar Bugs

### Antes de Reportar

1. Busca si ya existe un issue similar
2. Verifica que sea un bug y no un error de configuración
3. Prueba con la última versión

### Template de Bug Report

```markdown
**Descripción del Bug**
Descripción clara y concisa del bug

**Para Reproducir**
Pasos para reproducir:
1. Ve a '...'
2. Click en '...'
3. Scroll hasta '...'
4. Ver error

**Comportamiento Esperado**
Qué esperabas que pasara

**Comportamiento Actual**
Qué pasó en realidad

**Screenshots**
Si aplica, agrega screenshots

**Entorno:**
 - OS: [e.g. macOS 14.0]
 - Browser [e.g. Chrome 118]
 - Version [e.g. 1.0.0]

**Logs**
```
Pegar logs relevantes aquí
```

**Contexto Adicional**
Cualquier otra información relevante
```

---

## 💡 Sugerir Features

### Template de Feature Request

```markdown
**¿Tu feature request está relacionada a un problema?**
Descripción clara del problema. Ej: Siempre me frustro cuando [...]

**Describe la solución que te gustaría**
Descripción clara de lo que quieres que pase

**Describe alternativas que has considerado**
Descripción de soluciones alternativas que consideraste

**Contexto Adicional**
Cualquier otro contexto o screenshots sobre el feature request
```

---

## 📁 Estructura de Archivos para Nuevas Features

### Backend (Nueva Funcionalidad)

```
backend/app/
├── models/
│   └── nuevo_modelo.py         # Modelo SQLAlchemy
├── schemas/
│   └── nuevo_schema.py         # Schemas Pydantic
├── crud/
│   └── nuevo_crud.py           # Operaciones CRUD
├── api/endpoints/
│   └── nuevo_endpoint.py       # Endpoints
└── tests/
    └── api/
        └── test_nuevo_endpoint.py  # Tests
```

### Frontend (Nuevo Componente)

```
frontend/src/
├── components/
│   └── NuevoComponente.tsx     # Componente
├── services/
│   └── nuevo_service.ts        # API calls
└── pages/
    └── NuevaPagina.tsx         # Página si es necesario
```

---

## 🎯 Áreas que Necesitan Ayuda

Siempre buscamos ayuda en:

- 📝 **Documentación:** Mejorar guías, ejemplos, traducciones
- 🧪 **Tests:** Aumentar coverage, agregar tests E2E
- 🎨 **UI/UX:** Mejorar diseño, accesibilidad
- 🐛 **Bug Fixes:** Corregir issues existentes
- ✨ **Features:** Implementar nuevas funcionalidades del roadmap
- 🚀 **Performance:** Optimizaciones
- 🔒 **Seguridad:** Auditorías, mejoras de seguridad

Ver [Issues](https://github.com/tu-usuario/expense-tracker/issues) etiquetados con:
- `good first issue` - Ideal para nuevos contribuidores
- `help wanted` - Necesitamos ayuda
- `documentation` - Mejoras de docs
- `bug` - Bugs reportados
- `enhancement` - Nuevas features

---

## 📞 ¿Preguntas?

- **Discussions:** [GitHub Discussions](https://github.com/tu-usuario/expense-tracker/discussions)
- **Issues:** [GitHub Issues](https://github.com/tu-usuario/expense-tracker/issues)
- **Email:** your.email@example.com

---

## 🎉 Reconocimientos

Todos los contribuidores serán reconocidos en:
- README.md
- CONTRIBUTORS.md
- Release notes

¡Gracias por contribuir! 🚀

---

**Recuerda:** El mejor código es código simple, bien testeado y bien documentado.

