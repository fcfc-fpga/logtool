"""
任务服务
处理任务管理相关业务逻辑
"""
from typing import List, Optional
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.task import Task
from app.schemas.task import TaskCreate, TaskUpdate


class TaskService:
    """任务服务类"""

    @staticmethod
    def create_task(db: Session, user_id: int, task_data: TaskCreate) -> Task:
        """
        创建新任务

        Args:
            db: 数据库会话
            user_id: 用户ID
            task_data: 任务数据

        Returns:
            创建的任务对象

        Raises:
            HTTPException: 任务名已存在
        """
        # 检查任务名是否已存在（全局唯一）
        existing_task = db.query(Task).filter(Task.name == task_data.name).first()
        if existing_task:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="任务名已存在，请使用其他名称"
            )

        # 创建任务
        task = Task(
            user_id=user_id,
            name=task_data.name,
            description=task_data.description
        )

        db.add(task)
        db.commit()
        db.refresh(task)

        return task

    @staticmethod
    def get_user_tasks(db: Session, user_id: int) -> List[Task]:
        """
        获取用户的所有任务

        Args:
            db: 数据库会话
            user_id: 用户ID

        Returns:
            任务列表
        """
        return db.query(Task).filter(Task.user_id == user_id).all()

    @staticmethod
    def get_task_by_id(db: Session, task_id: int, user_id: int) -> Optional[Task]:
        """
        根据ID获取任务

        Args:
            db: 数据库会话
            task_id: 任务ID
            user_id: 用户ID

        Returns:
            任务对象或None
        """
        return db.query(Task).filter(
            Task.id == task_id,
            Task.user_id == user_id
        ).first()

    @staticmethod
    def update_task(
        db: Session,
        task_id: int,
        user_id: int,
        task_data: TaskUpdate
    ) -> Task:
        """
        更新任务

        Args:
            db: 数据库会话
            task_id: 任务ID
            user_id: 用户ID
            task_data: 更新数据

        Returns:
            更新后的任务对象

        Raises:
            HTTPException: 任务不存在或任务名已被使用
        """
        task = TaskService.get_task_by_id(db, task_id, user_id)

        if not task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="任务不存在"
            )

        # 如果要更新名称，检查是否与其他任务冲突
        if task_data.name is not None:
            existing = db.query(Task).filter(
                Task.name == task_data.name,
                Task.id != task_id
            ).first()

            if existing:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="任务名已存在，请使用其他名称"
                )

            task.name = task_data.name

        # 更新描述
        if task_data.description is not None:
            task.description = task_data.description

        db.commit()
        db.refresh(task)

        return task

    @staticmethod
    def delete_task(db: Session, task_id: int, user_id: int) -> None:
        """
        删除任务

        Args:
            db: 数据库会话
            task_id: 任务ID
            user_id: 用户ID

        Raises:
            HTTPException: 任务不存在
        """
        task = TaskService.get_task_by_id(db, task_id, user_id)

        if not task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="任务不存在"
            )

        db.delete(task)
        db.commit()
