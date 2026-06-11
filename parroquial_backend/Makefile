# ============================================================
# Makefile — Sistema Parroquial v5.0
# ============================================================

.PHONY: help install dev seed test lint clean docker-build docker-up docker-down \
        prod-deploy prod-restart prod-logs backup mysql-setup

PYTHON  = python3
VENV    = venv
PIP     = $(VENV)/bin/pip
UV      = $(VENV)/bin/uvicorn
PY      = $(VENV)/bin/python
PYTEST  = $(VENV)/bin/pytest

# ── Ayuda ─────────────────────────────────────────────────────────────────────
help:
	@echo ""
	@echo "  Sistema Parroquial v5.0 — Comandos disponibles"
	@echo "  ─────────────────────────────────────────────────"
	@echo "  Dev:"
	@echo "    make install     Instalar dependencias"
	@echo "    make dev         Servidor de desarrollo con recarga"
	@echo "    make seed        Poblar BD con datos de prueba"
	@echo "    make test        Correr suite de pruebas"
	@echo "    make lint        Verificar código (ruff)"
	@echo "    make clean       Limpiar archivos temporales"
	@echo ""
	@echo "  Base de datos:"
	@echo "    make mysql-setup  Crear BD y usuario MySQL"
	@echo "    make backup       Exportar SQLite a backup.db"
	@echo "    make migrate-mysql  Migrar datos SQLite → MySQL"
	@echo ""
	@echo "  Docker:"
	@echo "    make docker-build  Construir imagen"
	@echo "    make docker-up     Levantar con docker-compose"
	@echo "    make docker-down   Detener contenedores"
	@echo ""
	@echo "  Producción:"
	@echo "    make prod-deploy   Deploy en servidor Ubuntu"
	@echo "    make prod-restart  Reiniciar servicio"
	@echo "    make prod-logs     Ver logs en tiempo real"
	@echo ""

# ── Desarrollo ────────────────────────────────────────────────────────────────
install:
	$(PYTHON) -m venv $(VENV)
	$(PIP) install --upgrade pip
	$(PIP) install -r requirements.txt
	$(PIP) install bcrypt==4.0.1 ruff pytest-asyncio httpx
	@echo "✅ Dependencias instaladas"

dev:
	$(UV) app.main:app --reload --host 0.0.0.0 --port 8000

seed:
	$(PY) -m app.utils.seed

test:
	$(PYTEST) tests/ -v --tb=short

test-cov:
	$(PYTEST) tests/ -v --tb=short --cov=app --cov-report=term-missing

lint:
	$(VENV)/bin/ruff check app/

clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -name "*.pyc" -delete
	rm -f parroquial.db
	@echo "✅ Limpieza completa"

# ── Base de datos ─────────────────────────────────────────────────────────────
mysql-setup:
	@echo "Creando base de datos MySQL..."
	mysql -u root -p -e "CREATE DATABASE IF NOT EXISTS parroquial_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
	mysql -u root -p -e "CREATE USER IF NOT EXISTS 'parroquial'@'localhost' IDENTIFIED BY 'parroquial123';"
	mysql -u root -p -e "GRANT ALL PRIVILEGES ON parroquial_db.* TO 'parroquial'@'localhost'; FLUSH PRIVILEGES;"
	@echo "✅ MySQL configurado"

backup:
	cp parroquial.db backup_$$(date +%Y%m%d_%H%M%S).db
	@echo "✅ Backup creado"

migrate-mysql:
	@echo "Migrando SQLite → MySQL (requiere DATABASE_TYPE=mysql en .env)"
	$(PY) scripts/migrate_to_mysql.py

# ── Docker ────────────────────────────────────────────────────────────────────
docker-build:
	docker build -t parroquial:5.0 .

docker-up:
	docker-compose up -d

docker-down:
	docker-compose down

docker-logs:
	docker-compose logs -f parroquial

# ── Producción ────────────────────────────────────────────────────────────────
prod-deploy:
	@echo "Desplegando en servidor de producción..."
	sudo bash scripts/setup_server.sh $(DOMAIN)

prod-restart:
	sudo systemctl restart parroquial

prod-stop:
	sudo systemctl stop parroquial

prod-logs:
	sudo journalctl -u parroquial -f

prod-status:
	sudo systemctl status parroquial
