"""
用户服务
处理用户管理相关业务逻辑
"""
from typing import List, Optional
from fastapi import HTTPException, status, UploadFile
from sqlalchemy.orm import Session
import os
import uuid

from app.models.user import User
from app.core.config import settings


class UserService:
    """用户服务类"""

    @staticmethod
    def get_user_by_id(db: Session, user_id: int) -> Optional[User]:
        """
        根据ID获取用户

        Args:
            db: 数据库会话
            user_id: 用户ID

        Returns:
            用户对象或None
        """
        return db.query(User).filter(User.id == user_id).first()

    @staticmethod
    def get_all_users(db: Session) -> List[User]:
        """
        获取所有用户（管理员功能）

        Args:
            db: 数据库会话

        Returns:
            用户列表
        """
        return db.query(User).all()

    @staticmethod
    def update_user_avatar(db: Session, user_id: int, avatar: UploadFile) -> str:
        """
        更新用户头像

        Args:
            db: 数据库会话
            user_id: 用户ID
            avatar: 上传的头像文件

        Returns:
            新头像URL

        Raises:
            HTTPException: 文件类型或大小不符合要求
        """
        # 验证文件类型
        if not avatar.content_type.startswith("image/"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="文件必须是图片格式"
            )

        # 读取文件内容
        contents = avatar.file.read()

        # 验证文件大小
        if len(contents) > settings.MAX_AVATAR_SIZE:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"文件大小不能超过 {settings.MAX_AVATAR_SIZE / 1024 / 1024}MB"
            )

        # 确保上传目录存在
        os.makedirs(settings.AVATAR_DIR, exist_ok=True)

        # 生成唯一文件名
        file_ext = os.path.splitext(avatar.filename)[1]
        filename = f"{uuid.uuid4()}{file_ext}"
        filepath = os.path.join(settings.AVATAR_DIR, filename)

        # 保存文件
        with open(filepath, "wb") as f:
            f.write(contents)

        # 获取用户
        user = db.query(User).filter(User.id == user_id).first()

        # 删除旧头像（如果不是Gravatar）
        if user.avatar_url and not user.avatar_url.startswith("https://www.gravatar.com"):
            old_filepath = user.avatar_url.lstrip("/")
            if os.path.exists(old_filepath):
                os.remove(old_filepath)

        # 更新用户头像URL
        avatar_url = f"/{filepath}"
        user.avatar_url = avatar_url
        db.commit()

        return avatar_url

    @staticmethod
    def update_user_status(
        db: Session,
        target_user_id: int,
        current_user: User,
        is_active: Optional[bool] = None,
        role: Optional[str] = None
    ) -> None:
        """
        更新用户状态（管理员功能）

        Args:
            db: 数据库会话
            target_user_id: 目标用户ID
            current_user: 当前操作的用户
            is_active: 是否激活
            role: 角色

        Raises:
            HTTPException: 用户不存在或权限不足
        """
        target_user = db.query(User).filter(User.id == target_user_id).first()

        if not target_user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="用户不存在"
            )

        # 更新激活状态
        if is_active is not None:
            target_user.is_active = is_active

        # 更新角色（仅超级管理员可以）
        if role is not None:
            if current_user.role != "super_admin":
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="只有超级管理员可以修改角色"
                )
            target_user.role = role

        db.commit()

    @staticmethod
    def delete_user(db: Session, target_user_id: int, current_user: User) -> None:
        """
        删除用户（管理员功能）

        Args:
            db: 数据库会话
            target_user_id: 目标用户ID
            current_user: 当前操作的用户

        Raises:
            HTTPException: 用户不存在或权限不足
        """
        target_user = db.query(User).filter(User.id == target_user_id).first()

        if not target_user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="用户不存在"
            )

        # 不能删除自己
        if target_user_id == current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="不能删除自己的账号"
            )

        # 不能删除超级管理员
        if target_user.role == "super_admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="不能删除超级管理员"
            )

        # 普通管理员只能删除普通用户
        if current_user.role == "admin" and target_user.role != "user":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="管理员只能删除普通用户"
            )

        # 删除用户（级联删除相关记录）
        db.delete(target_user)
        db.commit()
