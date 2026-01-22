"""
PST Backup Client Agent - Executes backup operations
"""
import os
import sys
import logging
import subprocess
import json
from datetime import datetime
from pathlib import Path
import requests
from typing import Dict, List, Tuple

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('backup_client.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class PSTPythonBackupExecutor:
    """Executes PST backup operations (Python version of PowerShell script)"""
    
    def __init__(self, username: str, source_root: str = None, dest_root: str = None):
        """
        Initialize backup executor
        
        Args:
            username: Windows username
            source_root: Root source path (default: C:\\Users\\{username}\\Documents\\Archivos de Outlook)
            dest_root: Root destination path (default: C:\\Users\\{username}\\Nextcloud)
        """
        self.username = username
        
        if source_root is None:
            self.source_root = f"C:\\Users\\{username}\\Documents\\Archivos de Outlook"
        else:
            self.source_root = source_root
        
        if dest_root is None:
            self.dest_root = f"C:\\Users\\{username}\\Nextcloud\\{username}"
        else:
            self.dest_root = dest_root
        
        self.execution_log = {
            "username": username,
            "start_time": None,
            "end_time": None,
            "status": "pending",
            "error": None,
            "files_processed": 0,
            "files_failed": 0,
            "files_backed_up": [],
            "total_size_bytes": 0
        }
    
    def close_outlook(self) -> bool:
        """Close Outlook safely"""
        try:
            logger.info("Attempting to close Outlook...")
            
            # Check if Outlook is running
            result = subprocess.run(
                ["tasklist"],
                capture_output=True,
                text=True
            )
            
            if "OUTLOOK.EXE" in result.stdout:
                # Close Outlook
                subprocess.run(
                    ["taskkill", "/IM", "OUTLOOK.EXE", "/F"],
                    capture_output=True
                )
                logger.info("Outlook closed successfully")
                
                # Wait for file to be released
                import time
                time.sleep(5)
                return True
            else:
                logger.info("Outlook not running")
                return True
        
        except Exception as e:
            logger.error(f"Error closing Outlook: {str(e)}")
            return False
    
    def open_outlook(self) -> bool:
        """Reopen Outlook"""
        try:
            logger.info("Attempting to reopen Outlook...")
            subprocess.Popen("outlook.exe")
            logger.info("Outlook reopened successfully")
            return True
        
        except Exception as e:
            logger.error(f"Error reopening Outlook: {str(e)}")
            return False
    
    def find_pst_files(self) -> List[Path]:
        """Find all PST files in the source directory"""
        try:
            if not Path(self.source_root).exists():
                logger.error(f"Source directory not found: {self.source_root}")
                self.execution_log["error"] = f"Source directory not found: {self.source_root}"
                return []
            
            pst_files = list(Path(self.source_root).glob("*.pst"))
            logger.info(f"Found {len(pst_files)} PST files")
            
            for pst_file in pst_files:
                logger.info(f"  - {pst_file.name}")
            
            return pst_files
        
        except Exception as e:
            logger.error(f"Error finding PST files: {str(e)}")
            self.execution_log["error"] = f"Error finding PST files: {str(e)}"
            return []
    
    def create_destination_folder(self) -> bool:
        """Create destination folder if it doesn't exist"""
        try:
            dest_path = Path(self.dest_root)
            dest_path.mkdir(parents=True, exist_ok=True)
            logger.info(f"Destination folder ready: {self.dest_root}")
            return True
        
        except Exception as e:
            logger.error(f"Error creating destination folder: {str(e)}")
            self.execution_log["error"] = f"Error creating destination folder: {str(e)}"
            return False
    
    def copy_pst_files(self, pst_files: List[Path]) -> Tuple[int, int, int]:
        """
        Copy PST files to destination
        
        Returns:
            Tuple of (files_backed_up, files_failed, total_size_bytes)
        """
        files_backed_up = 0
        files_failed = 0
        total_size_bytes = 0
        
        for pst_file in pst_files:
            try:
                dest_file = Path(self.dest_root) / pst_file.name
                file_size = pst_file.stat().st_size
                
                logger.info(f"Backing up {pst_file.name} ({file_size / 1024 / 1024:.2f} MB)...")
                
                # Copy file (overwrite if exists)
                import shutil
                shutil.copy2(str(pst_file), str(dest_file))
                
                logger.info(f"Successfully backed up {pst_file.name}")
                
                files_backed_up += 1
                total_size_bytes += file_size
                self.execution_log["files_backed_up"].append({
                    "filename": pst_file.name,
                    "size_bytes": file_size,
                    "backed_up_at": datetime.now().isoformat()
                })
            
            except Exception as e:
                logger.error(f"Error backing up {pst_file.name}: {str(e)}")
                files_failed += 1
                self.execution_log["error"] = f"Error backing up {pst_file.name}: {str(e)}"
        
        return files_backed_up, files_failed, total_size_bytes
    
    def execute_backup(self) -> bool:
        """Execute complete backup process"""
        try:
            self.execution_log["start_time"] = datetime.now().isoformat()
            
            logger.info("=== Starting PST Backup Execution ===")
            logger.info(f"User: {self.username}")
            logger.info(f"Source: {self.source_root}")
            logger.info(f"Destination: {self.dest_root}")
            
            # Step 1: Close Outlook
            if not self.close_outlook():
                self.execution_log["status"] = "failed"
                self.execution_log["end_time"] = datetime.now().isoformat()
                return False
            
            # Step 2: Create destination folder
            if not self.create_destination_folder():
                self.execution_log["status"] = "failed"
                self.execution_log["end_time"] = datetime.now().isoformat()
                return False
            
            # Step 3: Find PST files
            pst_files = self.find_pst_files()
            if not pst_files:
                logger.warning("No PST files found to backup")
                # This might not be an error, just no files
            
            # Step 4: Copy PST files
            files_backed_up, files_failed, total_size = self.copy_pst_files(pst_files)
            
            # Step 5: Reopen Outlook
            self.open_outlook()
            
            # Update execution log
            self.execution_log["files_processed"] = files_backed_up + files_failed
            self.execution_log["files_failed"] = files_failed
            self.execution_log["total_size_bytes"] = total_size
            
            if files_failed == 0 and files_backed_up > 0:
                self.execution_log["status"] = "success"
                logger.info("=== Backup completed successfully ===")
            elif files_failed == 0 and files_backed_up == 0:
                self.execution_log["status"] = "warning"
                logger.warning("=== Backup completed but no files to backup ===")
            else:
                self.execution_log["status"] = "failed"
                logger.error("=== Backup completed with errors ===")
            
            self.execution_log["end_time"] = datetime.now().isoformat()
            return files_failed == 0 or files_backed_up > 0
        
        except Exception as e:
            logger.error(f"Fatal error during backup execution: {str(e)}")
            self.execution_log["status"] = "failed"
            self.execution_log["error"] = str(e)
            self.execution_log["end_time"] = datetime.now().isoformat()
            return False
    
    def get_execution_log(self) -> Dict:
        """Get execution log"""
        return self.execution_log
    
    def save_log_file(self) -> bool:
        """Save execution log to file"""
        try:
            log_filename = f"backup_{self.username}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(log_filename, 'w') as f:
                json.dump(self.execution_log, f, indent=2)
            logger.info(f"Log saved to {log_filename}")
            return True
        except Exception as e:
            logger.error(f"Error saving log file: {str(e)}")
            return False


def main():
    """Main entry point"""
    try:
        # Get username from environment or command line
        if len(sys.argv) > 1:
            username = sys.argv[1]
        else:
            username = os.getenv("USERNAME", "unknown")
        
        # Create executor
        executor = PSTPythonBackupExecutor(username)
        
        # Execute backup
        success = executor.execute_backup()
        
        # Save log
        executor.save_log_file()
        
        # Return appropriate exit code
        sys.exit(0 if success else 1)
    
    except Exception as e:
        logger.error(f"Fatal error: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
