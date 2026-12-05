# Guía de Instalación

Esta guía cubre todas las formas de instalar y verificar **sdd-scaffolder (`sdd-init`)** en Windows, Linux y macOS.

---

## 1. Instalación desde PyPI (recomendada)

Requiere **Python 3.11 o superior** y no instala dependencias externas.

### Con `pip`

```bash
pip install sdd-scaffolder
```

Para actualizar a la última versión:

```bash
pip install --upgrade sdd-scaffolder
```

### Con `pipx` (entorno global aislado)

```bash
pipx install sdd-scaffolder
```

### Verificar instalación

```bash
sdd-init --version
sdd-init list
```

*(También queda disponible el alias corto `sdd`.)*

---

## 2. Binarios standalone (sin instalar Python)

Descarga el ejecutable de tu plataforma y el archivo `SHA256SUMS.txt` desde [GitHub Releases](https://github.com/Kniball4726/EstructuraSDD/releases/latest):

| Plataforma | Archivo |
| --- | --- |
| Windows (x64) | `sdd-init-windows-x64.exe` |
| Linux (x64) | `sdd-init-linux-x64` |
| macOS (Apple Silicon arm64) | `sdd-init-macos-arm64` |

### Verificar checksum SHA-256

**Windows (PowerShell):**

```powershell
Get-FileHash .\sdd-init-windows-x64.exe -Algorithm SHA256
Get-Content .\SHA256SUMS.txt
```

**Linux:**

```bash
sha256sum -c SHA256SUMS.txt --ignore-missing
chmod +x sdd-init-linux-x64
```

**macOS:**

```bash
shasum -a 256 -c SHA256SUMS.txt --ignore-missing
chmod +x sdd-init-macos-arm64
```

### Agregar el binario al `PATH`

- **Windows:** renombra el ejecutable a `sdd-init.exe`, guárdalo en una carpeta permanente (por ejemplo `%LOCALAPPDATA%\sdd-init\`) y agrégalo al `PATH` del usuario:
  ```bat
  setx PATH "%PATH%;%LOCALAPPDATA%\sdd-init"
  ```
  Luego abre una nueva ventana de terminal.
- **Linux / macOS:** muévelo a `/usr/local/bin/sdd-init` o `~/.local/bin/sdd-init`:
  ```bash
  mv sdd-init-linux-x64 ~/.local/bin/sdd-init
  ```

---

## 3. Instalación desde código fuente (desarrollo)

```bash
git clone https://github.com/Kniball4726/EstructuraSDD.git
cd EstructuraSDD
python -m venv .venv
```

Activa el entorno virtual:

- **Windows (PowerShell):** `.\.venv\Scripts\Activate.ps1`
- **Windows (CMD):** `.venv\Scripts\activate.bat`
- **Linux / macOS:** `source .venv/bin/activate`

Instala en modo editable:

```bash
pip install -e .
```

### Compilar el binario standalone localmente

```bash
pip install pyinstaller setuptools
python scripts/build_binary.py
```

El script compila con PyInstaller incluyendo `sdd_scaffolder/template_files` y ejecuta automáticamente el smoke test contra `dist/sdd-init` (o `dist\sdd-init.exe` en Windows).
