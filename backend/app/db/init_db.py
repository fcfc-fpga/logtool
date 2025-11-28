"""
数据库初始化
创建表和默认数据
"""
from sqlalchemy import text
from app.db.base import Base
from app.db.session import engine, SessionLocal
from app.core.security import get_password_hash
from app.models.user import User
from app.utils import GravatarUtil


class DatabaseInitializer:
    """数据库初始化类"""

    @staticmethod
    def create_tables():
        """创建所有数据库表"""
        print("检查数据库表...")
        Base.metadata.create_all(bind=engine)
        print("数据库表检查完成!")

    @staticmethod
    def migrate_datetime_columns():
        """迁移 datetime 列为带时区类型"""
        print("检查 datetime 列时区设置...")
        try:
            with engine.connect() as conn:
                # 需要迁移的表和列
                migrations = [
                    ("users", ["last_login_at", "created_at", "updated_at"]),
                    ("tasks", ["created_at"]),
                    ("time_logs", ["created_at"]),
                    ("user_preferences", ["updated_at"])
                ]

                for table_name, columns in migrations:
                    for column_name in columns:
                        try:
                            # 检查列是否需要迁移
                            result = conn.execute(text(f"""
                                SELECT data_type
                                FROM information_schema.columns
                                WHERE table_name = '{table_name}'
                                AND column_name = '{column_name}'
                            """))
                            row = result.fetchone()

                            if row and 'without time zone' in str(row[0]):
                                print(f"  迁移 {table_name}.{column_name} 为带时区类型...")
                                conn.execute(text(f"""
                                    ALTER TABLE {table_name}
                                    ALTER COLUMN {column_name} TYPE timestamp with time zone
                                    USING {column_name} AT TIME ZONE 'UTC'
                                """))
                                conn.commit()
                        except Exception as e:
                            print(f"  注意: 无法迁移 {table_name}.{column_name}: {e}")
                            continue

                print("Datetime 列迁移完成!")
        except Exception as e:
            print(f"迁移检查失败 (新数据库可忽略): {e}")

    @staticmethod
    def create_default_admin():
        """创建默认超级管理员"""
        db = SessionLocal()
        try:
            admin_exists = db.query(User).filter(User.username == "admin").first()
            if not admin_exists:
                admin = User(
                    username="admin",
                    email="admin@example.com",
                    password_hash=get_password_hash("admin123"),
                    role="super_admin",
                    is_active=True,
                    avatar_url=GravatarUtil.get_gravatar_url("admin@example.com")
                )
                db.add(admin)
                db.commit()
                print("✅ 默认管理员账号已创建 (用户名: admin, 密码: admin123)")
            else:
                # 修复已存在的 admin 状态
                if not admin_exists.is_active:
                    admin_exists.is_active = True
                    db.commit()
                    print("✅ 已修复管理员账号状态")
        finally:
            db.close()


def init_db():
    """初始化数据库"""
    DatabaseInitializer.create_tables()
    DatabaseInitializer.migrate_datetime_columns()
    DatabaseInitializer.create_default_admin()
