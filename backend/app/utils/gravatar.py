"""
Gravatar 头像工具类
"""
import hashlib


class GravatarUtil:
    """Gravatar 工具类"""

    @staticmethod
    def get_gravatar_url(email: str, size: int = 200) -> str:
        """
        根据邮箱生成 Gravatar 头像 URL

        Args:
            email: 用户邮箱
            size: 头像大小，默认 200px

        Returns:
            Gravatar URL
        """
        email_hash = hashlib.md5(email.lower().encode('utf-8')).hexdigest()
        return f"https://www.gravatar.com/avatar/{email_hash}?s={size}&d=identicon"
