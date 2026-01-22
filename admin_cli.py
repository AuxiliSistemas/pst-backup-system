#!/usr/bin/env python
"""
Script de administración del sistema PST Backup
"""
import sys
import os
from pathlib import Path
import requests
import json

# Configuration
SERVER_URL = "http://localhost:8000"


class AdminClient:
    """Client for system administration"""
    
    def __init__(self, username: str, password: str):
        self.server_url = SERVER_URL
        self.token = None
        self.authenticate(username, password)
    
    def authenticate(self, username: str, password: str):
        """Authenticate with server"""
        try:
            response = requests.post(
                f"{self.server_url}/auth/login",
                json={"username": username, "password": password},
                timeout=10
            )
            if response.status_code == 200:
                self.token = response.json()["access_token"]
                print(f"✓ Autenticado como {username}")
            else:
                print(f"✗ Error de autenticación: {response.status_code}")
                sys.exit(1)
        except Exception as e:
            print(f"✗ Error conectando al servidor: {str(e)}")
            sys.exit(1)
    
    def get_headers(self):
        """Get auth headers"""
        return {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json"
        }
    
    def list_devices(self):
        """List all devices"""
        try:
            response = requests.get(
                f"{self.server_url}/devices/",
                headers=self.get_headers()
            )
            if response.status_code == 200:
                devices = response.json()
                print(f"\n📱 Total de dispositivos: {len(devices)}\n")
                for device in devices:
                    status = "✓ Activo" if device["is_active"] else "✗ Inactivo"
                    print(f"  {device['device_name']:20} | {device['backup_day']:20} | {device['backup_time']} | {status}")
            else:
                print(f"✗ Error: {response.status_code}")
        except Exception as e:
            print(f"✗ Error: {str(e)}")
    
    def add_device(self, name: str, hostname: str, username: str, day: str, time: str):
        """Add new device"""
        try:
            data = {
                "device_name": name,
                "device_hostname": hostname,
                "username": username,
                "backup_day": day,
                "backup_time": time,
                "is_active": True
            }
            
            response = requests.post(
                f"{self.server_url}/devices/",
                headers=self.get_headers(),
                json=data
            )
            
            if response.status_code == 200:
                print(f"✓ Dispositivo {name} creado exitosamente")
            else:
                print(f"✗ Error: {response.text}")
        except Exception as e:
            print(f"✗ Error: {str(e)}")
    
    def get_statistics(self):
        """Get system statistics"""
        try:
            response = requests.get(
                f"{self.server_url}/reports/statistics",
                headers=self.get_headers()
            )
            
            if response.status_code == 200:
                stats = response.json()
                print(f"\n📊 Estadísticas del Sistema:\n")
                print(f"  Dispositivos totales: {stats['total_devices']}")
                print(f"  Dispositivos activos: {stats['active_devices']}")
                print(f"  Total de backups: {stats['total_backups']}")
                print(f"  Backups exitosos: {stats['successful_backups']}")
                print(f"  Backups fallidos: {stats['failed_backups']}")
                print(f"  Tasa de éxito: {stats['success_rate']:.1f}%")
                print(f"  Tiempo promedio: {stats['average_backup_time_seconds']:.0f} segundos\n")
            else:
                print(f"✗ Error: {response.status_code}")
        except Exception as e:
            print(f"✗ Error: {str(e)}")
    
    def get_pending_tasks(self):
        """Get pending tasks"""
        try:
            response = requests.get(
                f"{self.server_url}/reports/pending-tasks",
                headers=self.get_headers()
            )
            
            if response.status_code == 200:
                tasks = response.json()
                print(f"\n📋 Tareas Pendientes: {len(tasks)}\n")
                for task in tasks:
                    print(f"  {task['device_name']:20} | {task['status']:10} | Intento: {task['attempt_count']}/{task['max_attempts']}")
                print()
            else:
                print(f"✗ Error: {response.status_code}")
        except Exception as e:
            print(f"✗ Error: {str(e)}")
    
    def get_failed_backups(self, days: int = 7):
        """Get failed backups"""
        try:
            response = requests.get(
                f"{self.server_url}/reports/failed-backups?days={days}",
                headers=self.get_headers()
            )
            
            if response.status_code == 200:
                backups = response.json()
                print(f"\n❌ Backups Fallidos (últimos {days} días): {len(backups)}\n")
                for backup in backups:
                    print(f"  {backup['device_name']:20} | {backup['error_message'][:40]}")
                print()
            else:
                print(f"✗ Error: {response.status_code}")
        except Exception as e:
            print(f"✗ Error: {str(e)}")


def show_menu():
    """Show main menu"""
    print("\n" + "="*50)
    print("🔧 PST Backup System - Herramienta de Administración")
    print("="*50)
    print("\nOpciones:")
    print("  1. Listar dispositivos")
    print("  2. Agregar dispositivo")
    print("  3. Ver estadísticas")
    print("  4. Ver tareas pendientes")
    print("  5. Ver backups fallidos")
    print("  0. Salir")
    print("="*50)


def main():
    """Main menu loop"""
    # Authenticate
    print("\n🔐 Autenticación requerida")
    username = input("Usuario: ")
    password = input("Contraseña: ")
    
    client = AdminClient(username, password)
    
    while True:
        show_menu()
        option = input("\nSeleccione opción: ")
        
        if option == "1":
            client.list_devices()
        
        elif option == "2":
            print("\n➕ Agregar nuevo dispositivo")
            name = input("Nombre del dispositivo: ")
            hostname = input("Hostname: ")
            user = input("Usuario Windows: ")
            day = input("Día (first_monday, first_tuesday, etc.): ")
            time = input("Hora (HH:MM): ")
            client.add_device(name, hostname, user, day, time)
        
        elif option == "3":
            client.get_statistics()
        
        elif option == "4":
            client.get_pending_tasks()
        
        elif option == "5":
            days = input("Últimos cuantos días? (default 7): ")
            days = int(days) if days.isdigit() else 7
            client.get_failed_backups(days)
        
        elif option == "0":
            print("\n👋 Adiós\n")
            break
        
        else:
            print("\n✗ Opción no válida")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Operación cancelada\n")
        sys.exit(0)
