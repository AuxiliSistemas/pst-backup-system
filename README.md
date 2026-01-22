# Sistema de Backup Automatizado de PST

## 📋 Descripción General

Sistema centralizado de gestión y automatización de backups de buzones PST de Outlook para empresas. Permite administrar backups mensuales programados desde un servidor central, con control de 35+ dispositivos cliente, notificaciones por email, reintentos automáticos y monitoreo completo.

## ✨ Características Principales

### Servidor Central
- ✅ API REST con autenticación JWT
- ✅ Base de datos SQL Server con ORM SQLAlchemy
- ✅ Interfaz web de administración
- ✅ Sistema de roles y permisos (Admin/Operador)
- ✅ Historial y estadísticas de ejecuciones
- ✅ Notificaciones por email SMTP
- ✅ Programación inteligente de tareas

### Cliente/Agente
- ✅ Búsqueda automática de múltiples PST por usuario
- ✅ Cierre seguro de Outlook antes de backup
- ✅ Copia completa de archivos PST
- ✅ Reintentos automáticos en caso de fallo
- ✅ Logs detallados de ejecución
- ✅ Sincronización con servidor central

### Características de Programación
- ✅ Programación mensual flexible (1er lunes, martes, etc.)
- ✅ Distribución automática de 35 dispositivos en 5-6 por día
- ✅ Configuración manual de horarios por dispositivo (9 AM - 4 PM)
- ✅ Reintentos automáticos a las 2 horas si falla
- ✅ Reprogramación manual disponible desde interfaz
- ✅ Máximo 3 intentos por backup

## 🏗️ Arquitectura

```
┌─────────────────────────────────────────────────────────┐
│                    SERVIDOR CENTRAL                     │
│  (Linux/Windows con SQL Server + FastAPI)               │
│                                                         │
│  ├─ API REST (FastAPI)                                 │
│  ├─ Base de Datos (SQL Server)                         │
│  ├─ Motor de Tareas (Schedule)                         │
│  ├─ Servicio de Email (SMTP)                           │
│  └─ Interfaz Web (Bootstrap 5)                         │
└─────────────────────────────────────────────────────────┘
                        ▲
                        │ HTTP/REST
                        │
        ┌───────────────┼───────────────┐
        │               │               │
┌──────────────┐ ┌──────────────┐ ┌──────────────┐
│   CLIENTE 1  │ │   CLIENTE 2  │ │   CLIENTE N  │
│ (PC-OFICINA) │ │ (PC-OFICINA) │ │ (PC-OFICINA) │
│              │ │              │ │              │
│ ├─ Executor  │ │ ├─ Executor  │ │ ├─ Executor  │
│ ├─ Agent     │ │ ├─ Agent     │ │ ├─ Agent     │
│ └─ Scheduler │ │ └─ Scheduler │ │ └─ Scheduler │
└──────────────┘ └──────────────┘ └──────────────┘
```

## 📂 Estructura del Proyecto

```
project/
├── server/                 # Servidor central
│   └── app/
│       ├── models/        # Modelos de BD
│       ├── routes/        # Endpoints API
│       ├── services/      # Lógica de negocio
│       ├── database.py    # Configuración SQL
│       ├── schemas.py     # Validaciones Pydantic
│       └── main.py        # Aplicación FastAPI
├── client/                # Cliente para dispositivos
│   └── backup_agent/
│       ├── executor.py    # Ejecutor de backups
│       └── agent.py       # Agente cliente
├── web/                   # Interfaz web
│   ├── static/           # CSS y JavaScript
│   └── templates/        # HTML
├── docs/                 # Documentación
├── requirements.txt      # Dependencias
├── .env.example         # Configuración
└── setup.sh             # Script instalación
```

## 🚀 Quick Start

### 1. Servidor Central

```bash
# Clonar proyecto
git clone <repo> pst-backup-system
cd pst-backup-system

# Instalar dependencias
pip install -r requirements.txt

# Configurar variables
cp .env.example .env
# Editar .env con datos correctos

# Inicializar BD
python setup.py

# Iniciar servidor
python project/server/app/main.py
```

### 2. Cliente en Dispositivo

```bash
# Descargar cliente
# Copiar proyecto a C:\PST-Backup-Client

# Instalar dependencias
pip install -r requirements.txt

# Configurar
# Editar .env con SERVER_URL, DEVICE_ID, etc.

# Crear tarea programada
schtasks /create /tn "PST Backup" /tr "python C:\PST-Backup-Client\agent.py" /sc daily /st 10:00
```

## 🔌 API Endpoints Principales

```
# Autenticación
POST   /auth/login              - Login y obtener token
POST   /auth/register           - Registrar usuario
GET    /auth/me                 - Info usuario actual

# Dispositivos
GET    /devices/                - Listar dispositivos
POST   /devices/                - Crear dispositivo (admin)
PUT    /devices/{id}            - Editar dispositivo (admin)
DELETE /devices/{id}            - Eliminar dispositivo (admin)

# Tareas
GET    /tasks/                  - Listar tareas
POST   /tasks/                  - Crear tarea (admin)
POST   /tasks/{id}/retry        - Reintentar tarea (admin)
POST   /tasks/{id}/manual-execute - Ejecutar manualmente (operator)

# Reportes
GET    /reports/statistics      - Estadísticas generales
GET    /reports/device/{id}/statistics - Estadísticas por dispositivo
GET    /reports/failed-backups  - Backups fallidos
GET    /reports/pending-tasks   - Tareas pendientes
```

## 📊 Base de Datos

### Tablas Principales

- **Devices** - Dispositivos cliente
- **BackupTasks** - Tareas de backup programadas
- **ExecutionLogs** - Registro de ejecuciones
- **Users** - Usuarios del sistema
- **SystemConfig** - Configuración del sistema

## 🔐 Seguridad

- ✅ Autenticación JWT con tokens
- ✅ Hashing de contraseñas con bcrypt
- ✅ Control de acceso por roles (Admin/Operador)
- ✅ Variables de entorno para credenciales
- ✅ HTTPS soportado en producción
- ✅ Validación de entrada Pydantic

## 📧 Notificaciones

Sistema de notificaciones por email configurado:
- ✅ Notificaciones de backup exitoso
- ✅ Alertas de backup fallido
- ✅ Avisos de reintentos
- ✅ Reportes periódicos (opcional)

**Configuración SMTP:**
- Servidor: mailen1.cloudsector.net
- Puerto: 465 (SSL)
- Email: sistemas@friocol.com

## 📈 Monitoreo y Reportes

Dashboard con:
- Estadísticas globales de backups
- Tasa de éxito/fracaso
- Dispositivos activos
- Tareas pendientes
- Backups fallidos recientes
- Historial de ejecuciones por dispositivo

## 🔧 Configuración Personalizada

### Variables de Entorno (.env)

```ini
# Servidor
SERVER_HOST=0.0.0.0
SERVER_PORT=8000

# Base de datos
DB_SERVER=localhost
DB_NAME=PST_Backup
DB_USER=sa
DB_PASSWORD=Password123!

# Email
SMTP_SERVER=mailen1.cloudsector.net
SMTP_PORT=465
NOTIFICATION_EMAIL=sistemas@friocol.com

# Cliente
CLIENT_UPDATE_INTERVAL=300
BACKUP_RETRY_DELAY_MINUTES=120
```

## 🐛 Solución de Problemas

Ver [GUIA_INSTALACION.md](docs/GUIA_INSTALACION.md#solución-de-problemas)

## 📚 Documentación Completa

- [Guía de Instalación](docs/GUIA_INSTALACION.md)
- [Construcción de Ejecutables](docs/BUILD_EXECUTABLE.md)

## 👥 Control de Acceso

### Roles Disponibles

1. **ADMIN** (2 usuarios autorizados)
   - Crear/editar/eliminar dispositivos
   - Gestionar tareas manualmente
   - Ver reportes completos
   - Gestionar usuarios

2. **OPERADOR** (resto de usuarios)
   - Ver dispositivos y tareas
   - Ejecutar backups manualmente
   - Ver reportes limitados

## 📞 Soporte

Para consultas o problemas: sistemas@friocol.com

## 📄 Licencia

Proyecto interno - Friocol S.A.S.

---

**Versión:** 1.0.0
**Fecha:** Enero 2026
**Estado:** Listo para producción
