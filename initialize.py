#!/usr/bin/env python
"""
Script de inicialización - Crear usuarios y dispositivos de ejemplo
"""
import sys
import os
from pathlib import Path

# Add server to path
sys.path.insert(0, str(Path(__file__).parent / "project" / "server"))

from app.database import SessionLocal, init_db
from app.models.models import User, Device, BackupDayEnum
from app.services.security import hash_password


def create_initial_users():
    """Create initial admin and operator users"""
    print("\n📝 Creando usuarios iniciales...")
    
    db = SessionLocal()
    
    try:
        # Check if users already exist
        admin1 = db.query(User).filter(User.username == "admin1").first()
        if admin1:
            print("✓ Usuarios ya existen")
            return
        
        # Create Admin users (2)
        admin_users = [
            {
                "username": "admin1",
                "email": "admin1@friocol.com",
                "password": "Admin123!",
                "role": "admin"
            },
            {
                "username": "admin2",
                "email": "admin2@friocol.com",
                "password": "Admin123!",
                "role": "admin"
            }
        ]
        
        for admin_data in admin_users:
            user = User(
                username=admin_data["username"],
                email=admin_data["email"],
                hashed_password=hash_password(admin_data["password"]),
                role=admin_data["role"]
            )
            db.add(user)
            print(f"  ✓ Usuario {admin_data['username']} creado (ADMIN)")
        
        # Create Operator user
        operator = User(
            username="operador",
            email="operador@friocol.com",
            hashed_password=hash_password("Operador123!"),
            role="operator"
        )
        db.add(operator)
        print(f"  ✓ Usuario operador creado (OPERATOR)")
        
        db.commit()
        print("✓ Usuarios creados exitosamente\n")
        
    except Exception as e:
        print(f"✗ Error creando usuarios: {str(e)}")
        db.rollback()
    finally:
        db.close()


def create_example_devices():
    """Create example devices"""
    print("📱 Creando dispositivos de ejemplo...")
    
    db = SessionLocal()
    
    try:
        # Check if devices already exist
        existing = db.query(Device).first()
        if existing:
            print("✓ Dispositivos ya existen")
            return
        
        # Device configuration
        days = [
            (BackupDayEnum.FIRST_MONDAY, 6),      # 6 devices
            (BackupDayEnum.FIRST_TUESDAY, 6),     # 6 devices
            (BackupDayEnum.FIRST_WEDNESDAY, 6),   # 6 devices
            (BackupDayEnum.FIRST_THURSDAY, 6),    # 6 devices
            (BackupDayEnum.FIRST_FRIDAY, 5),      # 5 devices
            (BackupDayEnum.FIRST_SATURDAY, 4),    # 4 devices
            (BackupDayEnum.FIRST_SUNDAY, 1),      # 1 device (total 35)
        ]
        
        device_count = 1
        device_id = 1
        base_hour = 9
        
        for day, count in days:
            for i in range(count):
                time_hour = base_hour + (i // 2)
                time_minute = 0 if i % 2 == 0 else 30
                
                device = Device(
                    device_name=f"PC-OFICINA-{device_id:02d}",
                    device_hostname=f"PC-OFICINA-{device_id:02d}",
                    username=f"usuario{device_id}",
                    backup_day=day,
                    backup_time=f"{time_hour:02d}:{time_minute:02d}",
                    is_active=True
                )
                db.add(device)
                print(f"  ✓ {device.device_name} - {day.value} a {device.backup_time}")
                
                device_id += 1
                device_count += 1
        
        db.commit()
        print(f"✓ {device_id - 1} dispositivos creados exitosamente\n")
        
    except Exception as e:
        print(f"✗ Error creando dispositivos: {str(e)}")
        db.rollback()
    finally:
        db.close()


def main():
    """Main initialization"""
    print("\n" + "="*50)
    print("🚀 PST Backup System - Inicialización")
    print("="*50)
    
    try:
        # Initialize database
        print("\n🗄️  Inicializando base de datos...")
        init_db()
        print("✓ Base de datos inicializada")
        
        # Create users
        create_initial_users()
        
        # Create example devices
        create_example_devices()
        
        print("="*50)
        print("✅ Inicialización completada exitosamente")
        print("="*50)
        print("\n📋 Usuarios creados:")
        print("  Admin 1: admin1 / Admin123!")
        print("  Admin 2: admin2 / Admin123!")
        print("  Operador: operador / Operador123!")
        print("\n🌐 Acceder a: http://localhost:8000/docs")
        print("="*50 + "\n")
        
    except Exception as e:
        print(f"\n✗ Error durante inicialización: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
