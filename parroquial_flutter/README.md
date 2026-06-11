# Sistema Parroquial v5.0

Sistema integral de gestión parroquial con backend FastAPI + SQLModel y app Flutter multiplataforma (Android + Web).

---

## Arquitectura general

```
┌─────────────────────────────────────────────────────┐
│                  Flutter App                        │
│   Android APK ←────────────────────→ Web Browser   │
│   (modo offline + sync)              (responsive)   │
└─────────────────┬───────────────────────────────────┘
                  │ HTTP/REST + JWT
┌─────────────────▼───────────────────────────────────┐
│               FastAPI Backend                       │
│   106 endpoints · JWT + RBAC · PDF + QR            │
└─────────────────┬───────────────────────────────────┘
                  │
       ┌──────────┴──────────┐
       │                     │
   SQLite               MySQL 8.0
  (desarrollo)        (producción)
```

---

## Backend — FastAPI + SQLModel

### Inicio rápido

```bash
cd parroquial_backend_v5/

# 1. Instalar dependencias
python3 -m venv venv
source venv/bin/activate       # Windows: venv\Scripts\activate
pip install -r requirements.txt
pip install bcrypt==4.0.1

# 2. Configurar entorno
cp .env.example .env
# Edita .env con tu configuración (SQLite por defecto)

# 3. Poblar BD con datos de prueba
python -m app.utils.seed

# 4. Iniciar servidor
uvicorn app.main:app --reload --port 8000
```

### Acceso
- **API Docs**: http://localhost:8000/docs
- **Redoc**: http://localhost:8000/redoc
- **Health**: http://localhost:8000/health

### Credenciales de prueba

| Email | Contraseña | Rol |
|-------|-----------|-----|
| admin@parroquia.mx | admin123 | admin |
| parroco@parroquia.mx | parroco123 | párroco |
| secretaria@parroquia.mx | sec123 | secretaria |
| catequista@parroquia.mx | cat123 | catequista |

### Módulos y endpoints

| Módulo | Endpoints | Descripción |
|--------|-----------|-------------|
| Auth | 5 | Login JWT, refresh, register, cambiar-password |
| Feligreses | 7 | CRUD + búsqueda paginada + sacramentos/grupos |
| Sacramentos | 7 | Registro por tipo + estadísticas |
| Catecúmenos | 4 | Seguimiento por nivel y estado |
| Grupos | 12 | CRUD + miembros + sesiones |
| Asistencia | 5 | Individual + bulk + reporte % por grupo |
| Finanzas | 11 | Movimientos + categorías + resumen mes/anual |
| Inventario | 8 | Items + categorías + estadísticas |
| Actas | 8 | CRUD + firma + protección de edición |
| Constancias | 6 | Emisión PDF + QR + verificación pública |
| Reportes | 7 | KPIs dashboard + 6 reportes estadísticos |
| Sync | 4 | Estado + ejecución + logs SQLite↔MySQL |
| Health | 2 | / y /health |

**Total: 106 endpoints**

### Base de datos

**SQLite (desarrollo)** — configuración por defecto, sin servidor requerido.

**MySQL (producción)**:
```bash
# En .env:
DATABASE_TYPE=mysql
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=parroquial
MYSQL_PASSWORD=tu_password
MYSQL_DB=parroquial_db

# Crear BD en MySQL:
make mysql-setup

# Migrar datos de SQLite a MySQL:
make migrate-mysql
```

### Docker

```bash
# Levanta app + MySQL en contenedores
docker-compose up -d

# Ver logs
docker-compose logs -f parroquial
```

### Deploy en producción (Ubuntu 22.04)

```bash
# Clona el repositorio en el servidor
git clone ... && cd parroquial

# Deploy automático (instala dependencias, nginx, systemd)
sudo bash scripts/setup_server.sh mi-dominio.com

# Activar SSL
sudo certbot --nginx -d mi-dominio.com
```

### Makefile — comandos disponibles

```bash
make install       # Instalar dependencias
make dev           # Servidor con recarga automática
make seed          # Poblar BD con datos demo
make test          # Correr 59 tests
make test-cov      # Tests con cobertura
make clean         # Limpiar archivos temporales
make mysql-setup   # Configurar MySQL
make backup        # Backup de SQLite
make migrate-mysql # Migrar SQLite → MySQL
make docker-up     # Docker compose up
make prod-logs     # Ver logs de producción
```

---

## Flutter App

### Estructura

```
lib/
├── main.dart                          ← MultiProvider + MaterialApp.router
├── core/
│   ├── constants/app_constants.dart   ← URL base, roles, labels
│   ├── models/user_model.dart         ← Modelo de usuario
│   ├── network/
│   │   ├── dio_client.dart            ← JWT interceptor + auto-refresh
│   │   ├── token_storage.dart         ← Almacenamiento seguro
│   │   └── api_service.dart           ← Todos los endpoints (106)
│   ├── providers/
│   │   ├── auth_provider.dart         ← Autenticación + estado sesión
│   │   └── stats_provider.dart        ← KPIs con Future.wait paralelo
│   ├── offline/
│   │   ├── offline_db.dart            ← SQLite local (6 tablas)
│   │   ├── connectivity_service.dart  ← Ping real cada 30s
│   │   ├── sync_queue.dart            ← Cola FIFO con reintentos (max 5)
│   │   ├── offline_provider.dart      ← Estado de conectividad
│   │   └── offline_widgets.dart       ← Banner, badge, chip
│   ├── router/app_router.dart         ← GoRouter + guards + adaptación web/móvil
│   ├── theme/app_theme.dart           ← Material 3 + colores parroquiales
│   ├── utils/platform_helper.dart     ← Detección web vs móvil
│   └── widgets/
│       ├── shared_widgets.dart        ← StatCard, EmptyState, PaginationBar…
│       └── charts.dart                ← BarChart, DonutChart, LineChart (Canvas)
├── features/
│   ├── auth/presentation/login_page.dart
│   ├── dashboard/presentation/dashboard_page.dart
│   ├── perfil/presentation/perfil_page.dart
│   ├── feligreses/presentation/feligreses_page.dart
│   ├── sacramentos/presentation/sacramentos_page.dart
│   ├── grupos/presentation/grupos_page.dart
│   ├── asistencia/presentation/asistencia_page.dart  ← Offline completo
│   ├── finanzas/presentation/finanzas_page.dart      ← Offline completo
│   ├── inventario/presentation/inventario_page.dart
│   ├── actas/presentation/actas_page.dart
│   └── sync/presentation/sync_page.dart
└── web/
    ├── widgets/
    │   ├── web_scaffold.dart   ← Sidebar + topbar + WebDataTable
    │   └── web_sidebar.dart    ← Nav por rol (incluye Reportes)
    └── pages/
        ├── web_dashboard_page.dart
        ├── web_feligreses_page.dart
        ├── web_finanzas_page.dart
        ├── web_actas_page.dart
        ├── web_inventario_page.dart
        ├── web_sync_page.dart
        └── web_reportes_page.dart   ← 6 secciones con gráficas
```

### Inicio rápido Flutter

```bash
cd parroquial_flutter/

# 1. Configurar URL del backend
# En lib/core/constants/app_constants.dart:
# static const String baseUrl = 'http://TU_IP:8000/api/v1';

# 2. Instalar dependencias
flutter pub get

# 3. Correr en modo debug
flutter run                    # Detecta dispositivo automáticamente

# 4. Compilar APK
bash build_apk.sh

# 5. Correr en web
flutter run -d chrome
```

### Modo offline

La app detecta conectividad haciendo ping real a `/health` cada 30 segundos:

- **Con conexión**: opera normalmente contra el backend
- **Sin conexión**: lee del cache SQLite local, guarda en cola FIFO
- **Al reconectar**: sincroniza automáticamente en background
- **Módulos offline-ready**: Asistencia, Finanzas (movimientos)

### Layout adaptativo

- **Móvil** (`< 800px`): navegación bottom bar + drawer
- **Web / tablet** (`≥ 800px`): sidebar permanente con navegación por rol

---

## Roles y permisos

| Acción | admin | párroco | secretaria | catequista | feligrés |
|--------|:-----:|:-------:|:----------:|:----------:|:--------:|
| Ver todo | ✅ | ✅ | ✅ | ✅ | ✅ |
| Crear/editar feligreses | ✅ | ✅ | ✅ | — | — |
| Gestionar sacramentos | ✅ | ✅ | ✅ | — | — |
| Gestionar finanzas | ✅ | ✅ | ✅ | — | — |
| Catequesis | ✅ | ✅ | ✅ | ✅ | — |
| Firmar actas | ✅ | ✅ | — | — | — |
| Emitir constancias | ✅ | ✅ | ✅ | — | — |
| Gestión usuarios | ✅ | — | — | — | — |

---

## Constancias PDF + QR

Cada constancia emitida genera:
1. **PDF** con datos del feligrés, sacramento y ministro
2. **Código QR** con folio único verificable
3. **Endpoint público** `/api/v1/constancias/verificar/{folio}` para autenticación

---

## Tests

```bash
cd parroquial_backend_v5/
python -m pytest tests/ -v

# Resultado esperado:
# 59 passed in ~8s
```

Cobertura de tests:
- Auth (login, refresh, register, cambiar-password, guards)
- Feligreses (CRUD, búsqueda, paginación, soft-delete)
- Sacramentos y catecúmenos
- Grupos, miembros, sesiones
- Asistencia individual y bulk
- Finanzas (movimientos, validaciones, resúmenes)
- Inventario (CRUD, estados, estadísticas)
- Actas (CRUD, firma, protecciones)
- Constancias PDF + QR + verificación + invalidación
- Reportes KPI dashboard
- Sync status

---

## Licencia

Sistema Parroquial v5.0 — Uso interno parroquial.
