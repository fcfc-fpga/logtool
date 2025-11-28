"""
用户偏好设置路由
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_db, get_current_user_id
from app.schemas.preference import PreferenceUpdate, PreferenceResponse, PreferenceGet
from app.services import PreferenceService


router = APIRouter(prefix="/preferences", tags=["用户偏好"])


class PreferenceRouter:
    """偏好设置路由处理类"""

    @staticmethod
    def get_preference(
        preference_key: str,
        user_id: int = Depends(get_current_user_id),
        db: Session = Depends(get_db)
    ):
        """
        获取指定的偏好设置
        - preference_key: 偏好设置键名
        """
        preference = PreferenceService.get_user_preference(db, user_id, preference_key)

        if not preference:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="偏好设置不存在"
            )

        return PreferenceGet(
            preference_key=preference.preference_key,
            preference_value=preference.preference_value
        )

    @staticmethod
    def update_preference(
        preference_data: PreferenceUpdate,
        user_id: int = Depends(get_current_user_id),
        db: Session = Depends(get_db)
    ):
        """
        更新或创建偏好设置
        - preference_key: 偏好设置键名
        - preference_value: 偏好设置值
        """
        return PreferenceService.update_user_preference(
            db,
            user_id,
            preference_data.preference_key,
            preference_data.preference_value
        )


# 注册路由
router.get("/{preference_key}", response_model=PreferenceGet, summary="获取偏好设置")(PreferenceRouter.get_preference)
router.put("", response_model=PreferenceResponse, summary="更新偏好设置")(PreferenceRouter.update_preference)
