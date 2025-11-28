"""
时间记录路由
"""
from typing import List, Optional
from datetime import date
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_db, get_current_user_id
from app.schemas.time_log import TimeLogCreate, TimeLogUpdate, TimeLogResponse, TimeSummary
from app.services import TimeLogService
from app.utils import TimeUtil


router = APIRouter(prefix="/time-logs", tags=["时间记录"])


class TimeLogRouter:
    """时间记录路由处理类"""

    @staticmethod
    def create_new_time_log(
        log_data: TimeLogCreate,
        user_id: int = Depends(get_current_user_id),
        db: Session = Depends(get_db)
    ):
        """
        创建新的时间记录
        - task_id: 任务ID
        - log_date: 日期
        - start_time: 开始时间（HH:MM格式）
        - end_time: 结束时间（HH:MM格式）
        - description: 描述（可选）
        - timezone: 时区（默认UTC）
        """
        time_log = TimeLogService.create_time_log(db, user_id, log_data)

        # 构建响应
        return TimeLogResponse(
            id=time_log.id,
            task_id=time_log.task_id,
            log_date=time_log.log_date,
            start_time=TimeUtil.format_time(time_log.start_time),
            end_time=TimeUtil.format_time(time_log.end_time),
            hours=time_log.hours,
            description=time_log.description,
            timezone=time_log.timezone,
            created_at=time_log.created_at,
            task=time_log.task
        )

    @staticmethod
    def get_time_logs(
        start_date: Optional[date] = Query(None, description="开始日期"),
        end_date: Optional[date] = Query(None, description="结束日期"),
        task_id: Optional[int] = Query(None, description="任务ID"),
        user_id: int = Depends(get_current_user_id),
        db: Session = Depends(get_db)
    ):
        """
        获取时间记录列表
        - 支持按日期范围筛选
        - 支持按任务筛选
        """
        time_logs = TimeLogService.get_user_time_logs(db, user_id, start_date, end_date, task_id)

        # 构建响应列表
        return [
            TimeLogResponse(
                id=log.id,
                task_id=log.task_id,
                log_date=log.log_date,
                start_time=TimeUtil.format_time(log.start_time),
                end_time=TimeUtil.format_time(log.end_time),
                hours=log.hours,
                description=log.description,
                timezone=log.timezone,
                created_at=log.created_at,
                task=log.task
            )
            for log in time_logs
        ]

    @staticmethod
    def update_existing_time_log(
        log_id: int,
        update_data: TimeLogUpdate,
        user_id: int = Depends(get_current_user_id),
        db: Session = Depends(get_db)
    ):
        """
        更新时间记录
        - start_time: 新的开始时间（可选）
        - end_time: 新的结束时间（可选）
        - description: 新的描述（可选）
        """
        time_log = TimeLogService.update_time_log(db, log_id, user_id, update_data)

        return TimeLogResponse(
            id=time_log.id,
            task_id=time_log.task_id,
            log_date=time_log.log_date,
            start_time=TimeUtil.format_time(time_log.start_time),
            end_time=TimeUtil.format_time(time_log.end_time),
            hours=time_log.hours,
            description=time_log.description,
            timezone=time_log.timezone,
            created_at=time_log.created_at,
            task=time_log.task
        )

    @staticmethod
    def delete_existing_time_log(
        log_id: int,
        user_id: int = Depends(get_current_user_id),
        db: Session = Depends(get_db)
    ):
        """删除指定的时间记录"""
        TimeLogService.delete_time_log(db, log_id, user_id)
        return {"message": "时间记录删除成功"}

    @staticmethod
    def get_summary(
        start_date: Optional[date] = Query(None, description="开始日期"),
        end_date: Optional[date] = Query(None, description="结束日期"),
        task_id: Optional[int] = Query(None, description="任务ID"),
        user_id: int = Depends(get_current_user_id),
        db: Session = Depends(get_db)
    ):
        """
        按任务汇总时间
        - 返回每个任务的总时长
        - 支持按日期范围筛选
        """
        return TimeLogService.get_time_summary(db, user_id, start_date, end_date, task_id)


# 注册路由
router.post("", response_model=TimeLogResponse, summary="创建时间记录")(TimeLogRouter.create_new_time_log)
router.get("", response_model=List[TimeLogResponse], summary="获取时间记录列表")(TimeLogRouter.get_time_logs)
router.put("/{log_id}", response_model=TimeLogResponse, summary="更新时间记录")(TimeLogRouter.update_existing_time_log)
router.delete("/{log_id}", summary="删除时间记录")(TimeLogRouter.delete_existing_time_log)
router.get("/summary/by-task", response_model=List[TimeSummary], summary="时间汇总")(TimeLogRouter.get_summary)
