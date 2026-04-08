#!/bin/bash
set -euo pipefail

# Script de despliegue desde tu PC a Raspberry Pi
# Uso:
#   ./deploy.sh pi@192.168.1.100
#   ./deploy.sh usuario@host /ruta/remota/opcional

DEST="${1:-pi@raspberrypi.local}"
SOURCE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_NAME="$(basename "$SOURCE_DIR")"

if [ "${2:-}" != "" ]; then
  REMOTE_DIR="$2"
else
  REMOTE_HOME="$(ssh "$DEST" "printf '%s' \"\$HOME\"")"
  REMOTE_DIR="$REMOTE_HOME/$PROJECT_NAME"
fi

echo "Destino: $DEST"
echo "Directorio remoto: $REMOTE_DIR"
echo ""

echo "[1/4] Preparando directorio remoto..."
ssh "$DEST" "set -e; [ -n \"$REMOTE_DIR\" ] && [ \"$REMOTE_DIR\" != \"/\" ] && rm -rf \"$REMOTE_DIR\" && mkdir -p \"$REMOTE_DIR\""

echo "[2/4] Copiando proyecto (sin .venv, .git, __pycache__)..."
if command -v rsync >/dev/null 2>&1; then
  rsync -az --delete \
    --exclude ".git/" \
    --exclude ".venv/" \
    --exclude "__pycache__/" \
    --exclude "*.pyc" \
    "$SOURCE_DIR"/ "$DEST:$REMOTE_DIR/"
else
  echo "[INFO] rsync no disponible; usando scp con tar."
  tar -C "$SOURCE_DIR" \
    --exclude ".git" \
    --exclude ".venv" \
    --exclude "__pycache__" \
    --exclude "*.pyc" \
    -czf - . | ssh "$DEST" "tar -xzf - -C \"$REMOTE_DIR\""
fi

echo "[3/4] Ejecutando instalador remoto..."
ssh "$DEST" "sudo bash \"$REMOTE_DIR/install.sh\""

echo "[4/4] Despliegue completado."
echo ""
echo "Comandos utiles:"
echo "  ssh $DEST 'sudo systemctl status vra-controller'"
echo "  ssh $DEST 'sudo systemctl start vra-controller'"
echo "  ssh $DEST 'journalctl -u vra-controller -f'"
