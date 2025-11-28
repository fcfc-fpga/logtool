"""
时间汇总路由（兼容性API）
"""
from typing import List, Optional
from datetime import date
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_db, get_current_user_id
from app.schemas.time_log import TimeSummary
from app.services import TimeLogService


router = APIRouter(tags=["汇总"])


class SummaryRouter:
    """汇总路由处理类"""

    @staticmethod
    def get_summary_report(
        start_date: Optional[date] = Query(None, description="开始日期"),
        end_date: Optional[date] = Query(None, description="结束日期"),
        task_id: Optional[int] = Query(None, description="任务ID"),
        user_id: int = Depends(get_current_user_id),
        db: Session = Depends(get_db)
    ):
        """
        按任务汇总时间（兼容性API）
        - 返回每个任务的总时长
        - 支持按日期范围筛选
        """
        return TimeLogService.get_time_summary(db, user_id, start_date, end_date, task_id)


# 注册路由
router.get("/summary", response_model=List[TimeSummary], summary="时间汇总")(SummaryRouter.get_summary_report)
