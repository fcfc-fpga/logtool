"""
用户偏好设置相关的 Pydantic schemas
"""
from datetime import datetime
from pydantic import BaseModel


class PreferenceBase(BaseModel):
    """偏好设置基础模型"""
    preference_key: str
    preference_value: str


class PreferenceUpdate(PreferenceBase):
    """偏好设置更新模型"""
    pass


class PreferenceResponse(PreferenceBase):
    """偏好设置响应模型"""
    id: int
    updated_at: datetime

    class Config:
        from_attributes = True


class PreferenceGet(BaseModel):
    """偏好设置获取响应"""
    preference_key: str
    preference_value: str
