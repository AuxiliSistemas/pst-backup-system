"""
Backup task management endpoints
"""
from typing import List
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.models import BackupTask, Device, ExecutionStatusEnum, User
from app.schemas import BackupTaskResponse, BackupTaskCreate
from app.services.security import get_current_admin, get_current_user, get_current_operator
from app.services.scheduler import TaskScheduler

router = APIRouter(prefix="/tasks", tags=["Backup Tasks"])


@router.get("/", response_model=List[BackupTaskResponse])
async def list_backup_tasks(
    device_id: int = None,
    status_filter: ExecutionStatusEnum = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List backup tasks with optional filtering"""
    query = db.query(BackupTask)
    
    if device_id is not None:
        query = query.filter(BackupTask.device_id == device_id)
    
    if status_filter is not None:
        query = query.filter(BackupTask.status == status_filter)
    
    tasks = query.order_by(BackupTask.scheduled_for.desc()).all()
    return tasks


@router.post("/", response_model=BackupTaskResponse)
async def create_backup_task(
    task_data: BackupTaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    """Create a new backup task (admin only)"""
    # Verify device exists
    device = db.query(Device).filter(Device.id == task_data.device_id).first()
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found"
        )
    
    new_task = BackupTask(
        device_id=task_data.device_id,
        scheduled_for=task_data.scheduled_for,
        status=ExecutionStatusEnum.PENDING,
        attempt_count=0,
        max_attempts=3
    )
    
    db.add(new_task)
    db.commit()
    db.refresh(new_task)
    
    return new_task


@router.get("/{task_id}", response_model=BackupTaskResponse)
async def get_backup_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get backup task by ID"""
    task = db.query(BackupTask).filter(BackupTask.id == task_id).first()
    
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    
    return task


@router.post("/{task_id}/retry", response_model=BackupTaskResponse)
async def retry_backup_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    """Manually retry a failed backup task (admin only)"""
    task = db.query(BackupTask).filter(BackupTask.id == task_id).first()
    
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    
    # Allow retry if failed or exceeded attempts
    if task.status not in [ExecutionStatusEnum.FAILED, ExecutionStatusEnum.RETRYING]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Task can only be retried if it failed"
        )
    
    # Reset for retry
    task.status = ExecutionStatusEnum.PENDING
    task.attempt_count = 0
    task.error_message = None
    task.next_retry_at = None
    task.started_at = None
    task.completed_at = None
    
    db.commit()
    db.refresh(task)
    
    return task


@router.post("/{task_id}/manual-execute", response_model=BackupTaskResponse)
async def manually_execute_backup(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_operator)
):
    """Manually trigger backup execution (operator/admin)"""
    task = db.query(BackupTask).filter(BackupTask.id == task_id).first()
    
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    
    # Change status to pending for immediate execution
    task.status = ExecutionStatusEnum.PENDING
    task.scheduled_for = datetime.utcnow()
    task.attempt_count = 0
    
    db.commit()
    db.refresh(task)
    
    return task


@router.post("/device/{device_id}/reschedule")
async def reschedule_device_backup(
    device_id: int,
    new_date: datetime,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    """Reschedule a device's next backup to a specific date (admin only)"""
    device = db.query(Device).filter(Device.id == device_id).first()
    
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found"
        )
    
    # Find or create pending task
    pending_task = db.query(BackupTask).filter(
        BackupTask.device_id == device_id,
        BackupTask.status == ExecutionStatusEnum.PENDING
    ).first()
    
    if pending_task:
        pending_task.scheduled_for = new_date
    else:
        pending_task = BackupTask(
            device_id=device_id,
            scheduled_for=new_date,
            status=ExecutionStatusEnum.PENDING,
            attempt_count=0,
            max_attempts=3
        )
        db.add(pending_task)
    
    db.commit()
    db.refresh(pending_task)
    
    return {
        "message": "Backup rescheduled successfully",
        "task_id": pending_task.id,
        "scheduled_for": pending_task.scheduled_for
    }
