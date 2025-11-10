# LogTool - 时间记录管理系统

一个基于FastAPI + Vue 3的现代化时间记录管理系统，支持任务管理和时间统计。

## 技术栈

### 后端
- **FastAPI** - 现代Python Web框架
- **SQLAlchemy** - ORM
- **PostgreSQL** - 数据库
- **JWT** - 身份认证
- **Uvicorn** - ASGI服务器

### 前端
- **Vue 3** - 渐进式JavaScript框架
- **Vite** - 构建工具
- **Axios** - HTTP客户端

## 快速开始（Docker）

### 前置要求
- Docker
- Docker Compose

### 部署步骤

1. **克隆项目**
```bash
git clone <repository-url>
cd logtool
```

2. **配置环境变量**
```bash
cp .env.example .env
# 编辑.env文件，设置数据库密码和JWT密钥
```

3. **启动服务**
```bash
docker-compose up -d
```

4. **访问应用**
- 前端: http://localhost
- 后端API: http://localhost:8000
- API文档: http://localhost:8000/docs

### 停止服务
```bash
docker-compose down
```

## 本地开发

### 后端开发

```bash
cd backend

# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑.env文件

# 启动开发服务器
python main.py
```

### 前端开发

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

## 项目结构

```
logtool/
├── backend/                 # 后端服务
│   ├── app/                # 应用代码（分层架构）
│   │   ├── core/          # 核心配置、安全、依赖
│   │   ├── db/            # 数据库配置和模型
│   │   ├── api/           # API路由
│   │   └── ...            # 其他分层模块
│   ├── main.py            # 应用入口
│   ├── requirements.txt   # Python依赖
│   └── Dockerfile         # Docker配置
├── frontend/               # 前端应用
│   ├── src/
│   │   ├── api/          # API接口封装
│   │   ├── components/   # Vue组件
│   │   ├── views/        # 页面视图
│   │   └── router/       # 路由配置
│   ├── package.json      # Node依赖
│   └── Dockerfile        # Docker配置
├── docker-compose.yml    # Docker编排
└── README.md            # 项目文档
```

## 核心功能

- ✅ 用户认证与授权
- ✅ 任务管理
- ✅ 时间记录
- ✅ 数据统计与汇总
- ✅ 用户偏好设置
- ✅ 管理员功能

## API文档

启动后端服务后，访问 http://localhost:8000/docs 查看自动生成的API文档。

## 环境变量说明

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| DB_HOST | 数据库主机 | postgres |
| DB_PORT | 数据库端口 | 5432 |
| DB_USER | 数据库用户名 | - |
| DB_PASSWORD | 数据库密码 | - |
| DB_NAME | 数据库名称 | - |
| SECRET_KEY | JWT密钥 | - |

## 开发规范

### 后端
- 遵循PEP 8代码规范
- 使用类型提示
- 编写docstring文档

### 前端
- 遵循Vue 3风格指南
- 使用ES6+语法
- 组件化开发

## License

MIT License
