"""
Pydantic Schemas
用于请求验证和响应序列化
"""
from app.schemas.user import (
    UserCreate,
    UserLogin,
    UserResponse,
    UserUpdate,
    PasswordChange,
    UserAdminUpdate
)
from app.schemas.token import Token, TokenResponse
from app.schemas.task import TaskCreate, TaskUpdate, TaskResponse
from app.schemas.time_log import (
    TimeLogCreate,
    TimeLogUpdate,
    TimeLogResponse,
    TimeSummary
)
from app.schemas.preference import (
    PreferenceUpdate,
    PreferenceResponse,
    PreferenceGet
)

__all__ = [
    # User
    "UserCreate",
    "UserLogin",
    "UserResponse",
    "UserUpdate",
    "PasswordChange",
    "UserAdminUpdate",
    # Token
    "Token",
    "TokenResponse",
    # Task
    "TaskCreate",
    "TaskUpdate",
    "TaskResponse",
    # TimeLog
    "TimeLogCreate",
    "TimeLogUpdate",
    "TimeLogResponse",
    "TimeSummary",
    # Preference
    "PreferenceUpdate",
    "PreferenceResponse",
    "PreferenceGet",
]
