# Database Seeds

Scripts para poblar la base de datos con datos iniciales.

## Uso

### Desde el directorio backend:

```bash
# Seed todas las categorías del sistema
python -m app.seeds.categories

# O usar el script principal
python seed_db.py seed

# Para resetear (eliminar) los seeds
python seed_db.py reset
```

## Seeds Disponibles

### Categories (`app/seeds/categories.py`)

Inserta las 11 categorías predefinidas del sistema:

1. Comida y Restaurantes
2. Transporte
3. Compras
4. Entretenimiento
5. Facturas y Servicios
6. Salud
7. Educación
8. Viajes
9. Cuidado Personal
10. Vivienda
11. Otros

**Características:**
- Verifica categorías existentes antes de insertar
- No duplica categorías
- Muestra un resumen al finalizar
- Puede ser ejecutado múltiples veces de forma segura

## Notas

- Los seeds deben ejecutarse **después** de aplicar las migraciones con `alembic upgrade head`
- Las categorías del sistema tienen `is_system=True` y `user_id=None`
- No se pueden editar ni eliminar desde la API (solo desde seeds)

