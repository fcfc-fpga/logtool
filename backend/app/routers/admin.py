"""
管理员路由
需要管理员权限
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_db, get_current_user, require_role
from app.models.user import User
from app.schemas.user import UserResponse
from app.services import UserService


router = APIRouter(prefix="/admin", tags=["管理员"])


class AdminRouter:
    """管理员路由处理类"""

    @staticmethod
    def list_all_users(db: Session = Depends(get_db)):
        """
        获取系统中的所有用户
        - 需要管理员权限
        """
        return UserService.get_all_users(db)

    @staticmethod
    def update_user(
        target_user_id: int,
        is_active: Optional[bool] = Query(None, description="是否激活"),
        role: Optional[str] = Query(None, description="用户角色"),
        current_user: User = Depends(require_role("admin")),
        db: Session = Depends(get_db)
    ):
        """
        更新用户状态和角色
        - is_active: 是否激活账号
        - role: 用户角色（user/admin/super_admin，仅超级管理员可修改）
        """
        UserService.update_user_status(db, target_user_id, current_user, is_active, role)
        return {"message": "用户信息更新成功"}

    @staticmethod
    def delete_user_account(
        target_user_id: int,
        current_user: User = Depends(require_role("admin")),
        db: Session = Depends(get_db)
    ):
        """
        删除用户账号
        - 不能删除自己
        - 不能删除超级管理员
        - 普通管理员只能删除普通用户
        """
        UserService.delete_user(db, target_user_id, current_user)
        return {"message": "用户删除成功"}


# 注册路由
router.get(
    "/users",
    response_model=List[UserResponse],
    summary="获取所有用户",
    dependencies=[Depends(require_role("admin"))]
)(AdminRouter.list_all_users)
router.put("/users/{target_user_id}", summary="更新用户状态")(AdminRouter.update_user)
router.delete("/users/{target_user_id}", summary="删除用户")(AdminRouter.delete_user_account)
