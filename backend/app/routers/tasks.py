"""
任务管理路由
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.dependencies import get_db, get_current_user_id
from app.schemas.task import TaskCreate, TaskUpdate, TaskResponse
from app.services import TaskService


router = APIRouter(prefix="/tasks", tags=["任务管理"])


class TaskRouter:
    """任务路由处理类"""

    @staticmethod
    def create_new_task(
        task_data: TaskCreate,
        user_id: int = Depends(get_current_user_id),
        db: Session = Depends(get_db)
    ):
        """
        创建新任务
        - name: 任务名称（全局唯一）
        - description: 任务描述（可选）
        """
        return TaskService.create_task(db, user_id, task_data)

    @staticmethod
    def get_tasks(
        user_id: int = Depends(get_current_user_id),
        db: Session = Depends(get_db)
    ):
        """获取当前用户的所有任务"""
        return TaskService.get_user_tasks(db, user_id)

    @staticmethod
    def get_task(
        task_id: int,
        user_id: int = Depends(get_current_user_id),
        db: Session = Depends(get_db)
    ):
        """获取指定任务的详细信息"""
        task = TaskService.get_task_by_id(db, task_id, user_id)
        if not task:
            raise HTTPException(status_code=404, detail="任务不存在")
        return task

    @staticmethod
    def update_existing_task(
        task_id: int,
        task_data: TaskUpdate,
        user_id: int = Depends(get_current_user_id),
        db: Session = Depends(get_db)
    ):
        """
        更新任务信息
        - name: 新的任务名称（可选）
        - description: 新的任务描述（可选）
        """
        return TaskService.update_task(db, task_id, user_id, task_data)

    @staticmethod
    def delete_existing_task(
        task_id: int,
        user_id: int = Depends(get_current_user_id),
        db: Session = Depends(get_db)
    ):
        """删除指定任务（级联删除相关时间记录）"""
        TaskService.delete_task(db, task_id, user_id)
        return {"message": "任务删除成功"}


# 注册路由
router.post("", response_model=TaskResponse, summary="创建任务")(TaskRouter.create_new_task)
router.get("", response_model=List[TaskResponse], summary="获取任务列表")(TaskRouter.get_tasks)
router.get("/{task_id}", response_model=TaskResponse, summary="获取任务详情")(TaskRouter.get_task)
router.put("/{task_id}", response_model=TaskResponse, summary="更新任务")(TaskRouter.update_existing_task)
router.delete("/{task_id}", summary="删除任务")(TaskRouter.delete_existing_task)
