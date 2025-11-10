# LogTool 架构设计

## 系统架构

```
┌─────────────┐      ┌─────────────┐      ┌─────────────┐
│   Browser   │ ───▶ │   Nginx     │ ───▶ │   FastAPI   │
│  (Vue App)  │      │  (Frontend) │      │   Backend   │
└─────────────┘      └─────────────┘      └──────┬──────┘
                                                  │
                                                  ▼
                                          ┌─────────────┐
                                          │ PostgreSQL  │
                                          └─────────────┘
```

## 后端分层架构

采用**简洁实用**的分层设计，遵循FastAPI最佳实践：

```
backend/
├── app/
│   ├── core/           # 核心模块
│   │   ├── config.py       # 配置管理
│   │   ├── security.py     # 认证授权
│   │   └── dependencies.py # 依赖注入
│   │
│   ├── db/             # 数据层
│   │   ├── database.py     # 数据库连接
│   │   └── models.py       # ORM模型
│   │
│   ├── schemas/        # 数据模式（Pydantic）
│   │   ├── user.py         # 用户相关schema
│   │   ├── task.py         # 任务相关schema
│   │   └── timelog.py      # 时间记录schema
│   │
│   ├── services/       # 业务逻辑层
│   │   ├── auth.py         # 认证服务
│   │   ├── task.py         # 任务服务
│   │   └── timelog.py      # 时间记录服务
│   │
│   └── routers/        # API路由层
│       ├── auth.py         # 认证路由
│       ├── tasks.py        # 任务路由
│       ├── timelogs.py     # 时间记录路由
│       └── admin.py        # 管理路由
│
└── main.py            # 应用入口

```

### 分层职责

| 层级 | 职责 | 示例 |
|------|------|------|
| **Routers** | HTTP请求处理、参数验证 | `@router.get("/tasks")` |
| **Services** | 业务逻辑、事务管理 | `create_task(db, user_id, data)` |
| **Models** | 数据模型、数据库操作 | `class Task(Base)` |
| **Schemas** | 请求/响应格式定义 | `class TaskCreate(BaseModel)` |
| **Core** | 全局配置、工具函数 | `get_current_user()` |

## 前端架构

采用Vue 3 Composition API + 模块化设计：

```
frontend/
├── src/
│   ├── api/           # API封装层
│   │   └── index.js       # 统一API接口
│   │
│   ├── components/    # 可复用组件
│   │   ├── TimePicker.vue
│   │   ├── Toast.vue
│   │   └── ...
│   │
│   ├── views/         # 页面视图
│   │   ├── TimeLog.vue    # 时间记录页
│   │   ├── Tasks.vue      # 任务管理页
│   │   └── ...
│   │
│   ├── router/        # 路由配置
│   │   └── index.js
│   │
│   ├── App.vue        # 根组件
│   └── main.js        # 入口文件
│
└── package.json
```

## 数据流

### 请求流程

1. **用户操作** → Vue组件
2. **API调用** → `api/index.js`
3. **HTTP请求** → FastAPI Router
4. **业务处理** → Service层
5. **数据操作** → SQLAlchemy Model
6. **数据库** → PostgreSQL

### 响应流程

1. **数据库查询** → ORM Model
2. **数据转换** → Pydantic Schema
3. **JSON响应** → FastAPI Router
4. **数据接收** → Axios
5. **状态更新** → Vue Reactive Data
6. **UI渲染** → Vue Component

## 认证机制

```
┌──────────┐          ┌──────────┐
│  Client  │          │  Server  │
└────┬─────┘          └─────┬────┘
     │                      │
     │  1. Login (username  │
     │     + password)      │
     ├─────────────────────▶│
     │                      │
     │  2. JWT Token        │
     │◀─────────────────────┤
     │                      │
     │  3. API Request      │
     │     + Bearer Token   │
     ├─────────────────────▶│
     │                      │
     │  4. Verify Token &   │
     │     Return Data      │
     │◀─────────────────────┤
     │                      │
```

## 部署架构（Docker）

```
docker-compose.yml
├── postgres (容器)
│   └── Volume: postgres_data
│
├── backend (容器)
│   ├── Port: 8000
│   └── Volume: backend_uploads
│
└── frontend (容器)
    ├── Port: 80 (Nginx)
    └── 反向代理 /api → backend:8000
```

## 设计原则

1. **单一职责** - 每个模块只负责一个功能
2. **依赖注入** - 使用FastAPI的Depends机制
3. **接口分离** - 前后端通过RESTful API通信
4. **配置分离** - 环境配置通过.env管理
5. **容器化** - 使用Docker实现一致性部署

## 扩展性考虑

- **水平扩展**: 通过Docker Compose scale扩展后端实例
- **缓存层**: 可添加Redis用于会话和缓存
- **消息队列**: 可添加Celery处理异步任务
- **负载均衡**: 可添加Nginx upstream配置
