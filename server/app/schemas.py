"""
Pydantic schemas for request/response validation
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field
from app.models.models import BackupDayEnum, ExecutionStatusEnum, UserRoleEnum


# Device Schemas
class DeviceCreate(BaseModel):
    """Schema for creating a device"""
    device_name: str = Field(..., min_length=1, max_length=100)
    device_hostname: str = Field(..., min_length=1, max_length=100)
    username: str = Field(..., min_length=1, max_length=100)
    backup_day: BackupDayEnum
    backup_time: str = Field(..., regex=r"^\d{2}:\d{2}$")  # HH:MM format
    is_active: bool = True


class DeviceUpdate(BaseModel):
    """Schema for updating a device"""
    device_name: Optional[str] = None
    backup_day: Optional[BackupDayEnum] = None
    backup_time: Optional[str] = None
    is_active: Optional[bool] = None


class DeviceResponse(BaseModel):
    """Schema for device response"""
    id: int
    device_name: str
    device_hostname: str
    username: str
    backup_day: BackupDayEnum
    backup_time: str
    is_active: bool
    last_seen: datetime
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Backup Task Schemas
class BackupTaskCreate(BaseModel):
    """Schema for creating a backup task"""
    device_id: int
    scheduled_for: datetime


class BackupTaskResponse(BaseModel):
    """Schema for backup task response"""
    id: int
    device_id: int
    scheduled_for: datetime
    status: ExecutionStatusEnum
    attempt_count: int
    max_attempts: int
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    next_retry_at: Optional[datetime]
    error_message: Optional[str]
    files_backed_up: int
    total_size_bytes: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Execution Log Schemas
class ExecutionLogResponse(BaseModel):
    """Schema for execution log response"""
    id: int
    backup_task_id: int
    attempt_number: int
    status: ExecutionStatusEnum
    start_time: datetime
    end_time: Optional[datetime]
    duration_seconds: Optional[int]
    log_message: Optional[str]
    files_processed: int
    files_failed: int
    created_at: datetime

    class Config:
        from_attributes = True


# User Schemas
class UserCreate(BaseModel):
    """Schema for creating a user"""
    username: str = Field(..., min_length=3, max_length=100)
    email: EmailStr
    password: str = Field(..., min_length=8)
    role: UserRoleEnum = UserRoleEnum.OPERATOR


class UserUpdate(BaseModel):
    """Schema for updating a user"""
    email: Optional[EmailStr] = None
    password: Optional[str] = None
    role: Optional[UserRoleEnum] = None
    is_active: Optional[bool] = None


class UserResponse(BaseModel):
    """Schema for user response"""
    id: int
    username: str
    email: str
    role: UserRoleEnum
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Authentication Schemas
class TokenResponse(BaseModel):
    """Schema for token response"""
    access_token: str
    token_type: str = "bearer"


class LoginRequest(BaseModel):
    """Schema for login request"""
    username: str
    password: str


# Statistics Schemas
class BackupStats(BaseModel):
    """Schema for backup statistics"""
    total_devices: int
    active_devices: int
    total_backups: int
    successful_backups: int
    failed_backups: int
    success_rate: float
    average_backup_time_seconds: float


class DeviceStats(BaseModel):
    """Schema for device statistics"""
    device_id: int
    device_name: str
    total_backups: int
    successful_backups: int
    failed_backups: int
    last_backup_status: ExecutionStatusEnum
    last_backup_date: Optional[datetime]
    average_backup_size_mb: float


# System Config Schemas
class SystemConfigResponse(BaseModel):
    """Schema for system configuration response"""
    id: int
    config_key: str
    config_value: str
    description: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
