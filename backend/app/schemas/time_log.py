"""
时间记录相关的 Pydantic schemas
"""
from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, Field

from app.schemas.task import TaskResponse


class TimeLogBase(BaseModel):
    """时间记录基础模型"""
    task_id: int
    log_date: date
    start_time: str = Field(..., pattern=r"^([01]\d|2[0-3]):([0-5]\d)$")
    end_time: str = Field(..., pattern=r"^([01]\d|2[0-3]):([0-5]\d)$")
    description: Optional[str] = None
    timezone: str = "UTC"


class TimeLogCreate(TimeLogBase):
    """时间记录创建模型"""
    pass


class TimeLogUpdate(BaseModel):
    """时间记录更新模型"""
    start_time: Optional[str] = Field(None, pattern=r"^([01]\d|2[0-3]):([0-5]\d)$")
    end_time: Optional[str] = Field(None, pattern=r"^([01]\d|2[0-3]):([0-5]\d)$")
    description: Optional[str] = None


class TimeLogResponse(BaseModel):
    """时间记录响应模型"""
    id: int
    task_id: int
    log_date: date
    start_time: str
    end_time: str
    hours: float
    description: Optional[str]
    timezone: str
    created_at: datetime
    task: TaskResponse

    class Config:
        from_attributes = True


class TimeSummary(BaseModel):
    """时间汇总模型"""
    task_id: int
    task_name: str
    total_hours: float
