"""
Token 相关的 Pydantic schemas
"""
from pydantic import BaseModel
from app.schemas.user import UserResponse


class Token(BaseModel):
    """访问令牌"""
    access_token: str
    token_type: str = "bearer"


class TokenResponse(BaseModel):
    """登录响应（包含用户信息）"""
    access_token: str
    token_type: str = "bearer"
    user: UserResponse
