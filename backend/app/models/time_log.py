"""
时间记录模型
"""
from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Float, Date, Time, DateTime, ForeignKey
from sqlalchemy.orm import relationship

from app.db.base import Base


class TimeLog(Base):
    """时间记录表"""
    __tablename__ = "time_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    task_id = Column(Integer, ForeignKey("tasks.id"), nullable=False, index=True)
    log_date = Column(Date, nullable=False)
    start_time = Column(Time, nullable=False)
    end_time = Column(Time, nullable=False)
    hours = Column(Float, nullable=False)
    description = Column(String, nullable=True)
    timezone = Column(String, default="UTC")
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    # 关系
    user = relationship("User", back_populates="time_logs")
    task = relationship("Task", back_populates="time_logs")

    def __repr__(self):
        return f"<TimeLog(id={self.id}, task_id={self.task_id}, date={self.log_date}, hours={self.hours})>"
