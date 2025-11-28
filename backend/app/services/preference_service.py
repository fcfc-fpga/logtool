"""
用户偏好设置服务
处理用户偏好相关业务逻辑
"""
from typing import Optional
from datetime import datetime, timezone
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.user_preference import UserPreference


class PreferenceService:
    """用户偏好设置服务类"""

    @staticmethod
    def get_user_preference(db: Session, user_id: int, key: str) -> Optional[UserPreference]:
        """
        获取用户偏好设置

        Args:
            db: 数据库会话
            user_id: 用户ID
            key: 偏好设置键

        Returns:
            偏好设置对象或None
        """
        return db.query(UserPreference).filter(
            UserPreference.user_id == user_id,
            UserPreference.preference_key == key
        ).first()

    @staticmethod
    def update_user_preference(
        db: Session,
        user_id: int,
        key: str,
        value: str
    ) -> UserPreference:
        """
        更新或创建用户偏好设置

        Args:
            db: 数据库会话
            user_id: 用户ID
            key: 偏好设置键
            value: 偏好设置值

        Returns:
            偏好设置对象
        """
        preference = PreferenceService.get_user_preference(db, user_id, key)

        if preference:
            # 更新现有偏好
            preference.preference_value = value
            preference.updated_at = datetime.now(timezone.utc)
        else:
            # 创建新偏好
            preference = UserPreference(
                user_id=user_id,
                preference_key=key,
                preference_value=value
            )
            db.add(preference)

        db.commit()
        db.refresh(preference)

        return preference
