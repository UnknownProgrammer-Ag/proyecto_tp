# TPI Tecno3F

Es un sistema de gestión de una librería con dos partes:

- **Backend**: API REST con arquitectura **MVC** (FastAPI + SQLite nativo, sin ORM).
- **Frontend**: aplicación de escritorio con **diseño modular** (CustomTkinter).

Permite administrar **libros** (con sus ejemplares disponibles), **socios** (con
legajo único y estado) y **retiros** (cabecera + detalle, con descuento de stock
dentro de una transacción atómica).
jj

El proyecto implementa la **Pauta Desafío** obligatoria: búsqueda unívoca de socio
por legajo y búsqueda parcial de libro por nombre, sin usar desplegables con
listas completas.

---
## 1. Stack y requisitos

| Componente | Tecnología |
|---|---|
| Lenguaje | Python 3.14 (probado con 3.14.10) |
| API | FastAPI 0.162 + Uvicorn |
| Validación | Pydantic v2 |
| Base de datos | SQLite nativo (`sqlite3`, sin ORM) |
| Escritorio | CustomTkinter 6.0 |
| Cliente HTTP | Requests |

> SQLite viene incluido con Python: no hay que instalar ningún motor de base de
> datos por separado.

---

## 2. Estructura del proyecto

```
proyecto_tp/
├── app/                          # Backend (MVC)
│   ├── controllers/
│   │   ├── socio_controller.py   # Lógica de socios
│   │   ├── libro_controller.py   # Lógica de libros
│   │   └── retiro_controller.py  # Lógica de retiros
│   ├── models/
│   │   ├── socio.py              # SQL de socios
│   │   ├── libro.py              # SQL de libros
│   │   ├── retiro.py             # Transacción atómica de retiro
│   │   └── errors.py             # BusinessError (código + mensaje)
│   ├── routes/
│   │   ├── socio_routes.py
│   │   ├── libro_routes.py
│   │   └── retiro_routes.py
│   ├── views/                    # Schemas de validación (Pydantic)
│   │   ├── socio_schema.py
│   │   ├── libro_schema.py
│   │   └── retiro_schema.py
│   └── database.py               # Conexión, PRAGMA y creación de tablas
├── frontend/                     # Frontend de escritorio (Tkinter)
│   ├── components/
│   │   ├── cards.py              # Tarjetas del catálogo de libros
│   │   ├── forms.py              # Formulario de libros
│   │   └── sidebar.py            # Barra lateral de navegación
│   ├── services/                 # Consumo de la API (requests)
│   │   ├── http_utils.py         # Extracción de errores de FastAPI
│   │   ├── socio_service.py
│   │   ├── libro_service.py
│   │   └── retiro_service.py
│   ├── views/
│   │   ├── libro_view.py         # Catálogo y edición de libros
│   │   ├── socio_view.py         # Alta y estado de socios
│   │   └── retiro_view.py        # Pauta Desafío A y B
│   ├── config.py                 # URLs, tema y colores
│   └── app.py                    # MainWindow y orquestador
├── main.py                       # Servidor Uvicorn
├── run_gui.py                    # Launcher de la app de escritorio
├── requirements.txt              # Dependencias fijas
└── README.md
```

---

## 3. Instalación y configuración del entorno

Pararse siempre en la raíz del proyecto (porque `libreria.db` se crea en el
directorio de trabajo).

```bash
# 1. Clonar el repositorio
git clone <URL-del-repo>
cd proyecto_tp

# 2. Crear el entorno virtual
python -m venv .venv

# 3. Activarlo
# Linux / WSL:
source .venv/bin/activate
# Windows PowerShell:
.venv\Scripts\Activate.ps1

# 4. Instalar las dependencias fijas
pip install -r requirements.txt
```

La base `libreria.db` **se crea automáticamente** la primera vez que arranca el
servidor (función `init_db()` en `app/database.py`, invocada desde el `lifespan`
de `main.py`). No hay que ejecutar ningún script de migración y no se versiona en
el repositorio.

---

## 4. Cómo levantar el servidor (backend)

Con el entorno virtual activado:

```bash
```bash
python main.py
```

El servidor queda en `http://127.0.0.1:8000`.

- Documentación interactiva (Swagger): `http://127.0.0.1:8000/docs`
- Documentación alternativa (ReDoc): `http://127.0.0.1:8000/redoc`

Desde Swagger se pueden probar todos los endpoints sin abrir la aplicación de
escritorio.

---

## 5. Cómo levantar la aplicación de escritorio (frontend)

En **otra terminal**, con el servidor ya corriendo y el entorno activado:

```bash
python run_gui.py
```

Se abre la ventana "Gestión de Librería" con tres solapas en la barra lateral:

1. **Libros**: alta, edición y baja del catálogo.
2. **Socios**: alta, listado, suspender/reactivar y baja.
3. **Retiros**: búsqueda de socio por legajo, búsqueda de libro por nombre,
   carga del detalle e historial.

Cada vista recarga sus datos al entrar a la solapa (método `refresh()`), por lo
que los cambios hechos en una pantalla se reflejan en las demás.

---

## 6. Modelo de datos

Se usan las **4 tablas** exigidas por la consigna:

| Tabla | Rol | Claves y restricciones |
|---|---|---|
| `socios` | Entidad primaria A | `id` PK, `legajo TEXT UNIQUE`, `nombre`, `email`, `phone`, `suspendido CHECK (suspendido IN (0,1))` |
| `libros` | Entidad primaria B | `id` PK, `nombre`, `ejemplares CHECK (ejemplares >= 0)` |
| `retiros` | Cabecera transaccional | `id` PK, `socio_id` FK `ON DELETE RESTRICT`, `fecha`, `total` |
| `detalle_retiro` | Detalle (N:M descompuesta) | `id` PK, `retiro_id` FK `ON DELETE CASCADE`, `libro_id` FK `ON DELETE RESTRICT`, `ejemplares CHECK (1..2)`, `UNIQUE (retiro_id, libro_id)` |

En este dominio **no se maneja dinero**: la "venta" es un *retiro* y el *stock*
son los `ejemplares` de cada libro. Por eso `retiros.total` guarda la cantidad
total de ejemplares retirados.

### Reglas de negocio

1. No se puede retirar más ejemplares de los disponibles: se valida y se
   descuenta dentro de la **misma transacción**; si falla, se hace `rollback()`
   y la API responde `400`.
2. Máximo **2 ejemplares del mismo libro** por retiro.
3. El **mismo libro no puede repetirse** en un retiro (`UNIQUE` en la tabla y
   validación previa en el Model).
4. Un socio **suspendido** existe y se puede buscar, pero **no puede retirar**.
5. No se puede eliminar un socio o un libro que tenga retiros asociados
   (integridad referencial con `ON DELETE RESTRICT`).

