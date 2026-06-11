# ─── Makefile — Sistema Parroquial v5.0 ─────────────────────────────────────

.PHONY: dev prod install test seed lint clean backup sync-up sync-down

# ─── Desarrollo ──────────────────────────────────────────────────────────────

install:
	pip install -r requirements.txt

dev:
	uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

dev-debug:
	DEBUG=true uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 --log-level debug

# ─── Producción ──────────────────────────────────────────────────────────────

prod:
	uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4

prod-ssl:
	uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4 \
	    --ssl-certfile /etc/letsencrypt/live/$(DOMAIN)/fullchain.pem \
	    --ssl-keyfile /etc/letsencrypt/live/$(DOMAIN)/privkey.pem

# ─── Base de datos ───────────────────────────────────────────────────────────

seed:
	python -c "from app.main import app; import asyncio"

backup:
	cp parroquial.db backups/parroquial_$$(date +%Y%m%d_%H%M%S).db
	@echo "✅ Backup creado"

# ─── Servicios ───────────────────────────────────────────────────────────────

start:
	sudo systemctl start parroquial

stop:
	sudo systemctl stop parroquial

restart:
	sudo systemctl restart parroquial

status:
	sudo systemctl status parroquial

logs:
	sudo journalctl -u parroquial -f

# ─── Calidad ─────────────────────────────────────────────────────────────────

lint:
	python -m py_compile app/**/*.py app/*.py
	@echo "✅ Sin errores de sintaxis"

test:
	python -m pytest tests/ -v

# ─── Limpieza ────────────────────────────────────────────────────────────────

clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -name "*.pyc" -delete
	rm -f parroquial.db
	@echo "✅ Limpieza completa"

# ─── Info ────────────────────────────────────────────────────────────────────

endpoints:
	python -c "
import sys; sys.path.insert(0, '.')
from app.main import app
routes = [r for r in app.routes if hasattr(r, 'methods')]
print(f'Total: {len(routes)} endpoints')
for r in sorted(routes, key=lambda x: x.path):
    print(f'  {\",\".join(r.methods):8} {r.path}')
"
