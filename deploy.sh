#!/bin/bash
# Script de despliegue desde tu PC Windows a la Raspberry Pi
# Uso: ./deploy.sh pi@192.168.1.100

DEST=${1:-"pi@raspberrypi.local"}
SOURCE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_NAME="$(basename "$SOURCE_DIR")"
REMOTE_DIR="/home/pi/$PROJECT_NAME"

echo "Copiando proyecto a $DEST:$REMOTE_DIR ..."
ssh "$DEST" "rm -rf $REMOTE_DIR && mkdir -p $REMOTE_DIR"
scp -r "$SOURCE_DIR"/. "$DEST:$REMOTE_DIR"

echo ""
echo "Instalando en la Raspberry (requiere sudo)..."
ssh "$DEST" "sudo bash $REMOTE_DIR/install.sh"

echo ""
echo "=== Despliegue completado ==="
echo "Puedes iniciar con: ssh $DEST 'sudo systemctl start vra-controller'"
