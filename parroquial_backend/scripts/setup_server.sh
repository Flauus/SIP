#!/bin/bash
# ============================================================
# setup_server.sh — Instalación automática Ubuntu 22.04
# Sistema Parroquial v5.0
# ============================================================
set -euo pipefail

DEPLOY_DIR="/opt/parroquial"
SERVICE_USER="parroquial"
PYTHON="python3.11"

echo "🚀 Instalando Sistema Parroquial v5.0..."

# ── Sistema ──────────────────────────────────────────────────
apt-get update -qq
apt-get install -y -qq python3.11 python3.11-venv python3-pip nginx certbot python3-certbot-nginx mysql-client

# ── Usuario de servicio ───────────────────────────────────────
id -u $SERVICE_USER &>/dev/null || useradd -r -s /bin/false -d $DEPLOY_DIR $SERVICE_USER

# ── Directorio ───────────────────────────────────────────────
mkdir -p $DEPLOY_DIR
cp -r . $DEPLOY_DIR/
chown -R $SERVICE_USER:$SERVICE_USER $DEPLOY_DIR

# ── Entorno virtual ───────────────────────────────────────────
cd $DEPLOY_DIR
$PYTHON -m venv venv
./venv/bin/pip install --upgrade pip -q
./venv/bin/pip install -r requirements.txt -q
./venv/bin/pip install bcrypt==4.0.1 -q

# ── .env ─────────────────────────────────────────────────────
if [ ! -f .env ]; then
    cp .env.example .env
    SECRET=$(python3 -c "import secrets; print(secrets.token_hex(32))")
    sed -i "s/CAMBIA_ESTO_POR_UN_SECRET_LARGO_Y_SEGURO/$SECRET/" .env
    echo "⚠️  Edita .env con tus configuraciones de MySQL y parroquia"
fi

# ── Seed inicial ─────────────────────────────────────────────
./venv/bin/python -m app.utils.seed

# ── Systemd service ───────────────────────────────────────────
cat > /etc/systemd/system/parroquial.service << EOF
[Unit]
Description=Sistema Parroquial v5.0
After=network.target

[Service]
User=$SERVICE_USER
WorkingDirectory=$DEPLOY_DIR
EnvironmentFile=$DEPLOY_DIR/.env
ExecStart=$DEPLOY_DIR/venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000 --workers 2
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable parroquial
systemctl start parroquial

# ── Nginx ─────────────────────────────────────────────────────
DOMAIN=${1:-"parroquial.tudominio.com"}

cat > /etc/nginx/sites-available/parroquial << EOF
server {
    listen 80;
    server_name $DOMAIN;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        proxy_read_timeout 300;
        client_max_body_size 20M;
    }
}
EOF

ln -sf /etc/nginx/sites-available/parroquial /etc/nginx/sites-enabled/
nginx -t && systemctl reload nginx

echo ""
echo "✅ Instalación completa!"
echo "   URL: http://$DOMAIN"
echo "   Docs: http://$DOMAIN/docs"
echo ""
echo "   Para activar SSL:"
echo "   certbot --nginx -d $DOMAIN"
