# Despliegue en Raspberry Pi 5

## Metodo 1: Instalacion automatica (recomendado)

El instalador detecta automaticamente el usuario que ejecuta `sudo` y crea el servicio con ese usuario.

### Desde Windows (PowerShell)

1. Asegurate de tener `scp` y `ssh` disponibles (incluidos en Windows 10+).
2. Desde la carpeta del proyecto:

```powershell
bash deploy.sh pi@192.168.1.XXX
```

3. Reemplaza `192.168.1.XXX` con la IP de tu Raspberry (o usa `pi@raspberrypi.local` en la misma red).
4. Inicia el servicio:

```bash
ssh pi@192.168.1.XXX "sudo systemctl start vra-controller"
```

### Desde Raspberry (SSH)

1. Copia el proyecto manualmente (scp/git/zip).
2. Desde la carpeta del proyecto:

```bash
sudo bash install.sh
```

3. Inicia:

```bash
sudo systemctl start vra-controller
```

### Si ya estaba instalado y actualizaste codigo o scripts

```bash
cd ~/Proyecto-VRA
sudo bash install.sh
sudo systemctl daemon-reload
sudo systemctl restart vra-controller
```

## Metodo 2: Ejecucion manual (sin autoarranque)

```bash
cd ~/VRA-2.0
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export VRA_DISPLAY_BACKEND=wayland
python -m src.vra.main
```

## Comandos utiles

```bash
# Ver estado del servicio
sudo systemctl status vra-controller

# Ver logs en tiempo real
journalctl -u vra-controller -f

# Detener
sudo systemctl stop vra-controller

# Reiniciar
sudo systemctl restart vra-controller

# Deshabilitar autoarranque
sudo systemctl disable vra-controller

# Ver nombres de salidas Wayland
wlr-randr
```

## Variables de entorno utiles

```bash
export VRA_WAYLAND_OUTPUTS=HDMI-A-1,HDMI-A-2
export VRA_DEFAULT_OUTPUT=HDMI-A-1
export VRA_DISPLAY_BACKEND=wayland
export VRA_FULLSCREEN=1
```

## Troubleshooting

### "No se encontro/cargo wlr-randr"

- Instala: `sudo apt install wlr-randr`
- Verifica sesion Wayland: `echo $XDG_SESSION_TYPE` (debe ser `wayland`)

### "No se conecta con display"

- Asegurate de que Wayland/X11 este corriendo en la sesion grafica.
- Verifica que existe el socket `wayland-*` en `/run/user/<UID>/`.

### "Videos no se reproducen"

- Instala: `sudo apt install vlc mpv`
- Comprueba que `videos_predeterminados/` tenga videos compatibles (`.mp4`, `.mov`, `.avi`, `.mkv`, `.webm`).

### "Las salidas HDMI no se encienden/apagan"

- Verifica salidas reales: `wlr-randr`
- Ajusta:

```bash
export VRA_WAYLAND_OUTPUTS=HDMI-A-1,HDMI-A-2
export VRA_DEFAULT_OUTPUT=HDMI-A-1
```
