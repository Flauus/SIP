#!/bin/bash
# ─── setup_server.sh ────────────────────────────────────────────────────────
# Instalación automática en Ubuntu 22.04 LTS
# Uso: sudo bash setup_server.sh

set -e
echo "🚀 Instalando Sistema Parroquial v5.0..."

# Actualizar sistema
apt-get update -qq
apt-get install -y python3 python3-pip python3-venv nginx certbot python3-certbot-nginx \
    mysql-client curl git unzip --no-install-recommends

# Crear usuario de servicio
useradd -m -s /bin/bash parroquial 2>/dev/null || true

# Directorio de la app
APP_DIR="/opt/parroquial"
mkdir -p $APP_DIR
cp -r . $APP_DIR/
chown -R parroquial:parroquial $APP_DIR

# Entorno virtual
su - parroquial -c "
    cd $APP_DIR
    python3 -m venv venv
    source venv/bin/activate
    pip install --upgrade pip -q
    pip install -r requirements.txt -q
    cp .env.example .env
    echo '⚙️  Edita $APP_DIR/.env con tus datos antes de iniciar'
"

# Servicio systemd
cat > /etc/systemd/system/parroquial.service << 'EOF'
[Unit]
Description=Sistema Parroquial v5.0
After=network.target

[Service]
Type=simple
User=parroquial
WorkingDirectory=/opt/parroquial
Environment="PATH=/opt/parroquial/venv/bin"
ExecStart=/opt/parroquial/venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 2
Restart=always
RestartSec=5
StandardOutput=append:/var/log/parroquial.log
StandardError=append:/var/log/parroquial.log

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable parroquial

echo "✅ Instalación completada"
echo "1. Edita /opt/parroquial/.env"
echo "2. systemctl start parroquial"
echo "3. Configura Nginx y SSL"
