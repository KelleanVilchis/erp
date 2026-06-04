# WD3 ERP

Sistema ERP (Enterprise Resource Planning) desarrollado con **Django 5** y **Python 3.11**, orientado a la gestión comercial de pequeñas y medianas empresas en México. Incluye módulos de CRM, ventas, compras, inventario, catálogos SAT y más.

---

## Características principales

- **CRM** — Gestión de empresas, contactos, organizaciones y sus datos de contacto
- **Catálogos** — Productos, categorías, monedas, IVA, códigos y unidades SAT
- **Ventas** — Cotizaciones, órdenes de venta, facturas y pagos
- **Compras** — Órdenes de compra con envío por email (MJML)
- **Proveedores** — Directorio de proveedores y sus contactos
- **Inventario** — Control de existencias y movimientos
- **Gastos** — Registro y seguimiento de gastos
- **Configuración** — Parámetros generales del sistema
- **Usuarios y permisos** — Grupos `Administradores` y `Vendedores` con permisos granulares
- **Generación de PDFs** — Cotizaciones y órdenes de compra en PDF (WeasyPrint / xhtml2pdf)
- **Tareas asíncronas** — Celery + Redis para envío de emails y procesos en background
- **Localización** — Español México (`es-MX`) por defecto

---

## Stack tecnológico

| Tecnología | Uso |
|---|---|
| Python 3.11 | Lenguaje base |
| Django 5.1 | Framework web |
| PostgreSQL | Base de datos |
| Redis | Broker de Celery |
| Celery | Tareas asíncronas |
| WeasyPrint / xhtml2pdf | Generación de PDFs |
| MJML | Plantillas de email responsivas |
| Tailwind CSS + Vite | Estilos y assets frontend |
| Mailpit | Servidor de email para desarrollo |
| Docker / Docker Compose | Contenerización |

---

## Requisitos previos

### Sin Docker
- Python 3.11+
- PostgreSQL 14+
- Redis
- Node.js (para compilar Tailwind con Vite)

### Con Docker
- Docker
- Docker Compose

---

## Instalación

### Opción 1 — Docker (recomendado)

Esta es la forma más rápida de levantar el proyecto completo con todos sus servicios.

**1. Clona el repositorio**

```bash
git clone https://github.com/tu-usuario/wd3-erp.git
cd wd3-erp
```

**2. Crea el archivo de entorno**

```bash
cp .env-example .env
```

Edita el `.env` y ajusta los valores según tu entorno:

```env
DEBUG=True
SECRET_KEY='tu-secret-key-aqui'

DB_NAME=wd3erp
DB_USER=postgres
DB_PASSWORD=tu_password
DB_HOST=db
DB_PORT=5432

EMAIL_HOST=mailpit
EMAIL_PORT=1025
EMAIL_HOST_USER=
EMAIL_HOST_PASSWORD=
EMAIL_USE_TLS=False
EMAIL_FROM_ADDRESS="hello@example.com"
EMAIL_FROM_NAME="WD3 ERP"

CELERY_BROKER_URL=redis://redis:6379/0
```

> **Importante:** cuando uses Docker, `DB_HOST` debe ser `db` y `EMAIL_HOST` debe ser `mailpit`, que son los nombres de los servicios definidos en `docker-compose.yml`.

**3. Levanta los contenedores**

```bash
docker compose up --build
```

**4. Inicializa la aplicación** (en otra terminal, una sola vez)

```bash
# Crear superusuario
docker compose exec web python manage.py createsuperuser

# Crear grupos y permisos base
docker compose exec web python manage.py init_app
```

**5. (Opcional) Cargar datos de demo**

```bash
docker compose exec web python manage.py populate_demo_data
```

**6. Accede al sistema**

| Servicio | URL |
|---|---|
| Aplicación | http://localhost:8000 |
| Panel de administración | http://localhost:8000/admin |
| Mailpit (emails) | http://localhost:8025 |

**7. Levantar el worker de Celery** (para tareas asíncronas)

```bash
docker compose exec web celery -A wd3erp worker --loglevel=info
```

---

### Opción 2 — Instalación local

**1. Clona el repositorio**

```bash
git clone https://github.com/tu-usuario/wd3-erp.git
cd wd3-erp
```

**2. Crea y activa un entorno virtual**

```bash
python -m venv venv

# Linux / macOS
source venv/bin/activate

# Windows
venv\Scripts\activate
```

**3. Instala las dependencias**

```bash
pip install -r requirements.txt
```

**4. Configura las variables de entorno**

```bash
cp .env-example .env
```

Edita el `.env` con tus datos de PostgreSQL y Redis locales:

```env
DEBUG=True
SECRET_KEY='tu-secret-key-aqui'

DB_NAME=wd3erp
DB_USER=postgres
DB_PASSWORD=tu_password
DB_HOST=localhost
DB_PORT=5432

EMAIL_HOST=127.0.0.1
EMAIL_PORT=1025
EMAIL_HOST_USER=
EMAIL_HOST_PASSWORD=
EMAIL_USE_TLS=False
EMAIL_FROM_ADDRESS="hello@example.com"
EMAIL_FROM_NAME="WD3 ERP"

CELERY_BROKER_URL=redis://localhost:6379/0
```

**5. Crea la base de datos en PostgreSQL**

```sql
CREATE DATABASE wd3erp;
```

**6. Aplica las migraciones**

```bash
python manage.py migrate
```

**7. Inicializa la aplicación**

```bash
# Crear superusuario
python manage.py createsuperuser

# Crear grupos y permisos base
python manage.py init_app
```

**8. (Opcional) Cargar datos de demo**

```bash
python manage.py populate_demo_data
```

**9. Levanta el servidor**

```bash
python manage.py runserver
```

Accede en: http://localhost:8000

**10. Levantar Celery** (en otra terminal)

```bash
# Linux / macOS
celery -A wd3erp worker --loglevel=info

# Windows
celery -A wd3erp worker --pool=solo --loglevel=info
```

---

## Estructura del proyecto

```
wd3-erp/
├── apps/
│   ├── accounts/        # Usuarios, grupos y permisos
│   ├── catalogs/        # Productos, IVA, monedas, catálogos SAT
│   ├── configuration/   # Configuración general
│   ├── crm/             # Empresas, contactos, organizaciones
│   ├── providers/       # Proveedores y contactos
│   └── sales/           # Cotizaciones, órdenes, facturas, inventario
├── templates/
│   ├── layout/          # Base HTML y navegación
│   ├── mjml/            # Plantillas de email (cotizaciones, OC)
│   └── ...              # Templates por módulo
├── static/              # Assets estáticos (SVG, CSS, JS)
├── wd3erp/              # Configuración principal de Django
│   ├── settings.py
│   ├── urls.py
│   ├── celery.py
│   └── views.py
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── .env-example
```

---

## Módulos y rutas

| Módulo | Ruta |
|---|---|
| Dashboard | `/` |
| Cuentas / Usuarios | `/accounts/` |
| CRM | `/crm/` |
| Catálogos | `/catalogs/` |
| Ventas | `/sales/` |
| Proveedores | `/providers/` |
| Configuración | `/configuration/` |
| Admin Django | `/admin/` |

---

## Variables de entorno

| Variable | Descripción | Ejemplo |
|---|---|---|
| `SECRET_KEY` | Clave secreta de Django | Cadena aleatoria larga |
| `DEBUG` | Modo debug | `True` / `False` |
| `DB_NAME` | Nombre de la base de datos | `wd3erp` |
| `DB_USER` | Usuario de PostgreSQL | `postgres` |
| `DB_PASSWORD` | Contraseña de PostgreSQL | — |
| `DB_HOST` | Host de la BD (`db` en Docker) | `localhost` |
| `DB_PORT` | Puerto de PostgreSQL | `5432` |
| `EMAIL_HOST` | Servidor SMTP | `mailpit` / `smtp.gmail.com` |
| `EMAIL_PORT` | Puerto SMTP | `1025` / `587` |
| `EMAIL_USE_TLS` | Usar TLS | `True` / `False` |
| `EMAIL_FROM_ADDRESS` | Dirección remitente | `hello@example.com` |
| `CELERY_BROKER_URL` | URL del broker Redis | `redis://localhost:6379/0` |

---

## Licencia

Este proyecto es de uso personal y educativo. Si deseas utilizarlo o adaptarlo, por favor contacta al autor.

---

## Autor

Desarrollado por **[Tu Nombre]** — [tu-email@example.com] · [LinkedIn](https://linkedin.com) · [GitHub](https://github.com/tu-usuario)
