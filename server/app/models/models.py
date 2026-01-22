"""
Database models for PST Backup System
"""
from datetime import datetime
from sqlalchemy import Column, String, Integer, DateTime, Boolean, Text, ForeignKey, Enum as SQLEnum
from sqlalchemy.ext.declarative import declarative_base
from enum import Enum

Base = declarative_base()


class BackupDayEnum(str, Enum):
    """Enum for backup schedule days"""
    FIRST_MONDAY = "first_monday"
    FIRST_TUESDAY = "first_tuesday"
    FIRST_WEDNESDAY = "first_wednesday"
    FIRST_THURSDAY = "first_thursday"
    FIRST_FRIDAY = "first_friday"
    FIRST_SATURDAY = "first_saturday"
    FIRST_SUNDAY = "first_sunday"


class ExecutionStatusEnum(str, Enum):
    """Enum for execution status"""
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    RETRYING = "retrying"


class UserRoleEnum(str, Enum):
    """Enum for user roles"""
    ADMIN = "admin"
    OPERATOR = "operator"


class Device(Base):
    """Device/Client model"""
    __tablename__ = "Devices"
    
    id = Column(Integer, primary_key=True)
    device_name = Column(String(100), unique=True, nullable=False)
    device_hostname = Column(String(100), nullable=False)
    username = Column(String(100), nullable=False)
    backup_day = Column(SQLEnum(BackupDayEnum), nullable=False)
    backup_time = Column(String(5), nullable=False)  # Format: HH:MM
    is_active = Column(Boolean, default=True)
    last_seen = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<Device {self.device_name}>"


class BackupTask(Base):
    """Backup task model"""
    __tablename__ = "BackupTasks"
    
    id = Column(Integer, primary_key=True)
    device_id = Column(Integer, ForeignKey('Devices.id'), nullable=False)
    scheduled_for = Column(DateTime, nullable=False)
    status = Column(SQLEnum(ExecutionStatusEnum), default=ExecutionStatusEnum.PENDING)
    attempt_count = Column(Integer, default=0)
    max_attempts = Column(Integer, default=3)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    next_retry_at = Column(DateTime, nullable=True)
    error_message = Column(Text, nullable=True)
    files_backed_up = Column(Integer, default=0)
    total_size_bytes = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<BackupTask device_id={self.device_id} status={self.status}>"


class ExecutionLog(Base):
    """Execution log model"""
    __tablename__ = "ExecutionLogs"
    
    id = Column(Integer, primary_key=True)
    backup_task_id = Column(Integer, ForeignKey('BackupTasks.id'), nullable=False)
    attempt_number = Column(Integer, nullable=False)
    status = Column(SQLEnum(ExecutionStatusEnum), nullable=False)
    start_time = Column(DateTime, default=datetime.utcnow)
    end_time = Column(DateTime, nullable=True)
    duration_seconds = Column(Integer, nullable=True)
    log_message = Column(Text, nullable=True)
    files_processed = Column(Integer, default=0)
    files_failed = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<ExecutionLog backup_task_id={self.backup_task_id} status={self.status}>"


class User(Base):
    """User account model"""
    __tablename__ = "Users"
    
    id = Column(Integer, primary_key=True)
    username = Column(String(100), unique=True, nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(SQLEnum(UserRoleEnum), default=UserRoleEnum.OPERATOR)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<User {self.username}>"


class SystemConfig(Base):
    """System configuration model"""
    __tablename__ = "SystemConfig"
    
    id = Column(Integer, primary_key=True)
    config_key = Column(String(100), unique=True, nullable=False)
    config_value = Column(Text, nullable=False)
    description = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<SystemConfig {self.config_key}>"
