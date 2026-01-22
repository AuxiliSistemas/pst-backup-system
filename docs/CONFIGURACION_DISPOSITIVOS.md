# Configuración de Dispositivos - Ejemplos

## Distribución recomendada de los 35 dispositivos por semana

### Primera semana del mes (6 dispositivos por día)

#### Primer Lunes - 6 dispositivos
```json
{
  "device_name": "PC-OFICINA-01",
  "device_hostname": "PC-OFICINA-01",
  "username": "usuario1",
  "backup_day": "first_monday",
  "backup_time": "09:00",
  "is_active": true
}
```

#### Primer Martes - 6 dispositivos
```json
{
  "device_name": "PC-OFICINA-07",
  "device_hostname": "PC-OFICINA-07",
  "username": "usuario7",
  "backup_day": "first_tuesday",
  "backup_time": "09:30",
  "is_active": true
}
```

#### Primer Miércoles - 6 dispositivos
```json
{
  "device_name": "PC-OFICINA-13",
  "device_hostname": "PC-OFICINA-13",
  "username": "usuario13",
  "backup_day": "first_wednesday",
  "backup_time": "10:00",
  "is_active": true
}
```

#### Primer Jueves - 6 dispositivos
```json
{
  "device_name": "PC-OFICINA-19",
  "device_hostname": "PC-OFICINA-19",
  "username": "usuario19",
  "backup_day": "first_thursday",
  "backup_time": "10:30",
  "is_active": true
}
```

#### Primer Viernes - 5 dispositivos
```json
{
  "device_name": "PC-OFICINA-25",
  "device_hostname": "PC-OFICINA-25",
  "username": "usuario25",
  "backup_day": "first_friday",
  "backup_time": "11:00",
  "is_active": true
}
```

#### Primer Sábado - 4 dispositivos
```json
{
  "device_name": "PC-OFICINA-30",
  "device_hostname": "PC-OFICINA-30",
  "username": "usuario30",
  "backup_day": "first_saturday",
  "backup_time": "11:30",
  "is_active": true
}
```

#### Primer Domingo - 1 dispositivo
```json
{
  "device_name": "PC-OFICINA-35",
  "device_hostname": "PC-OFICINA-35",
  "username": "usuario35",
  "backup_day": "first_sunday",
  "backup_time": "12:00",
  "is_active": true
}
```

## Total: 35 dispositivos distribuidos equitativamente en la primera semana

## Horarios escalonados

- Lunes: 09:00 AM (primeros dispositivos)
- Martes: 09:30 AM
- Miércoles: 10:00 AM
- Jueves: 10:30 AM
- Viernes: 11:00 AM
- Sábado: 11:30 AM
- Domingo: 12:00 PM

**Nota:** Los horarios pueden ajustarse para distribuir mejor la carga. El rango permitido es de 9:00 AM a 4:00 PM.

## Rutas de carpetas automáticas

### Origen PST (automático):
```
C:\Users\{USERNAME}\Documents\Archivos de Outlook\*.pst
```

### Destino de Backup (automático):
```
C:\Users\{USERNAME}\Nextcloud\{USERNAME}\
```

Donde `{USERNAME}` se reemplaza automáticamente con el nombre de usuario de Windows.

## Configuración por CLI

### Crear dispositivo mediante cURL

```bash
curl -X POST http://servidor:8000/devices \
  -H "Authorization: Bearer {AUTH_TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{
    "device_name": "PC-OFICINA-01",
    "device_hostname": "PC-OFICINA-01",
    "username": "usuario1",
    "backup_day": "first_monday",
    "backup_time": "09:00",
    "is_active": true
  }'
```

### Actualizar dispositivo

```bash
curl -X PUT http://servidor:8000/devices/1 \
  -H "Authorization: Bearer {AUTH_TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{
    "backup_day": "first_tuesday",
    "backup_time": "10:00"
  }'
```

### Eliminar dispositivo

```bash
curl -X DELETE http://servidor:8000/devices/1 \
  -H "Authorization: Bearer {AUTH_TOKEN}"
```

## Valores permitidos para backup_day

- `first_monday` - Primer lunes del mes
- `first_tuesday` - Primer martes del mes
- `first_wednesday` - Primer miércoles del mes
- `first_thursday` - Primer jueves del mes
- `first_friday` - Primer viernes del mes
- `first_saturday` - Primer sábado del mes
- `first_sunday` - Primer domingo del mes

## Formato de backup_time

- Formato: `HH:MM` (24 horas)
- Rango válido: `09:00` a `16:00` (9 AM a 4 PM)
- Ejemplos: `09:00`, `10:30`, `14:45`, `16:00`

---

**Nota importante:** El sistema automáticamente cierra Outlook, realiza el backup de TODOS los archivos `.pst` en la carpeta configurada y luego reabre Outlook.
