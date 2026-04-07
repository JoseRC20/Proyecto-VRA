#!/bin/bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="$PROJECT_DIR/.venv"
SERVICE_NAME="vra-controller"
SERVICE_FILE="/etc/systemd/system/${SERVICE_NAME}.service"
WRAPPER_SCRIPT="/usr/local/bin/vra-start"
APP_USER="${SUDO_USER:-pi}"

echo "=== Instalacion VRA 2.1 para Raspberry Pi 5 ==="
echo "Proyecto: $PROJECT_DIR"
echo "Usuario app: $APP_USER"

if [ "$EUID" -ne 0 ]; then
   echo "[ERROR] Este script necesita permisos de administrador (sudo)"
   exit 1
fi

if ! id "$APP_USER" >/dev/null 2>&1; then
   echo "[ERROR] No existe el usuario '$APP_USER'"
   exit 1
fi

if [ ! -f "$PROJECT_DIR/requirements.txt" ]; then
   echo "[ERROR] No se encontro requirements.txt en $PROJECT_DIR"
   exit 1
fi

APP_UID="$(id -u "$APP_USER")"

echo "[1] Instalando dependencias del sistema..."
apt-get update
apt-get install -y python3-pip python3-venv vlc mpv wlr-randr

echo "[2] Creando entorno virtual..."
if [ ! -d "$VENV_DIR" ]; then
   python3 -m venv "$VENV_DIR"
fi

echo "[3] Instalando dependencias Python..."
"$VENV_DIR/bin/pip" install --upgrade pip
"$VENV_DIR/bin/pip" install -r "$PROJECT_DIR/requirements.txt"

echo "[4] Creando script de arranque..."
cat > "$WRAPPER_SCRIPT" << 'EOF'
#!/bin/bash
set -euo pipefail

PROJECT_DIR="__PROJECT_DIR__"

export DISPLAY=:0
export XDG_RUNTIME_DIR=/run/user/__APP_UID__
export WAYLAND_DISPLAY=wayland-0
export QT_QPA_PLATFORM=wayland
export VRA_DISPLAY_BACKEND=wayland
export VRA_SPLASH_MIN_SECONDS=3.0

WAYLAND_WAIT_SECONDS="${VRA_WAYLAND_WAIT_SECONDS:-45}"
WLR_RANDR_WAIT_SECONDS="${VRA_WLR_WAIT_SECONDS:-20}"
POST_DISPLAY_DELAY="${VRA_POST_DISPLAY_DELAY:-1.0}"

# Esperar a que la sesion grafica/Wayland este disponible
for ((i=1; i<=WAYLAND_WAIT_SECONDS*2; i++)); do
   if [ -S "$XDG_RUNTIME_DIR/$WAYLAND_DISPLAY" ]; then
      break
   fi

   if [ -d "$XDG_RUNTIME_DIR" ]; then
      DETECTED_SOCKET="$(find "$XDG_RUNTIME_DIR" -maxdepth 1 -type s -name 'wayland-*' 2>/dev/null | head -n 1)"
      if [ -n "$DETECTED_SOCKET" ]; then
         WAYLAND_DISPLAY="$(basename "$DETECTED_SOCKET")"
         export WAYLAND_DISPLAY
         break
      fi
   fi

   sleep 0.5
done

if [ ! -S "$XDG_RUNTIME_DIR/$WAYLAND_DISPLAY" ]; then
   echo "[vra-start] Wayland no disponible tras ${WAYLAND_WAIT_SECONDS}s en $XDG_RUNTIME_DIR"
   exit 1
fi

# Esperar a que wlr-randr pueda consultar salidas (DSI/HDMI listas)
for ((i=1; i<=WLR_RANDR_WAIT_SECONDS*2; i++)); do
   if /usr/bin/wlr-randr >/dev/null 2>&1; then
      break
   fi
   sleep 0.5
done

# Autodetectar salidas en Wayland para evitar hardcodear nombres incorrectos.
if [ -z "${VRA_WAYLAND_OUTPUTS:-}" ]; then
   DETECTED_OUTPUTS="$(/usr/bin/wlr-randr 2>/dev/null | awk '/^[A-Za-z0-9.-]+[[:space:]]/ && $0 !~ /disconnected/ {print $1}' | paste -sd, -)"
   if [ -n "$DETECTED_OUTPUTS" ]; then
      export VRA_WAYLAND_OUTPUTS="$DETECTED_OUTPUTS"
      if [ -z "${VRA_DEFAULT_OUTPUT:-}" ]; then
         export VRA_DEFAULT_OUTPUT="${DETECTED_OUTPUTS%%,*}"
      fi
      echo "[vra-start] Salidas detectadas: $VRA_WAYLAND_OUTPUTS"
   else
      echo "[vra-start] No se detectaron salidas Wayland; se usaran defaults de la app"
   fi
fi

# Dar margen para que el compositor termine de mapear salidas y ventanas iniciales.
sleep "$POST_DISPLAY_DELAY"

cd "$PROJECT_DIR"
exec "$PROJECT_DIR/.venv/bin/python" -m src.vra.main
EOF

sed -i "s|__APP_UID__|$APP_UID|g" "$WRAPPER_SCRIPT"
sed -i "s|__PROJECT_DIR__|$PROJECT_DIR|g" "$WRAPPER_SCRIPT"
chmod +x "$WRAPPER_SCRIPT"

echo "[5] Creando servicio systemd..."
cat > "$SERVICE_FILE" << EOF
[Unit]
Description=VRA Video Controller
After=graphical.target systemd-user-sessions.service display-manager.service
Wants=graphical.target

[Service]
Type=simple
User=$APP_USER
Group=$APP_USER
Environment="DISPLAY=:0"
Environment="XDG_RUNTIME_DIR=/run/user/$APP_UID"
Environment="XDG_SESSION_TYPE=wayland"
Environment="WAYLAND_DISPLAY=wayland-0"
Environment="QT_QPA_PLATFORM=wayland"
Environment="VRA_DISPLAY_BACKEND=wayland"
Environment="VRA_USE_STIMULUS_SCREENS=0"
Environment="VRA_FULLSCREEN=1"
WorkingDirectory=$PROJECT_DIR
ExecStart=$WRAPPER_SCRIPT
Restart=always
RestartSec=5
StartLimitIntervalSec=0

[Install]
WantedBy=graphical.target
EOF

echo "[6] Habilitando servicio..."
systemctl daemon-reload
systemctl enable "$SERVICE_NAME"
chown -R "$APP_USER":"$APP_USER" "$PROJECT_DIR"

echo ""
echo "=== Instalacion completada ==="
echo ""
echo "Para iniciar el servicio ahora:"
echo "  sudo systemctl start $SERVICE_NAME"
echo ""
echo "Para ver los logs:"
echo "  journalctl -u $SERVICE_NAME -f"
echo ""
echo "Para detener:"
echo "  sudo systemctl stop $SERVICE_NAME"
echo ""
echo "Para desactivar autoarranque:"
echo "  sudo systemctl disable $SERVICE_NAME"
