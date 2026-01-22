"""
Reporting and statistics endpoints
"""
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.models import BackupTask, ExecutionStatusEnum, Device, ExecutionLog, User
from app.schemas import BackupStats, DeviceStats
from app.services.security import get_current_user

router = APIRouter(prefix="/reports", tags=["Reports & Statistics"])


@router.get("/statistics", response_model=BackupStats)
async def get_backup_statistics(
    days: int = 30,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get overall backup statistics"""
    # Calculate date range
    start_date = datetime.utcnow() - timedelta(days=days)
    
    # Get all devices count
    total_devices = db.query(func.count(Device.id)).scalar()
    active_devices = db.query(func.count(Device.id)).filter(Device.is_active == True).scalar()
    
    # Get backup statistics
    all_backups = db.query(BackupTask).filter(BackupTask.created_at >= start_date).all()
    total_backups = len(all_backups)
    
    successful_backups = len([
        t for t in all_backups 
        if t.status == ExecutionStatusEnum.SUCCESS
    ])
    
    failed_backups = len([
        t for t in all_backups 
        if t.status == ExecutionStatusEnum.FAILED
    ])
    
    # Calculate success rate
    success_rate = (
        (successful_backups / total_backups * 100) if total_backups > 0 else 0
    )
    
    # Calculate average backup time
    completed_tasks = [
        t for t in all_backups 
        if t.completed_at and t.started_at
    ]
    
    if completed_tasks:
        total_duration = sum([
            (t.completed_at - t.started_at).total_seconds()
            for t in completed_tasks
        ])
        average_backup_time = total_duration / len(completed_tasks)
    else:
        average_backup_time = 0
    
    return BackupStats(
        total_devices=total_devices,
        active_devices=active_devices,
        total_backups=total_backups,
        successful_backups=successful_backups,
        failed_backups=failed_backups,
        success_rate=success_rate,
        average_backup_time_seconds=average_backup_time
    )


@router.get("/device/{device_id}/statistics", response_model=DeviceStats)
async def get_device_statistics(
    device_id: int,
    days: int = 30,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get statistics for a specific device"""
    device = db.query(Device).filter(Device.id == device_id).first()
    
    if not device:
        return {}
    
    # Calculate date range
    start_date = datetime.utcnow() - timedelta(days=days)
    
    # Get device backups
    backups = db.query(BackupTask).filter(
        BackupTask.device_id == device_id,
        BackupTask.created_at >= start_date
    ).all()
    
    total_backups = len(backups)
    successful_backups = len([b for b in backups if b.status == ExecutionStatusEnum.SUCCESS])
    failed_backups = len([b for b in backups if b.status == ExecutionStatusEnum.FAILED])
    
    # Get last backup
    last_backup = db.query(BackupTask).filter(
        BackupTask.device_id == device_id
    ).order_by(BackupTask.completed_at.desc()).first()
    
    last_backup_status = last_backup.status if last_backup else None
    last_backup_date = last_backup.completed_at if last_backup else None
    
    # Calculate average size
    total_size = sum([b.total_size_bytes for b in backups if b.total_size_bytes])
    average_size_mb = (total_size / len(backups) / 1024 / 1024) if backups else 0
    
    return DeviceStats(
        device_id=device_id,
        device_name=device.device_name,
        total_backups=total_backups,
        successful_backups=successful_backups,
        failed_backups=failed_backups,
        last_backup_status=last_backup_status,
        last_backup_date=last_backup_date,
        average_backup_size_mb=average_size_mb
    )


@router.get("/failed-backups")
async def get_failed_backups(
    days: int = 7,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get list of failed backups in the past N days"""
    start_date = datetime.utcnow() - timedelta(days=days)
    
    failed_tasks = db.query(BackupTask).filter(
        BackupTask.status == ExecutionStatusEnum.FAILED,
        BackupTask.created_at >= start_date
    ).order_by(BackupTask.created_at.desc()).all()
    
    return [
        {
            "id": task.id,
            "device_id": task.device_id,
            "device_name": db.query(Device).filter(Device.id == task.device_id).first().device_name,
            "scheduled_for": task.scheduled_for,
            "error_message": task.error_message,
            "attempt_count": task.attempt_count,
            "created_at": task.created_at
        }
        for task in failed_tasks
    ]


@router.get("/pending-tasks")
async def get_pending_tasks(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get list of pending and scheduled backup tasks"""
    pending_tasks = db.query(BackupTask).filter(
        BackupTask.status.in_([ExecutionStatusEnum.PENDING, ExecutionStatusEnum.RUNNING])
    ).order_by(BackupTask.scheduled_for).all()
    
    return [
        {
            "id": task.id,
            "device_id": task.device_id,
            "device_name": db.query(Device).filter(Device.id == task.device_id).first().device_name,
            "status": task.status,
            "scheduled_for": task.scheduled_for,
            "attempt_count": task.attempt_count,
            "max_attempts": task.max_attempts
        }
        for task in pending_tasks
    ]


@router.get("/execution-history/{task_id}")
async def get_execution_history(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get execution history for a specific task"""
    logs = db.query(ExecutionLog).filter(
        ExecutionLog.backup_task_id == task_id
    ).order_by(ExecutionLog.start_time.desc()).all()
    
    return logs
