"""
Email service for sending notifications
"""
import os
import smtplib
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from app.models.models import ExecutionStatusEnum

logger = logging.getLogger(__name__)


class EmailService:
    """Service for sending emails"""
    
    def __init__(self):
        self.smtp_server = os.getenv("SMTP_SERVER", "mailen1.cloudsector.net")
        self.smtp_port = int(os.getenv("SMTP_PORT", "465"))
        self.smtp_username = os.getenv("SMTP_USERNAME", "")
        self.smtp_password = os.getenv("SMTP_PASSWORD", "")
        self.from_email = os.getenv("SMTP_FROM_EMAIL", "sistemas@friocol.com")
        self.notification_email = os.getenv("NOTIFICATION_EMAIL", "sistemas@friocol.com")
    
    def send_backup_notification(
        self,
        device_name: str,
        username: str,
        status: ExecutionStatusEnum,
        error_message: str = None,
        files_backed_up: int = 0,
        total_size_mb: float = 0,
        duration_minutes: float = 0
    ) -> bool:
        """Send backup notification email"""
        try:
            subject = f"PST Backup Notification - {device_name} - {status.upper()}"
            
            # Build email body based on status
            if status == ExecutionStatusEnum.SUCCESS:
                body = self._build_success_email(
                    device_name,
                    username,
                    files_backed_up,
                    total_size_mb,
                    duration_minutes
                )
            elif status == ExecutionStatusEnum.FAILED:
                body = self._build_failure_email(
                    device_name,
                    username,
                    error_message,
                    duration_minutes
                )
            elif status == ExecutionStatusEnum.RETRYING:
                body = self._build_retry_email(
                    device_name,
                    username,
                    error_message
                )
            else:
                body = f"Backup execution status: {status}"
            
            return self._send_email(self.notification_email, subject, body)
        
        except Exception as e:
            logger.error(f"Error sending backup notification: {str(e)}")
            return False
    
    def _build_success_email(self, device_name: str, username: str, files: int, size_mb: float, duration: float) -> str:
        """Build success email body"""
        return f"""
        <html>
        <body style="font-family: Arial, sans-serif;">
            <h2 style="color: green;">✓ Backup Completado Exitosamente</h2>
            <p><strong>Dispositivo:</strong> {device_name}</p>
            <p><strong>Usuario:</strong> {username}</p>
            <p><strong>Archivos respaldados:</strong> {files}</p>
            <p><strong>Tamaño total:</strong> {size_mb:.2f} MB</p>
            <p><strong>Duración:</strong> {duration:.2f} minutos</p>
            <p><strong>Fecha y hora:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            <hr>
            <p><em>Este es un mensaje automático del Sistema de Backup PST</em></p>
        </body>
        </html>
        """
    
    def _build_failure_email(self, device_name: str, username: str, error_msg: str, duration: float) -> str:
        """Build failure email body"""
        return f"""
        <html>
        <body style="font-family: Arial, sans-serif;">
            <h2 style="color: red;">✗ Backup Fallido</h2>
            <p><strong>Dispositivo:</strong> {device_name}</p>
            <p><strong>Usuario:</strong> {username}</p>
            <p><strong>Error:</strong> {error_msg or 'Error desconocido'}</p>
            <p><strong>Duración:</strong> {duration:.2f} minutos</p>
            <p><strong>Fecha y hora:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            <p style="color: red;"><strong>Acción requerida:</strong> Se intentará reintentar el backup automáticamente.</p>
            <hr>
            <p><em>Este es un mensaje automático del Sistema de Backup PST</em></p>
        </body>
        </html>
        """
    
    def _build_retry_email(self, device_name: str, username: str, error_msg: str) -> str:
        """Build retry notification email body"""
        return f"""
        <html>
        <body style="font-family: Arial, sans-serif;">
            <h2 style="color: orange;">⚠ Reintentando Backup</h2>
            <p><strong>Dispositivo:</strong> {device_name}</p>
            <p><strong>Usuario:</strong> {username}</p>
            <p><strong>Error inicial:</strong> {error_msg or 'Error desconocido'}</p>
            <p><strong>Fecha y hora:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            <p><strong>Próximo intento:</strong> En aproximadamente 2 horas</p>
            <hr>
            <p><em>Este es un mensaje automático del Sistema de Backup PST</em></p>
        </body>
        </html>
        """
    
    def _send_email(self, to_email: str, subject: str, body: str) -> bool:
        """Send email via SMTP"""
        try:
            msg = MIMEMultipart("alternative")
            msg["Subject"] = subject
            msg["From"] = self.from_email
            msg["To"] = to_email
            
            # Attach HTML body
            msg.attach(MIMEText(body, "html"))
            
            # Send email
            with smtplib.SMTP_SSL(self.smtp_server, self.smtp_port) as server:
                server.login(self.smtp_username, self.smtp_password)
                server.send_message(msg)
            
            logger.info(f"Email sent successfully to {to_email}")
            return True
        
        except Exception as e:
            logger.error(f"Failed to send email: {str(e)}")
            return False


# Singleton instance
email_service = EmailService()
