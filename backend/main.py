"""
LogTool - 时间记录管理系统
FastAPI 后端入口文件
"""
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.core.config import settings
from app.db.init_db import init_db
from app.routers import auth, tasks, time_logs, preferences, admin, summary


# 创建 FastAPI 应用实例
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="时间记录管理系统 API",
    docs_url="/docs",
    redoc_url="/redoc"
)


# CORS 中间件配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 确保上传目录存在
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
os.makedirs(settings.AVATAR_DIR, exist_ok=True)


# 挂载静态文件目录
app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")


# 注册路由
app.include_router(auth.router)
app.include_router(tasks.router)
app.include_router(time_logs.router)
app.include_router(preferences.router)
app.include_router(admin.router)
app.include_router(summary.router)


# 根路径
@app.get("/", tags=["系统"])
def root():
    """API 根路径"""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "redoc": "/redoc"
    }


# 健康检查
@app.get("/health", tags=["系统"])
def health_check():
    """健康检查接口"""
    return {"status": "healthy"}


# 应用启动事件
@app.on_event("startup")
def startup_event():
    """应用启动时执行"""
    print(f"🚀 启动 {settings.APP_NAME} v{settings.APP_VERSION}")
    print(f"📚 API 文档: http://localhost:8000/docs")

    # 初始化数据库
    init_db()


# 应用关闭事件
@app.on_event("shutdown")
def shutdown_event():
    """应用关闭时执行"""
    print(f"👋 {settings.APP_NAME} 已关闭")


# 主函数（用于直接运行）
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )
