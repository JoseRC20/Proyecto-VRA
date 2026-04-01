# Despliegue en Raspberry Pi 5

## Método 1: Instalación automática (recomendado)

El instalador detecta automáticamente el usuario que ejecuta `sudo` y crea el servicio con ese usuario (no queda fijo en `pi`).

### Desde Windows (PowerShell)

1. Asegúrate de tener `scp` y `ssh` disponibles (incluidos en Windows 10+).

2. Desde la carpeta del proyecto:

   ```powershell
   # Copiar y instalar automáticamente
   bash deploy.sh pi@192.168.1.XXX
   ```

3. Reemplaza `192.168.1.XXX` con la IP de tu Raspberry (o `pi@raspberrypi.local` si está en la misma red).

4. El script te pedirá la contraseña de `pi` una o dos veces. Después, todo se instala solo.

5. Una vez completado, inicia el servicio:

   ```bash
   ssh pi@192.168.1.XXX "sudo systemctl start vra-controller"
   ```

### Desde Raspberry (SSH)

1. Copia el proyecto manualmente (scp) o descárgalo por otro medio.

2. Desde la carpeta del proyecto:

   ```bash
   sudo bash install.sh
   ```

   Recomendado: ejecutarlo desde la cuenta final que usará la app (por ejemplo `pi`, `joserc`, etc.).

3. Espera a que termine.

4. Inicia:

   ```bash
   sudo systemctl start vra-controller
   ```

### Si ya estaba instalado y actualizaste scripts

```bash
cd ~/VRA-2.0
sudo bash install.sh
sudo systemctl daemon-reload
sudo systemctl restart vra-controller
```

## Método 2: Ejecución manual (sin autoarranque)

```bash
cd ~/VRA-2.0
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export VRA_DISPLAY_BACKEND=wayland
python ui.py
```

## Comandos útiles

```bash
# Ver estado del servicio
sudo systemctl status vra-controller

# Ver logs en tiempo real
journalctl -u vra-controller -f

# Detener
sudo systemctl stop vra-controller

# Reiniciar
sudo systemctl restart vra-controller

# Desabilitar autoarranque
sudo systemctl disable vra-controller

# Ver nombres de salidas Wayland
wlr-randr

# Si necesitas cambiar variables de entorno
export VRA_WAYLAND_OUTPUTS=HDMI-A-1,HDMI-A-2
export VRA_DEFAULT_OUTPUT=HDMI-A-1
python ui.py
```

## Troubleshooting

**"No se encontró/cargó wlr-randr"**
- Instala: `sudo apt install wlr-randr`
- Verifica sesión Wayland: `echo $XDG_SESSION_TYPE` (debe ser "wayland")

**"No se conecta con display"**
- Asegúrate de que Wayland/X11 está corriendo en tu sesión gráfica.
- Si la app corre en headless (sin interfaz gráfica), ajusta para servidor remoto en display.py

**Videos no se reproducen**
- Instala: `sudo apt install vlc mpv`
- Comprueba que la carpeta `videos_predeterminados/` tenga videos.

**Las salidas HDMI no se encienden/apagan**
- Verifica nombres reales: `wlr-randr`
- Ajusta variables de entorno si no coinciden:
  ```bash
  export VRA_WAYLAND_OUTPUTS=HDMI-A-1,HDMI-A-2
  export VRA_DEFAULT_OUTPUT=HDMI-A-1
  ```
