"""
PST Backup Client Agent - Communicates with server and manages scheduled backups
"""
import os
import sys
import logging
import json
import time
import requests
from datetime import datetime
from pathlib import Path
import schedule
from backup_agent.executor import PSTPythonBackupExecutor
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('backup_agent.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class BackupAgent:
    """Client agent for backup execution and server communication"""
    
    def __init__(self):
        """Initialize backup agent"""
        self.server_url = os.getenv("SERVER_URL", "http://localhost:8000")
        self.device_id = os.getenv("DEVICE_ID")
        self.device_name = os.getenv("DEVICE_NAME", "unknown")
        self.username = os.getenv("USERNAME", "unknown")
        self.api_token = None
        self.update_interval = int(os.getenv("CLIENT_UPDATE_INTERVAL", "300"))  # 5 minutes
        self.current_task_id = None
        
        logger.info(f"Backup Agent initialized - Device: {self.device_name}, User: {self.username}")
    
    def authenticate(self, username: str, password: str) -> bool:
        """Authenticate with server"""
        try:
            login_url = f"{self.server_url}/auth/login"
            response = requests.post(
                login_url,
                json={"username": username, "password": password},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                self.api_token = data["access_token"]
                logger.info("Successfully authenticated with server")
                return True
            else:
                logger.error(f"Authentication failed: {response.status_code}")
                return False
        
        except Exception as e:
            logger.error(f"Error authenticating with server: {str(e)}")
            return False
    
    def get_auth_headers(self) -> dict:
        """Get authorization headers for API requests"""
        return {
            "Authorization": f"Bearer {self.api_token}"
        }
    
    def check_pending_tasks(self) -> list:
        """Check if there are pending backup tasks for this device"""
        try:
            headers = self.get_auth_headers()
            url = f"{self.server_url}/tasks?device_id={self.device_id}&status_filter=pending"
            
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                tasks = response.json()
                logger.info(f"Found {len(tasks)} pending tasks")
                return tasks
            else:
                logger.error(f"Error checking tasks: {response.status_code}")
                return []
        
        except Exception as e:
            logger.error(f"Error checking pending tasks: {str(e)}")
            return []
    
    def execute_backup_task(self, task_id: int) -> bool:
        """Execute a backup task"""
        try:
            logger.info(f"=== Starting backup task {task_id} ===")
            
            # Update task status to running
            self.update_task_status(task_id, "running")
            
            # Create and execute backup
            executor = PSTPythonBackupExecutor(self.username)
            success = executor.execute_backup()
            
            # Get execution log
            execution_log = executor.get_execution_log()
            
            # Update server with results
            if success:
                self.update_task_status(
                    task_id,
                    "success",
                    files_backed_up=execution_log["files_processed"],
                    total_size_bytes=execution_log["total_size_bytes"]
                )
                logger.info(f"Backup task {task_id} completed successfully")
            else:
                error_msg = execution_log.get("error", "Unknown error")
                self.update_task_status(
                    task_id,
                    "failed",
                    error_message=error_msg
                )
                logger.error(f"Backup task {task_id} failed: {error_msg}")
            
            # Save local log
            executor.save_log_file()
            
            return success
        
        except Exception as e:
            logger.error(f"Error executing backup task {task_id}: {str(e)}")
            self.update_task_status(task_id, "failed", error_message=str(e))
            return False
    
    def update_task_status(
        self,
        task_id: int,
        status: str,
        error_message: str = None,
        files_backed_up: int = 0,
        total_size_bytes: int = 0
    ) -> bool:
        """Update task status on server"""
        try:
            headers = self.get_auth_headers()
            url = f"{self.server_url}/tasks/{task_id}"
            
            data = {
                "status": status,
                "error_message": error_message,
                "files_backed_up": files_backed_up,
                "total_size_bytes": total_size_bytes
            }
            
            response = requests.put(url, json=data, headers=headers, timeout=10)
            
            if response.status_code == 200:
                logger.info(f"Task {task_id} status updated to {status}")
                return True
            else:
                logger.error(f"Error updating task status: {response.status_code}")
                return False
        
        except Exception as e:
            logger.error(f"Error updating task status: {str(e)}")
            return False
    
    def report_device_status(self) -> bool:
        """Report device status to server"""
        try:
            headers = self.get_auth_headers()
            url = f"{self.server_url}/devices/{self.device_id}"
            
            data = {
                "last_seen": datetime.now().isoformat()
            }
            
            response = requests.put(url, json=data, headers=headers, timeout=10)
            
            if response.status_code == 200:
                logger.debug("Device status reported")
                return True
            else:
                logger.warning(f"Error reporting device status: {response.status_code}")
                return False
        
        except Exception as e:
            logger.error(f"Error reporting device status: {str(e)}")
            return False
    
    def main_loop(self):
        """Main agent loop"""
        logger.info("Starting backup agent main loop")
        
        # Schedule periodic tasks
        schedule.every(self.update_interval).seconds.do(self.report_device_status)
        schedule.every(60).seconds.do(self.check_and_execute_tasks)
        
        # Main loop
        try:
            while True:
                schedule.run_pending()
                time.sleep(1)
        
        except KeyboardInterrupt:
            logger.info("Backup agent stopped")
    
    def check_and_execute_tasks(self):
        """Check for pending tasks and execute them"""
        try:
            pending_tasks = self.check_pending_tasks()
            
            for task in pending_tasks:
                task_id = task["id"]
                logger.info(f"Executing pending task {task_id}")
                self.execute_backup_task(task_id)
        
        except Exception as e:
            logger.error(f"Error in check and execute tasks: {str(e)}")


def main():
    """Main entry point"""
    try:
        # Get credentials
        username = input("Enter server username: ")
        password = input("Enter server password: ")
        
        # Create agent
        agent = BackupAgent()
        
        # Authenticate
        if not agent.authenticate(username, password):
            logger.error("Failed to authenticate with server")
            sys.exit(1)
        
        # Start main loop
        agent.main_loop()
    
    except Exception as e:
        logger.error(f"Fatal error: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
