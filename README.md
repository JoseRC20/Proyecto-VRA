# VRA 2.0

Aplicacion PySide6 para reproducir videos y controlar salidas HDMI, organizada para despliegue en Raspberry Pi 5.

## Estructura

- app/config.py: configuracion por variables de entorno.
- app/display.py: control de salidas para Wayland (wlr-randr) y X11 (xrandr).
- app/controller.py: logica de reproduccion.
- app/ui.py: interfaz grafica.
- app/main.py: punto de entrada principal de la app.
- ui.py: wrapper compatible para ejecutar como antes.
- logic.py: wrapper compatible para imports existentes.

## Ejecucion

1. Instalar dependencias Python:

   pip install -r requirements.txt

2. Instalar herramientas del sistema en Raspberry Pi OS:

   sudo apt update
   sudo apt install -y vlc mpv wlr-randr

3. Ejecutar:

   python ui.py

## Wayland

La app detecta automaticamente la sesion Wayland y prioriza wlr-randr.

Variables utiles:

- VRA_DISPLAY_BACKEND=auto|wayland|x11|none
- VRA_WAYLAND_OUTPUTS=HDMI-A-1,HDMI-A-2
- VRA_X11_OUTPUTS=HDMI-1,HDMI-2
- VRA_DEFAULT_OUTPUT=HDMI-A-1
- VRA_FULLSCREEN=1
- VRA_SPLASH_MIN_SECONDS=5
- VRA_VIDEOS_DIR=/ruta/a/videos

Tip: usa el comando wlr-randr para ver los nombres reales de salida en tu Raspberry y ajusta VRA_WAYLAND_OUTPUTS.
