# Guía de Instalación - Sistema PST Backup Automatizado

## Tabla de Contenidos
1. [Requisitos del Sistema](#requisitos-del-sistema)
2. [Instalación del Servidor Central](#instalación-del-servidor-central)
3. [Instalación de Cliente en Dispositivos](#instalación-de-cliente-en-dispositivos)
4. [Configuración Inicial](#configuración-inicial)
5. [Uso del Sistema](#uso-del-sistema)
6. [Solución de Problemas](#solución-de-problemas)

---

## Requisitos del Sistema

### Servidor Central
- Windows Server 2019+ o Linux (Ubuntu 20.04+)
- 4GB RAM mínimo
- 100GB espacio en disco (para logs y base de datos)
- Python 3.10+
- SQL Server 2019+ (Edition Express o superior)

### Dispositivos Cliente
- Windows 7 SP1 o superior
- Python 3.10+
- Microsoft Outlook instalado
- Conectividad de red permanente hacia el servidor

---

## Instalación del Servidor Central

### Paso 1: Preparar el Servidor

```bash
# En Linux/macOS
cd /opt
mkdir pst-backup-system
cd pst-backup-system

# En Windows
cd C:\
mkdir pst-backup-system
cd pst-backup-system
```

### Paso 2: Descargar el Proyecto

Este paso es crítico. Tienes varias opciones según tu situación:

#### **Opción A: Usar Git (Recomendado si tienes Git instalado)**

```bash
# 1. Si ya creaste la carpeta, entra en ella
cd pst-backup-system

# 2. Clonar el repositorio
git clone https://github.com/tu-usuario/pst-backup-system.git .

# Si es la primera vez que usas Git, configúralo:
git config --global user.name "Tu Nombre"
git config --global user.email "tu@email.com"
```

#### **Opción B: Descargar como ZIP (Si no tienes Git)**

```bash
# 1. Desde el navegador, ir a:
# https://github.com/tu-usuario/pst-backup-system

# 2. Hacer clic en el botón verde "Code" > "Download ZIP"

# 3. Descargar el archivo pst-backup-system-main.zip

# 4. Extraer la carpeta descargada en:
# C:\pst-backup-system\ (Windows)
# /opt/pst-backup-system (Linux)

# 5. Copiar TODOS los contenidos de la carpeta extraída
# (incluyendo carpetas como server/, client/, web/, docs/, etc.)
```

#### **Opción C: Copiar Archivos Localmente (Si ya los tienes)**

Si ya tienes los archivos en otra carpeta (por ejemplo, en tu PC local):

```bash
# Windows - Copiar usando Explorer
# 1. Abre el Explorador de Archivos
# 2. Ve a la carpeta con los archivos del proyecto
# 3. Selecciona TODAS las carpetas y archivos:
#    - server/
#    - client/
#    - web/
#    - docs/
#    - shared/
#    - requirements.txt
#    - .env.example
#    - README.md
#    - initialize.py
#    - admin_cli.py
#    - setup.sh
#    - RESUMEN_EJECUTIVO.md
#    - VERIFICACION_FINAL.md

# 4. Presiona Ctrl+C para copiar

# 5. Ve a C:\pst-backup-system\ y presiona Ctrl+V

# Linux/Mac - Usar comando cp
cp -r /ruta/origen/* /opt/pst-backup-system/
```

#### **Verificar que la descarga es correcta**

Después de descargar, verifica que TODOS estos archivos y carpetas estén presentes:

```bash
# En Windows (CMD o PowerShell)
cd C:\pst-backup-system
dir

# En Linux/Mac
cd /opt/pst-backup-system
ls -la

# Deberías ver:
# ✓ server/           (carpeta del backend)
# ✓ client/           (carpeta del cliente)
# ✓ web/              (carpeta interfaz web)
# ✓ docs/             (carpeta documentación)
# ✓ shared/           (carpeta compartida - puede estar vacía)
# ✓ requirements.txt  (dependencias Python)
# ✓ .env.example      (ejemplo de configuración)
# ✓ initialize.py     (script inicialización)
# ✓ admin_cli.py      (herramienta admin)
# ✓ setup.sh          (script instalación)
# ✓ README.md         (documentación)
```

#### **Estructura de carpetas esperada:**

```
pst-backup-system/
├── server/
│   └── app/
│       ├── models/
│       ├── routes/
│       ├── services/
│       ├── database.py
│       ├── schemas.py
│       ├── main.py
│       └── __init__.py
├── client/
│   └── backup_agent/
│       ├── executor.py
│       ├── agent.py
│       └── __init__.py
├── web/
│   ├── static/
│   │   ├── css/
│   │   │   └── style.css
│   │   └── js/
│   │       └── app.js
│   └── templates/
│       └── dashboard.html
├── docs/
│   ├── GUIA_INSTALACION.md
│   ├── CONFIGURACION_DISPOSITIVOS.md
│   └── BUILD_EXECUTABLE.md
├── shared/
├── requirements.txt
├── .env.example
├── initialize.py
├── admin_cli.py
├── setup.sh
├── README.md
├── RESUMEN_EJECUTIVO.md
└── VERIFICACION_FINAL.md
```

#### **Si algo está faltando:**

Si no ves todos estos archivos, significa que la descarga fue **incompleta**.

**Soluciones:**
1. **Verifica la fuente** - ¿De dónde estás descargando?
2. **Descarga de nuevo** - A veces la descarga se corta
3. **Descomprime completamente** - Si descargaste ZIP, asegúrate extraer TODO
4. **Copia los archivos faltantes** - Si solo faltan algunos, cópialos manualmente

#### **Verificación rápida (PowerShell en Windows):**

```powershell
# Contar carpetas y archivos
(Get-ChildItem -Recurse | Measure-Object).Count

# Deberías tener: ~50-100 archivos y carpetas
```

#### **Verificación rápida (Linux/Mac):**

```bash
# Contar archivos
find . -type f | wc -l

# Deberías tener: ~40-60 archivos
```

#### **Una vez confirmado que están todos los archivos:**

```bash
# Verificar que Python puede leer los archivos
python -c "import os; print('Total archivos:', len([f for f in os.walk('.')]))"

# Verificar que se puede acceder a carpetas clave
python -c "
import os
carpetas = ['server/app', 'client/backup_agent', 'web', 'docs']
for c in carpetas:
    if os.path.exists(c):
        print(f'✓ {c} existe')
    else:
        print(f'✗ {c} FALTA')
"
```

Si todo está correcto, verás:
```
✓ server/app existe
✓ client/backup_agent existe
✓ web existe
✓ docs existe
```

### Paso 3: Configurar SQL Server

#### En Windows:
1. Descargar SQL Server desde: https://www.microsoft.com/es-es/sql-server/sql-server-downloads
2. Instalar SQL Server con modo de autenticación mixta
3. Abrir SQL Server Management Studio
4. Crear nueva base de datos:

```sql
CREATE DATABASE PST_Backup;

-- Crear usuario
CREATE LOGIN sa_pst WITH PASSWORD = 'StrongPassword123!';
CREATE USER sa_pst FOR LOGIN sa_pst;
ALTER ROLE db_owner ADD MEMBER sa_pst;
```

#### En Linux:
```bash
# Instalar SQL Server en Linux
wget -qO- https://packages.microsoft.com/keys/microsoft.asc | sudo apt-key add -
sudo add-apt-repository "$(wget -qO- https://packages.microsoft.com/config/ubuntu/20.04/mssql-server-2019.list)"
sudo apt update
sudo apt install -y mssql-server

# Configurar SQL Server
sudo /opt/mssql/bin/mssql-conf set telemetry.customerfeedback false
```

### Paso 4: Instalar Dependencias Python

```bash
# Crear entorno virtual
python -m venv venv

# Activar entorno (Windows)
venv\Scripts\activate

# Activar entorno (Linux/Mac)
source venv/bin/activate

# Instalar dependencias
pip install -r requirements.txt
```

### Paso 5: Configurar Variables de Entorno

Editar o crear archivo `.env`:

```
# SERVER CONFIGURATION
SERVER_HOST=0.0.0.0
SERVER_PORT=8000
ENVIRONMENT=production

# DATABASE
DB_SERVER=localhost
DB_NAME=PST_Backup
DB_USER=sa_pst
DB_PASSWORD=StrongPassword123!

# SMTP EMAIL
SMTP_SERVER=mailen1.cloudsector.net
SMTP_PORT=465
SMTP_USERNAME=tu_email@friocol.com
SMTP_PASSWORD=tu_password
SMTP_FROM_EMAIL=sistemas@friocol.com
NOTIFICATION_EMAIL=sistemas@friocol.com

# SECURITY
SECRET_KEY=genera-una-clave-segura-aleatoria-aqui
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# CLIENT CONFIGURATION
CLIENT_UPDATE_INTERVAL=300
BACKUP_RETRY_DELAY_MINUTES=120
BACKUP_NEXT_DAY_RETRY_HOURS=24
```

### Paso 6: Inicializar Base de Datos

```bash
cd project/server

# Crear tablas
python -c "from app.database import init_db; init_db()"

# Crear usuario administrador
python -c "
from app.database import SessionLocal, init_db
from app.models.models import User
from app.services.security import hash_password

init_db()
db = SessionLocal()
admin_user = User(
    username='admin',
    email='admin@friocol.com',
    hashed_password=hash_password('AdminPassword123!'),
    role='admin'
)
db.add(admin_user)
db.commit()
print('Usuario admin creado exitosamente')
"
```

### Paso 7: Iniciar Servidor

```bash
# Asegúrese de estar en project/server
cd project/server

# Iniciar aplicación
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000

# Para ejecución en background (Linux)
nohup python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 > server.log 2>&1 &
```

Verificar acceso: http://localhost:8000/docs

---

## Instalación de Cliente en Dispositivos

### Paso 1: Preparar el Cliente

En cada dispositivo Windows:

```bash
# Crear carpeta
mkdir C:\PST-Backup-Client
cd C:\PST-Backup-Client
```

### Paso 2: Copiar Archivos del Cliente

Copiar carpeta `project/client` a cada dispositivo.

### Paso 3: Instalar Dependencias

```bash
# Crear entorno virtual
python -m venv venv

# Activar
venv\Scripts\activate

# Instalar dependencias
pip install -r ..\requirements.txt
```

### Paso 4: Configurar Dispositivo

En el servidor, crear el dispositivo:

```bash
# Usando cURL o desde interfaz web
curl -X POST http://servidor:8000/devices \
  -H "Authorization: Bearer {token}" \
  -H "Content-Type: application/json" \
  -d '{
    "device_name": "PC-OFICINA-01",
    "device_hostname": "PC-OFICINA-01",
    "username": "usuario_windows",
    "backup_day": "first_monday",
    "backup_time": "10:00",
    "is_active": true
  }'
```

Nota el `device_id` retornado.

### Paso 5: Configurar Variables de Entorno

En `C:\PST-Backup-Client\.env`:

```
SERVER_URL=http://servidor-central:8000
DEVICE_ID=1
DEVICE_NAME=PC-OFICINA-01
CLIENT_UPDATE_INTERVAL=300
```

### Paso 6: Crear Tarea Programada en Windows

```batch
# En CMD como Administrador
cd C:\PST-Backup-Client

# Crear tarea para ejecutarse diariamente a las 10 AM
schtasks /create /tn "PST Backup Client" /tr "python C:\PST-Backup-Client\client\backup_agent\agent.py" /sc daily /st 10:00 /ru SYSTEM
```

Verificar: Panel de Control > Herramientas Administrativas > Programador de tareas

---

## Configuración Inicial

### 1. Crear Usuarios en el Sistema

```bash
# Conectar a la interfaz web en http://servidor:8000

# Crear usuario ADMIN 1
POST /auth/register
{
  "username": "admin1",
  "email": "admin1@friocol.com",
  "password": "Password123!",
  "role": "admin"
}

# Crear usuario ADMIN 2
POST /auth/register
{
  "username": "admin2",
  "email": "admin2@friocol.com",
  "password": "Password123!",
  "role": "admin"
}

# Crear usuarios OPERADOR
POST /auth/register
{
  "username": "operador",
  "email": "operador@friocol.com",
  "password": "Password123!",
  "role": "operator"
}
```

### 2. Registrar Dispositivos

Desde interfaz web o API:

```bash
# Ejemplo: Agregar dispositivos para la primera semana del mes

# Primer lunes - 6 dispositivos
POST /devices
{
  "device_name": "PC-OFICINA-01",
  "device_hostname": "PC-OFICINA-01",
  "username": "usuario1",
  "backup_day": "first_monday",
  "backup_time": "09:00",
  "is_active": true
}

# Primer martes - 6 dispositivos
POST /devices
{
  "device_name": "PC-OFICINA-02",
  "device_hostname": "PC-OFICINA-02",
  "username": "usuario2",
  "backup_day": "first_tuesday",
  "backup_time": "09:30",
  "is_active": true
}

# ... continuar para todos los 35 dispositivos
```

### 3. Programar Tareas Iniciales

```bash
# El sistema automáticamente genera tareas basadas en la configuración
# Verificar en: GET /reports/pending-tasks
```

---

## Uso del Sistema

### Acceso a la Interfaz Web

1. Abrir: http://servidor-central:8000
2. Ingresar credenciales de usuario
3. Navegar por:
   - **Dashboard**: Estadísticas generales
   - **Dispositivos**: Gestionar dispositivos cliente
   - **Tareas**: Ver y gestionar tareas de backup
   - **Reportes**: Historial y estadísticas detalladas

### Operaciones Comunes

#### Ver historial de backups
```
Dashboard > Reportes > Execution History
```

#### Reintento manual de backup fallido
```
Dashboard > Failed Backups > [Botón Reintentar]
```

#### Forzar ejecución inmediata
```
Tasks > [Seleccionar dispositivo] > Manual Execute
```

#### Cambiar programación de dispositivo
```
Devices > [Editar] > Cambiar backup_day y backup_time
```

---

## Solución de Problemas

### El cliente no se conecta al servidor

**Verificar:**
1. Conectividad de red: `ping servidor-central`
2. Puerto disponible: `netstat -an | grep 8000`
3. Firewall: Permitir puerto 8000
4. URL correcta en `.env`

### Backup falla porque Outlook está abierto

**Solución:**
- El cliente intenta cerrar Outlook automáticamente
- Si falla, cerrar manualmente y reintentar desde interfaz web

### Base de datos no se conecta

**Verificar:**
1. SQL Server está corriendo: `Get-Service MSSQLSERVER`
2. Credenciales correctas en `.env`
3. Base de datos existe: `SELECT name FROM sys.databases`

### No llegan notificaciones de email

**Verificar:**
1. Credenciales SMTP correctas en `.env`
2. Puerto SMTP abierto (465 o 587)
3. Logs en `backup_agent.log` o `server.log`

### Logs y Debugging

```bash
# Ver logs del servidor
tail -f project/server/server.log

# Ver logs del cliente
tail -f backup_client.log

# Ver logs en Windows
type %LOCALAPPDATA%\PST-Backup\backup_client.log
```

---

## Soporte

Para problemas o preguntas, contactar al equipo de sistemas: sistemas@friocol.com
