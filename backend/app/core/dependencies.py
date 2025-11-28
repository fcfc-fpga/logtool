"""
FastAPI 依赖注入
提供数据库会话、当前用户等常用依赖
"""
from typing import Generator
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.core.security import security, decode_access_token
from app.db.session import SessionLocal
from app.models.user import User


class DependencyProvider:
    """依赖注入提供类"""

    @staticmethod
    def create_db_session() -> Generator[Session, None, None]:
        """
        获取数据库会话
        依赖注入，自动管理数据库连接的生命周期
        """
        db = SessionLocal()
        try:
            yield db
        finally:
            db.close()

    @staticmethod
    def extract_user_id_from_token(
        credentials: HTTPAuthorizationCredentials,
        db: Session
    ) -> int:
        """
        从JWT令牌获取当前用户ID
        验证令牌有效性和用户状态
        """
        token = credentials.credentials
        payload = decode_access_token(token)

        user_id: int = payload.get("user_id")
        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="无效的认证凭证"
            )

        # 验证用户存在且激活
        user = db.query(User).filter(User.id == user_id).first()
        if not user or not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="用户不存在或已停用"
            )

        return user_id

    @staticmethod
    def fetch_user_by_id(user_id: int, db: Session) -> User:
        """
        获取当前用户对象
        """
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="用户不存在"
            )
        return user

    @staticmethod
    def check_user_role(current_user: User, required_role: str) -> User:
        """
        检查用户角色权限
        Args:
            current_user: 当前用户
            required_role: 需要的最低角色级别 (user, admin, super_admin)
        """
        role_hierarchy = {
            'user': 0,
            'admin': 1,
            'super_admin': 2
        }

        current_level = role_hierarchy.get(current_user.role, 0)
        required_level = role_hierarchy.get(required_role, 0)

        if current_level < required_level:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="权限不足"
            )

        return current_user


# FastAPI 依赖注入函数（包装类方法以供 Depends 使用）
def get_db() -> Generator[Session, None, None]:
    """获取数据库会话的依赖注入函数"""
    yield from DependencyProvider.create_db_session()


def get_current_user_id(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> int:
    """获取当前用户ID的依赖注入函数"""
    return DependencyProvider.extract_user_id_from_token(credentials, db)


def get_current_user(
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
) -> User:
    """获取当前用户对象的依赖注入函数"""
    return DependencyProvider.fetch_user_by_id(user_id, db)


def require_role(required_role: str):
    """
    角色权限检查装饰器
    Args:
        required_role: 需要的最低角色级别 (user, admin, super_admin)
    """
    def role_checker(current_user: User = Depends(get_current_user)) -> User:
        return DependencyProvider.check_user_role(current_user, required_role)

    return role_checker
