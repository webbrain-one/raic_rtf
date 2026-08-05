

# RAIC - Conversor de Facturas Ruso-Armenio

## Descripción general
RAIC es una utilidad profesional diseñada para convertir facturas heredadas rusas de ASNet (.rtf) en facturas armenias legalmente válidas. Cuenta con una arquitectura robusta de Python/PyQt6 para manejar correctamente el texto Unicode armenio en cualquier sistema Windows, resolviendo los problemas comunes de codificación asociados con el software heredado de estaciones de pesaje.

## Características principales
- **Interfaz gráfica moderna:** Construida con PyQt6 para soporte Unicode nativo (sin más `?` en lugar de letras armenias).
- **Almacenamiento flexible:** Almacena automáticamente el diccionario, registros, configuración y **memoria de conductores** en `%LOCALAPPDATA%\RAIC`, manteniendo el sistema limpio.
- **Memoria de conductores:** Lista de conductores consultable con autocompletado, almacenada localmente para una selección rápida.
- **EXE independiente:** Ejecutable completamente portátil de un solo archivo.

## Tecnologías utilizadas
- **Framework:** PyQt6
- **Análisis (Parsing):** `striprtf` para extracción de texto heredado.
- **Manejo de codificación:** Entrada leída como `CP1251` (Legado ruso), salida generada como RTF Unicode (`\uN`).
- **Herramienta de compilación:** PyInstaller.

## Estructura del proyecto
- `raic_app/` - Paquete de lógica principal.
  - `gui.py` - Interfaz de usuario y lógica de configuraciones colapsables.
  - `invoice_logic.py` - Análisis (Parsing) y generación de RTF.
  - `config_manager.py` - Gestiona `%LOCALAPPDATA%` y configuraciones JSON persistentes.
  - `translation_manager.py` - Gestiona el diccionario armenio-ruso.
  - `logger.py` - Sistema de registro dinámico.
  - `templates/` - Plantillas RTF para generación.
  - `RAIC.ico` - Recurso de icono nativo.
- `run.py` - Punto de entrada.
- `requirements.txt` - Dependencias del proyecto.

## Compilación del ejecutable
Para compilar un ejecutable independiente y limpio con el icono incrustado, utilice el siguiente comando de PowerShell:
```powershell
# Usando el archivo .spec (Recomendado para mantener la consistencia):
python -m PyInstaller --noconfirm RAIC.spec

# O usando un comando directo:
python -m PyInstaller --noconfirm --onefile --windowed --icon "RAIC.ico" --add-data "raic_app/templates;raic_app/templates" --add-data "RAIC.ico;raic_app" --name "RAIC" run.py
```
