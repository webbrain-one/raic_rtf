# RAIC - Russian-Armenian Invoice Converter

## Overview
RAIC is a professional utility designed to convert ASNet Russian legacy invoices (.rtf) into legally compliant Armenian invoices. It features a robust Python/PyQt6 architecture to handle Armenian Unicode text correctly on any Windows system, solving the common encoding issues associated with legacy weighing station software.

## Key Features
- **Modern GUI:** Built with PyQt6 for native Unicode support (no more `?` instead of Armenian letters).
- **Flexible Storage:** Automatically stores dictionary, logs, configuration, and **driver memory** in `%LOCALAPPDATA%\RAIC`, keeping the system clean.
- **Driver Memory:** Searchable list of drivers with autocompletion, stored locally for quick selection.
- **Standalone EXE:** Fully portable single-file executable.

## Technical Stack
- **Framework:** PyQt6
- **Parsing:** `striprtf` for legacy text extraction.
- **Encoding Handling:** Input read as `CP1251` (Russian Legacy), output generated as RTF Unicode (`\uN`).
- **Build Tool:** PyInstaller.

## Project Structure
- `raic_app/` - Main logic package.
  - `gui.py` - User interface and collapsible settings logic.
  - `invoice_logic.py` - Parsing and RTF generation.
  - `config_manager.py` - Handles `%LOCALAPPDATA%` and persistent JSON settings.
  - `translation_manager.py` - Manages the Armenian-Russian dictionary.
  - `logger.py` - Dynamic logging system.
  - `templates/` - RTF templates for generation.
  - `RAIC.ico` - Native icon asset.
- `run.py` - Entry point.
- `requirements.txt` - Project dependencies.

## Building the Executable
To build a clean standalone executable with the embedded icon, use the following PowerShell command:
```powershell
# Using the .spec file (Recommended for consistency):
python -m PyInstaller --noconfirm RAIC.spec

# OR using a direct command:
python -m PyInstaller --noconfirm --onefile --windowed --icon "RAIC.ico" --add-data "raic_app/templates;raic_app/templates" --add-data "RAIC.ico;raic_app" --name "RAIC" run.py
```
