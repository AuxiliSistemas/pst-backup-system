"""
Task scheduling and backup management service
"""
import logging
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from calendar import monthcalendar, MONDAY, TUESDAY, WEDNESDAY, THURSDAY, FRIDAY, SATURDAY, SUNDAY
from app.models.models import Device, BackupTask, BackupDayEnum, ExecutionStatusEnum

logger = logging.getLogger(__name__)

# Map day enums to calendar day numbers
DAY_MAP = {
    BackupDayEnum.FIRST_MONDAY: MONDAY,
    BackupDayEnum.FIRST_TUESDAY: TUESDAY,
    BackupDayEnum.FIRST_WEDNESDAY: WEDNESDAY,
    BackupDayEnum.FIRST_THURSDAY: THURSDAY,
    BackupDayEnum.FIRST_FRIDAY: FRIDAY,
    BackupDayEnum.FIRST_SATURDAY: SATURDAY,
    BackupDayEnum.FIRST_SUNDAY: SUNDAY,
}


class TaskScheduler:
    """Service for scheduling backup tasks"""
    
    @staticmethod
    def get_first_day_of_week(year: int, month: int, target_day: int) -> int:
        """
        Get the first occurrence of a day in a given month
        
        Args:
            year: Year
            month: Month (1-12)
            target_day: Calendar day (0=Monday, 6=Sunday)
        
        Returns:
            Day of month (1-31)
        """
        month_calendar = monthcalendar(year, month)
        for week in month_calendar:
            if week[target_day] != 0:
                return week[target_day]
        return None
    
    @staticmethod
    def calculate_next_backup_date(backup_day: BackupDayEnum, backup_time: str) -> datetime:
        """
        Calculate the next backup date based on the backup day configuration
        
        Args:
            backup_day: The backup day enum (e.g., FIRST_MONDAY)
            backup_time: Time in HH:MM format
        
        Returns:
            datetime object for next backup
        """
        now = datetime.now()
        year = now.year
        month = now.month
        
        # Get target day of week
        target_day = DAY_MAP[backup_day]
        
        # Get first occurrence of that day this month
        day_of_month = TaskScheduler.get_first_day_of_week(year, month, target_day)
        
        # Parse time
        hour, minute = map(int, backup_time.split(':'))
        
        # Create datetime for this month
        if day_of_month:
            backup_datetime = datetime(year, month, day_of_month, hour, minute, 0)
            
            # If this date/time has passed, schedule for next month
            if backup_datetime > now:
                return backup_datetime
        
        # Schedule for next month
        if month == 12:
            next_year = year + 1
            next_month = 1
        else:
            next_year = year
            next_month = month + 1
        
        day_of_month = TaskScheduler.get_first_day_of_week(next_year, next_month, target_day)
        return datetime(next_year, next_month, day_of_month, hour, minute, 0)
    
    @staticmethod
    def schedule_backup_tasks(db: Session) -> int:
        """
        Schedule backup tasks for all active devices
        
        Args:
            db: Database session
        
        Returns:
            Number of tasks scheduled
        """
        try:
            tasks_scheduled = 0
            now = datetime.now()
            
            # Get all active devices
            devices = db.query(Device).filter(Device.is_active == True).all()
            
            for device in devices:
                # Check if there's already a pending or running task for today
                existing_task = db.query(BackupTask).filter(
                    BackupTask.device_id == device.id,
                    BackupTask.status.in_([ExecutionStatusEnum.PENDING, ExecutionStatusEnum.RUNNING]),
                    BackupTask.scheduled_for >= now.replace(hour=0, minute=0, second=0, microsecond=0),
                    BackupTask.scheduled_for < now.replace(hour=23, minute=59, second=59, microsecond=999999)
                ).first()
                
                if not existing_task:
                    # Calculate next backup date
                    next_backup = TaskScheduler.calculate_next_backup_date(
                        device.backup_day,
                        device.backup_time
                    )
                    
                    # Create backup task
                    backup_task = BackupTask(
                        device_id=device.id,
                        scheduled_for=next_backup,
                        status=ExecutionStatusEnum.PENDING,
                        attempt_count=0,
                        max_attempts=3
                    )
                    db.add(backup_task)
                    tasks_scheduled += 1
            
            db.commit()
            logger.info(f"Scheduled {tasks_scheduled} backup tasks")
            return tasks_scheduled
        
        except Exception as e:
            logger.error(f"Error scheduling backup tasks: {str(e)}")
            db.rollback()
            return 0
    
    @staticmethod
    def get_pending_tasks(db: Session) -> list:
        """Get pending backup tasks that are due to run"""
        try:
            now = datetime.now()
            pending_tasks = db.query(BackupTask).filter(
                BackupTask.status == ExecutionStatusEnum.PENDING,
                BackupTask.scheduled_for <= now
            ).all()
            
            return pending_tasks
        except Exception as e:
            logger.error(f"Error getting pending tasks: {str(e)}")
            return []
    
    @staticmethod
    def get_retry_tasks(db: Session) -> list:
        """Get tasks that are due for retry"""
        try:
            now = datetime.now()
            retry_tasks = db.query(BackupTask).filter(
                BackupTask.status == ExecutionStatusEnum.RETRYING,
                BackupTask.next_retry_at <= now,
                BackupTask.attempt_count < BackupTask.max_attempts
            ).all()
            
            return retry_tasks
        except Exception as e:
            logger.error(f"Error getting retry tasks: {str(e)}")
            return []
    
    @staticmethod
    def update_task_status(
        db: Session,
        task_id: int,
        status: ExecutionStatusEnum,
        error_message: str = None,
        files_backed_up: int = 0,
        total_size_bytes: int = 0
    ) -> bool:
        """Update backup task status"""
        try:
            task = db.query(BackupTask).filter(BackupTask.id == task_id).first()
            
            if not task:
                return False
            
            task.status = status
            task.error_message = error_message
            task.files_backed_up = files_backed_up
            task.total_size_bytes = total_size_bytes
            task.updated_at = datetime.utcnow()
            
            if status == ExecutionStatusEnum.SUCCESS:
                task.completed_at = datetime.utcnow()
            elif status == ExecutionStatusEnum.RETRYING:
                # Schedule retry in 2 hours
                task.next_retry_at = datetime.utcnow() + timedelta(hours=2)
                task.attempt_count += 1
            
            db.commit()
            return True
        except Exception as e:
            logger.error(f"Error updating task status: {str(e)}")
            db.rollback()
            return False
