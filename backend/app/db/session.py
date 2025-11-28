"""
数据库会话配置
创建 SQLAlchemy engine 和 session maker
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import settings

# 创建数据库引擎
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,  # 连接池预检
    pool_size=10,  # 连接池大小
    max_overflow=20,  # 超出连接池大小的最大连接数
)

# 创建会话工厂
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)
