"""
时间记录服务
处理时间记录相关业务逻辑
"""
from typing import List, Optional
from datetime import date
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models.time_log import TimeLog
from app.models.task import Task
from app.schemas.time_log import TimeLogCreate, TimeLogUpdate, TimeSummary
from app.utils.time_utils import TimeUtil


class TimeLogService:
    """时间记录服务类"""

    @staticmethod
    def create_time_log(db: Session, user_id: int, log_data: TimeLogCreate) -> TimeLog:
        """
        创建时间记录

        Args:
            db: 数据库会话
            user_id: 用户ID
            log_data: 时间记录数据

        Returns:
            创建的时间记录对象

        Raises:
            HTTPException: 任务不存在或时间格式错误
        """
        # 检查任务是否存在且属于当前用户
        task = db.query(Task).filter(
            Task.id == log_data.task_id,
            Task.user_id == user_id
        ).first()

        if not task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="任务不存在"
            )

        # 解析时间字符串
        try:
            start_time = TimeUtil.parse_time_string(log_data.start_time)
            end_time = TimeUtil.parse_time_string(log_data.end_time)
        except ValueError as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(e)
            )

        # 计算时长
        duration = TimeUtil.calculate_duration(start_time, end_time, log_data.log_date)

        # 验证时长合理性
        if duration > 24:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="时长不能超过24小时"
            )

        # 创建时间记录
        time_log = TimeLog(
            user_id=user_id,
            task_id=log_data.task_id,
            log_date=log_data.log_date,
            start_time=start_time,
            end_time=end_time,
            hours=duration,
            description=log_data.description,
            timezone=log_data.timezone
        )

        db.add(time_log)
        db.commit()
        db.refresh(time_log)

        return time_log

    @staticmethod
    def get_user_time_logs(
        db: Session,
        user_id: int,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        task_id: Optional[int] = None
    ) -> List[TimeLog]:
        """
        获取用户的时间记录

        Args:
            db: 数据库会话
            user_id: 用户ID
            start_date: 开始日期（可选）
            end_date: 结束日期（可选）
            task_id: 任务ID（可选）

        Returns:
            时间记录列表
        """
        query = db.query(TimeLog).join(Task).filter(Task.user_id == user_id)

        if start_date:
            query = query.filter(TimeLog.log_date >= start_date)

        if end_date:
            query = query.filter(TimeLog.log_date <= end_date)

        if task_id:
            query = query.filter(TimeLog.task_id == task_id)

        return query.all()

    @staticmethod
    def get_time_log_by_id(db: Session, log_id: int, user_id: int) -> Optional[TimeLog]:
        """
        根据ID获取时间记录

        Args:
            db: 数据库会话
            log_id: 时间记录ID
            user_id: 用户ID

        Returns:
            时间记录对象或None
        """
        return db.query(TimeLog).join(Task).filter(
            TimeLog.id == log_id,
            Task.user_id == user_id
        ).first()

    @staticmethod
    def update_time_log(
        db: Session,
        log_id: int,
        user_id: int,
        update_data: TimeLogUpdate
    ) -> TimeLog:
        """
        更新时间记录

        Args:
            db: 数据库会话
            log_id: 时间记录ID
            user_id: 用户ID
            update_data: 更新数据

        Returns:
            更新后的时间记录对象

        Raises:
            HTTPException: 时间记录不存在或时间格式错误
        """
        time_log = TimeLogService.get_time_log_by_id(db, log_id, user_id)

        if not time_log:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="时间记录不存在"
            )

        # 更新开始时间
        if update_data.start_time:
            try:
                time_log.start_time = TimeUtil.parse_time_string(update_data.start_time)
            except ValueError as e:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"开始时间错误: {str(e)}"
                )

        # 更新结束时间
        if update_data.end_time:
            try:
                time_log.end_time = TimeUtil.parse_time_string(update_data.end_time)
            except ValueError as e:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"结束时间错误: {str(e)}"
                )

        # 重新计算时长
        time_log.hours = TimeUtil.calculate_duration(
            time_log.start_time,
            time_log.end_time,
            time_log.log_date
        )

        # 更新描述
        if update_data.description is not None:
            time_log.description = update_data.description

        db.commit()
        db.refresh(time_log)

        return time_log

    @staticmethod
    def delete_time_log(db: Session, log_id: int, user_id: int) -> None:
        """
        删除时间记录

        Args:
            db: 数据库会话
            log_id: 时间记录ID
            user_id: 用户ID

        Raises:
            HTTPException: 时间记录不存在
        """
        time_log = TimeLogService.get_time_log_by_id(db, log_id, user_id)

        if not time_log:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="时间记录不存在"
            )

        db.delete(time_log)
        db.commit()

    @staticmethod
    def get_time_summary(
        db: Session,
        user_id: int,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        task_id: Optional[int] = None
    ) -> List[TimeSummary]:
        """
        获取时间汇总（按任务）

        Args:
            db: 数据库会话
            user_id: 用户ID
            start_date: 开始日期（可选）
            end_date: 结束日期（可选）
            task_id: 任务ID（可选）

        Returns:
            时间汇总列表
        """
        query = db.query(
            Task.id.label("task_id"),
            Task.name.label("task_name"),
            func.sum(TimeLog.hours).label("total_hours")
        ).join(
            TimeLog, Task.id == TimeLog.task_id
        ).filter(
            Task.user_id == user_id
        )

        if start_date:
            query = query.filter(TimeLog.log_date >= start_date)

        if end_date:
            query = query.filter(TimeLog.log_date <= end_date)

        if task_id:
            query = query.filter(Task.id == task_id)

        query = query.group_by(Task.id, Task.name)
        results = query.all()

        return [
            TimeSummary(
                task_id=r.task_id,
                task_name=r.task_name,
                total_hours=r.total_hours or 0
            )
            for r in results
        ]
