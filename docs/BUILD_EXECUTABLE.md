# Build script for creating .exe executables

## Para crear ejecutable del cliente backup agent

```bash
# Activar entorno virtual
venv\Scripts\activate

# Crear ejecutable para el agente cliente
pyinstaller --onefile ^
    --name="PST-Backup-Client" ^
    --icon=icon.ico ^
    --add-data "project/client/backup_agent:backup_agent" ^
    --hidden-import=requests ^
    --hidden-import=schedule ^
    --hidden-import=dotenv ^
    --console ^
    project/client/backup_agent/agent.py

# Crear ejecutable para el executor (respaldo directo)
pyinstaller --onefile ^
    --name="PST-Backup-Executor" ^
    --icon=icon.ico ^
    --hidden-import=pathlib ^
    --console ^
    project/client/backup_agent/executor.py
```

## Para crear ejecutable del servidor (opcional para distribución)

```bash
pyinstaller --onefile ^
    --name="PST-Backup-Server" ^
    --icon=icon.ico ^
    --add-data "project/server:app" ^
    --hidden-import=sqlalchemy ^
    --hidden-import=fastapi ^
    --hidden-import=uvicorn ^
    --console ^
    project/server/app/main.py
```

## Notas

- Los archivos .exe se generarán en la carpeta `dist/`
- Se requiere instalar PyInstaller: `pip install pyinstaller`
- Para obtener mejores resultados, usar un servidor de construcción dedicado
- Considerar firmar digitalmente los ejecutables para mayor confianza

## Distribución

1. Copiar `dist/PST-Backup-Client.exe` a cada dispositivo
2. Crear script batch para instalación automática:

```batch
@echo off
cd C:\
mkdir PST-Backup-Client
cd PST-Backup-Client
copy "\\servidor\compartir\PST-Backup-Client.exe" .
PST-Backup-Client.exe
```
