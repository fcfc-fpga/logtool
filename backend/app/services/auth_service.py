"""
认证服务
处理用户注册、登录等认证相关业务逻辑
"""
from datetime import datetime, timezone
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.user import User
from app.schemas.user import UserCreate, UserLogin
from app.schemas.token import TokenResponse
from app.core.security import verify_password, get_password_hash, create_access_token
from app.utils.gravatar import GravatarUtil


class AuthService:
    """认证服务类"""

    @staticmethod
    def register_user(db: Session, user_data: UserCreate) -> User:
        """
        注册新用户

        Args:
            db: 数据库会话
            user_data: 用户注册数据

        Returns:
            创建的用户对象

        Raises:
            HTTPException: 用户名或邮箱已存在
        """
        # 检查用户名是否已存在
        if db.query(User).filter(User.username == user_data.username).first():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="用户名已被注册"
            )

        # 检查邮箱是否已存在
        if db.query(User).filter(User.email == user_data.email).first():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="邮箱已被注册"
            )

        # 创建新用户
        user = User(
            username=user_data.username,
            email=user_data.email,
            password_hash=get_password_hash(user_data.password),
            avatar_url=GravatarUtil.get_gravatar_url(user_data.email)
        )

        db.add(user)
        db.commit()
        db.refresh(user)

        return user

    @staticmethod
    def login_user(db: Session, credentials: UserLogin) -> TokenResponse:
        """
        用户登录

        Args:
            db: 数据库会话
            credentials: 登录凭证

        Returns:
            Token响应（包含用户信息）

        Raises:
            HTTPException: 用户名或密码错误，或账号被停用
        """
        # 查找用户
        user = db.query(User).filter(User.username == credentials.username).first()

        # 验证用户名和密码
        if not user or not verify_password(credentials.password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="用户名或密码错误"
            )

        # 检查账号是否激活
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="账号已被停用"
            )

        # 更新最后登录时间
        user.last_login_at = datetime.now(timezone.utc)
        db.commit()

        # 创建访问令牌
        access_token = create_access_token(data={"user_id": user.id})

        # 返回响应
        from app.schemas.user import UserResponse
        return TokenResponse(
            access_token=access_token,
            token_type="bearer",
            user=UserResponse.from_orm(user)
        )

    @staticmethod
    def change_user_password(db: Session, user_id: int, old_password: str, new_password: str) -> None:
        """
        修改用户密码

        Args:
            db: 数据库会话
            user_id: 用户ID
            old_password: 旧密码
            new_password: 新密码

        Raises:
            HTTPException: 旧密码错误
        """
        user = db.query(User).filter(User.id == user_id).first()

        if not verify_password(old_password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="旧密码错误"
            )

        user.password_hash = get_password_hash(new_password)
        db.commit()
