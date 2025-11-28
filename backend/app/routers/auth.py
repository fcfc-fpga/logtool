"""
认证相关路由
包括注册、登录、密码修改、头像上传等
"""
from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy.orm import Session

from app.core.dependencies import get_db, get_current_user_id
from app.schemas.user import UserCreate, UserLogin, UserResponse, PasswordChange
from app.schemas.token import TokenResponse
from app.services import AuthService, UserService


router = APIRouter(prefix="/auth", tags=["认证"])


class AuthRouter:
    """认证路由处理类"""

    @staticmethod
    def register(user_data: UserCreate, db: Session = Depends(get_db)):
        """
        用户注册
        - username: 用户名（3-50字符）
        - email: 邮箱地址
        - password: 密码（至少6字符）
        """
        return AuthService.register_user(db, user_data)

    @staticmethod
    def login(credentials: UserLogin, db: Session = Depends(get_db)):
        """
        用户登录
        - username: 用户名
        - password: 密码
        """
        return AuthService.login_user(db, credentials)

    @staticmethod
    def get_current_user_info(
        user_id: int = Depends(get_current_user_id),
        db: Session = Depends(get_db)
    ):
        """获取当前登录用户的信息"""
        return UserService.get_user_by_id(db, user_id)

    @staticmethod
    def change_password(
        password_data: PasswordChange,
        user_id: int = Depends(get_current_user_id),
        db: Session = Depends(get_db)
    ):
        """
        修改当前用户密码
        - old_password: 旧密码
        - new_password: 新密码（至少6字符）
        """
        AuthService.change_user_password(db, user_id, password_data.old_password, password_data.new_password)
        return {"message": "密码修改成功"}

    @staticmethod
    async def upload_avatar(
        avatar: UploadFile = File(...),
        user_id: int = Depends(get_current_user_id),
        db: Session = Depends(get_db)
    ):
        """
        上传用户头像
        - 支持的格式：图片文件
        - 最大大小：2MB
        """
        avatar_url = UserService.update_user_avatar(db, user_id, avatar)
        return {"avatar_url": avatar_url}


# 注册路由
router.post("/register", response_model=UserResponse, summary="用户注册")(AuthRouter.register)
router.post("/login", response_model=TokenResponse, summary="用户登录")(AuthRouter.login)
router.get("/me", response_model=UserResponse, summary="获取当前用户信息")(AuthRouter.get_current_user_info)
router.put("/password", summary="修改密码")(AuthRouter.change_password)
router.post("/avatar", summary="上传头像")(AuthRouter.upload_avatar)
