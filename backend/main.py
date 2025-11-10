from fastapi import FastAPI, HTTPException, Depends, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer
from fastapi.security.http import HTTPAuthorizationCredentials
from fastapi.staticfiles import StaticFiles
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Date, Time, Float, ForeignKey, Boolean, func, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session, relationship
from pydantic import BaseModel
from typing import List, Optional
from datetime import date, datetime, time, timedelta, timezone
from jose import JWTError, jwt
from passlib.context import CryptContext
import hashlib
import os
import uuid
from dotenv import load_dotenv
import pytz

load_dotenv()

# Configuration
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_NAME = os.getenv("DB_NAME")
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-change-this-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_HOURS = 24  # 24 hours for simplicity

# Validate required environment variables
required_vars = {"DB_HOST": DB_HOST, "DB_USER": DB_USER, "DB_PASSWORD": DB_PASSWORD, "DB_NAME": DB_NAME}
missing_vars = [key for key, value in required_vars.items() if not value]
if missing_vars:
    raise ValueError(f"Missing required environment variables: {', '.join(missing_vars)}")

# Database setup
DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Security
security = HTTPBearer()

# Database Models
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(100), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    avatar_url = Column(String(500), nullable=True)
    role = Column(String(20), default="user", nullable=False)  # user, admin, super_admin
    is_active = Column(Boolean, default=True, nullable=False)
    last_login_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    tasks = relationship("Task", back_populates="user", cascade="all, delete-orphan")
    time_logs = relationship("TimeLog", back_populates="user", cascade="all, delete-orphan")

class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    name = Column(String(200), nullable=False, unique=True, index=True)
    description = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    user = relationship("User", back_populates="tasks")
    time_logs = relationship("TimeLog", back_populates="task", cascade="all, delete-orphan")

class TimeLog(Base):
    __tablename__ = "time_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    task_id = Column(Integer, ForeignKey("tasks.id"), nullable=False, index=True)
    log_date = Column(Date, nullable=False)
    start_time = Column(Time, nullable=False)
    end_time = Column(Time, nullable=False)
    hours = Column(Float, nullable=False)
    description = Column(String, nullable=True)
    timezone = Column(String, default="UTC")
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    user = relationship("User", back_populates="time_logs")
    task = relationship("Task", back_populates="time_logs")

class UserPreference(Base):
    __tablename__ = "user_preferences"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    preference_key = Column(String, nullable=False, index=True)
    preference_value = Column(String, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

# Create tables if they don't exist (不删除现有数据)
print("Checking database tables...")
Base.metadata.create_all(bind=engine)
print("Database tables ready!")

# Migrate existing timestamp columns to include timezone
print("Checking datetime column timezone settings...")
try:
    with engine.connect() as conn:
        # List of tables and their datetime columns that need timezone
        migrations = [
            ("users", ["last_login_at", "created_at", "updated_at"]),
            ("tasks", ["created_at"]),
            ("time_logs", ["created_at"]),
            ("user_preferences", ["updated_at"])
        ]

        for table_name, columns in migrations:
            for column_name in columns:
                try:
                    # Check if column exists and needs migration
                    result = conn.execute(text(f"""
                        SELECT data_type
                        FROM information_schema.columns
                        WHERE table_name = '{table_name}'
                        AND column_name = '{column_name}'
                    """))
                    row = result.fetchone()

                    if row and 'without time zone' in str(row[0]):
                        print(f"  Migrating {table_name}.{column_name} to timestamp with time zone...")
                        conn.execute(text(f"""
                            ALTER TABLE {table_name}
                            ALTER COLUMN {column_name} TYPE timestamp with time zone
                            USING {column_name} AT TIME ZONE 'UTC'
                        """))
                        conn.commit()
                except Exception as e:
                    print(f"  Note: Could not migrate {table_name}.{column_name}: {e}")
                    continue

        print("Datetime column migration complete!")
except Exception as e:
    print(f"Migration check failed (this is ok for new databases): {e}")

# Pydantic Models
class UserRegister(BaseModel):
    username: str
    email: str
    password: str

class UserLogin(BaseModel):
    username: str
    password: str

class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    avatar_url: Optional[str]
    role: str
    is_active: bool
    last_login_at: Optional[datetime]
    created_at: datetime

    class Config:
        from_attributes = True

class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse

class PasswordChange(BaseModel):
    old_password: str
    new_password: str

# Task Models
class TaskCreate(BaseModel):
    name: str
    description: Optional[str] = None

class TaskUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None

class TaskResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True

# TimeLog Models
class TimeLogCreate(BaseModel):
    task_id: int
    log_date: date
    start_time: str
    end_time: str
    description: Optional[str] = None
    timezone: str = "UTC"

class TimeLogUpdate(BaseModel):
    start_time: Optional[str] = None
    end_time: Optional[str] = None
    description: Optional[str] = None

class TimeLogResponse(BaseModel):
    id: int
    task_id: int
    log_date: date
    start_time: str
    end_time: str
    hours: float
    description: Optional[str]
    timezone: str
    created_at: datetime
    task: TaskResponse

    class Config:
        from_attributes = True

class TimeSummary(BaseModel):
    task_id: int
    task_name: str
    total_hours: float

class PreferenceUpdate(BaseModel):
    preference_key: str
    preference_value: str

class PreferenceResponse(BaseModel):
    id: int
    preference_key: str
    preference_value: str
    updated_at: datetime

    class Config:
        from_attributes = True

# Utility functions
def get_gravatar_url(email: str, size: int = 200) -> str:
    """Generate Gravatar URL from email"""
    email_hash = hashlib.md5(email.lower().encode('utf-8')).hexdigest()
    return f"https://www.gravatar.com/avatar/{email_hash}?s={size}&d=identicon"

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(hours=ACCESS_TOKEN_EXPIRE_HOURS)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def get_current_user_id(credentials: HTTPAuthorizationCredentials = Depends(security), db: Session = Depends(lambda: SessionLocal())) -> int:
    """Get current user ID from JWT token"""
    try:
        token = credentials.credentials
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: int = payload.get("user_id")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid authentication credentials")

        # Verify user exists and is active
        user = db.query(User).filter(User.id == user_id).first()
        if not user or not user.is_active:
            raise HTTPException(status_code=401, detail="User not found or inactive")

        return user_id
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid authentication credentials")
    finally:
        db.close()

def require_role(required_role: str):
    """Dependency to check user role"""
    def check_role(user_id: int = Depends(get_current_user_id)):
        db = SessionLocal()
        try:
            user = db.query(User).filter(User.id == user_id).first()
            role_hierarchy = {'user': 0, 'admin': 1, 'super_admin': 2}
            if role_hierarchy.get(user.role, 0) < role_hierarchy.get(required_role, 0):
                raise HTTPException(status_code=403, detail="Insufficient permissions")
            return user_id
        finally:
            db.close()
    return check_role

# Database dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# FastAPI App
app = FastAPI(title="Time Logging Tool")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create uploads directory for avatars
os.makedirs("uploads/avatars", exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# Create default super admin user
def create_default_admin():
    db = SessionLocal()
    try:
        admin_exists = db.query(User).filter(User.username == "admin").first()
        if not admin_exists:
            admin = User(
                username="admin",
                email="admin@example.com",
                password_hash=pwd_context.hash("admin123"),
                role="super_admin",
                is_active=True,
                avatar_url=get_gravatar_url("admin@example.com")
            )
            db.add(admin)
            db.commit()
            print("✅ Default admin user created (username: admin, password: admin123)")
        else:
            # 如果admin已存在但状态不对，修复它
            if not admin_exists.is_active:
                admin_exists.is_active = True
                db.commit()
                print("✅ Fixed admin user status")
    finally:
        db.close()

create_default_admin()

# Auth Routes
@app.post("/auth/register", response_model=UserResponse)
def register(user_data: UserRegister, db: Session = Depends(get_db)):
    # Check if username exists
    if db.query(User).filter(User.username == user_data.username).first():
        raise HTTPException(status_code=400, detail="Username already registered")

    # Check if email exists
    if db.query(User).filter(User.email == user_data.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")

    # Create new user
    user = User(
        username=user_data.username,
        email=user_data.email,
        password_hash=get_password_hash(user_data.password),
        avatar_url=get_gravatar_url(user_data.email)
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return user

@app.post("/auth/login", response_model=TokenResponse)
def login(credentials: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == credentials.username).first()

    if not user or not verify_password(credentials.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Incorrect username or password")

    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account is inactive")

    # Update last login
    user.last_login_at = datetime.now(timezone.utc)
    db.commit()

    # Create access token
    access_token = create_access_token(data={"user_id": user.id})

    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        user=UserResponse.from_orm(user)
    )

@app.get("/auth/me", response_model=UserResponse)
def get_current_user(user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    return user

@app.put("/auth/password")
def change_password(
    password_data: PasswordChange,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == user_id).first()

    if not verify_password(password_data.old_password, user.password_hash):
        raise HTTPException(status_code=400, detail="Incorrect password")

    user.password_hash = get_password_hash(password_data.new_password)
    db.commit()

    return {"message": "Password changed successfully"}

@app.post("/auth/avatar")
async def upload_avatar(
    avatar: UploadFile = File(...),
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    # Validate file type
    if not avatar.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image")

    # Read and validate file size (2MB max)
    contents = await avatar.read()
    if len(contents) > 2 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="File size cannot exceed 2MB")

    # Generate unique filename
    file_ext = os.path.splitext(avatar.filename)[1]
    filename = f"{uuid.uuid4()}{file_ext}"
    filepath = f"uploads/avatars/{filename}"

    # Save file
    with open(filepath, "wb") as f:
        f.write(contents)

    # Update user avatar
    user = db.query(User).filter(User.id == user_id).first()

    # Delete old avatar if exists and not Gravatar
    if user.avatar_url and not user.avatar_url.startswith("https://www.gravatar.com"):
        old_filepath = user.avatar_url
        if os.path.exists(old_filepath):
            os.remove(old_filepath)

    user.avatar_url = f"/{filepath}"
    db.commit()

    return {"avatar_url": user.avatar_url}

# Task Routes
@app.post("/tasks", response_model=TaskResponse)
def create_task(
    task: TaskCreate,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    # Check if task name already exists (全局唯一)
    existing = db.query(Task).filter(Task.name == task.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="任务名已存在，请使用其他名称")

    db_task = Task(**task.dict(), user_id=user_id)
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task

@app.get("/tasks", response_model=List[TaskResponse])
def get_tasks(
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    tasks = db.query(Task).filter(Task.user_id == user_id).all()
    return tasks

@app.get("/tasks/{task_id}", response_model=TaskResponse)
def get_task(task_id: int, user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    task = db.query(Task).filter(Task.id == task_id, Task.user_id == user_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    return task

@app.put("/tasks/{task_id}", response_model=TaskResponse)
def update_task(
    task_id: int,
    task_update: TaskUpdate,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    task = db.query(Task).filter(Task.id == task_id, Task.user_id == user_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")

    if task_update.name is not None:
        # Check if new name already exists
        existing = db.query(Task).filter(Task.name == task_update.name, Task.id != task_id).first()
        if existing:
            raise HTTPException(status_code=400, detail="任务名已存在，请使用其他名称")
        task.name = task_update.name

    if task_update.description is not None:
        task.description = task_update.description

    db.commit()
    db.refresh(task)
    return task

@app.delete("/tasks/{task_id}")
def delete_task(task_id: int, user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    task = db.query(Task).filter(Task.id == task_id, Task.user_id == user_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    db.delete(task)
    db.commit()
    return {"message": "任务删除成功"}

# TimeLog Routes
@app.post("/time-logs", response_model=TimeLogResponse)
def create_time_log(
    time_log: TimeLogCreate,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    # Check if task exists and belongs to user
    task = db.query(Task).filter(
        Task.id == time_log.task_id,
        Task.user_id == user_id
    ).first()
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")

    # Parse time strings
    try:
        start_time_obj = datetime.strptime(time_log.start_time, "%H:%M").time()
        end_time_obj = datetime.strptime(time_log.end_time, "%H:%M").time()
    except ValueError:
        raise HTTPException(status_code=400, detail="时间格式错误，请使用 HH:MM 格式")

    # Calculate duration
    start_dt = datetime.combine(time_log.log_date, start_time_obj)
    end_dt = datetime.combine(time_log.log_date, end_time_obj)

    if end_dt <= start_dt:
        end_dt += timedelta(days=1)

    duration = (end_dt - start_dt).total_seconds() / 3600

    if duration > 24:
        raise HTTPException(status_code=400, detail="时长不能超过24小时")

    db_time_log = TimeLog(
        user_id=user_id,
        task_id=time_log.task_id,
        log_date=time_log.log_date,
        start_time=start_time_obj,
        end_time=end_time_obj,
        hours=round(duration, 2),
        description=time_log.description,
        timezone=time_log.timezone
    )

    db.add(db_time_log)
    db.commit()
    db.refresh(db_time_log)

    return TimeLogResponse(
        id=db_time_log.id,
        task_id=db_time_log.task_id,
        log_date=db_time_log.log_date,
        start_time=db_time_log.start_time.strftime("%H:%M"),
        end_time=db_time_log.end_time.strftime("%H:%M"),
        hours=db_time_log.hours,
        description=db_time_log.description,
        timezone=db_time_log.timezone,
        created_at=db_time_log.created_at,
        task=task
    )

@app.get("/time-logs", response_model=List[TimeLogResponse])
def get_time_logs(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    task_id: Optional[int] = None,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    query = db.query(TimeLog).join(Task).filter(Task.user_id == user_id)

    if start_date:
        query = query.filter(TimeLog.log_date >= start_date)
    if end_date:
        query = query.filter(TimeLog.log_date <= end_date)
    if task_id:
        query = query.filter(TimeLog.task_id == task_id)

    time_logs = query.all()

    results = []
    for log in time_logs:
        results.append(TimeLogResponse(
            id=log.id,
            task_id=log.task_id,
            log_date=log.log_date,
            start_time=log.start_time.strftime("%H:%M"),
            end_time=log.end_time.strftime("%H:%M"),
            hours=log.hours,
            description=log.description,
            timezone=log.timezone,
            created_at=log.created_at,
            task=log.task
        ))

    return results

@app.put("/time-logs/{log_id}", response_model=TimeLogResponse)
def update_time_log(
    log_id: int,
    update_data: TimeLogUpdate,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    time_log = db.query(TimeLog).join(Task).filter(
        TimeLog.id == log_id,
        Task.user_id == user_id
    ).first()
    if not time_log:
        raise HTTPException(status_code=404, detail="时间记录不存在")

    if update_data.start_time:
        try:
            time_log.start_time = datetime.strptime(update_data.start_time, "%H:%M").time()
        except ValueError:
            raise HTTPException(status_code=400, detail="开始时间格式错误，请使用 HH:MM 格式")

    if update_data.end_time:
        try:
            time_log.end_time = datetime.strptime(update_data.end_time, "%H:%M").time()
        except ValueError:
            raise HTTPException(status_code=400, detail="结束时间格式错误，请使用 HH:MM 格式")

    # Recalculate hours
    start_dt = datetime.combine(time_log.log_date, time_log.start_time)
    end_dt = datetime.combine(time_log.log_date, time_log.end_time)

    if end_dt <= start_dt:
        end_dt += timedelta(days=1)

    duration = (end_dt - start_dt).total_seconds() / 3600
    time_log.hours = round(duration, 2)

    if update_data.description is not None:
        time_log.description = update_data.description

    db.commit()
    db.refresh(time_log)

    return TimeLogResponse(
        id=time_log.id,
        task_id=time_log.task_id,
        log_date=time_log.log_date,
        start_time=time_log.start_time.strftime("%H:%M"),
        end_time=time_log.end_time.strftime("%H:%M"),
        hours=time_log.hours,
        description=time_log.description,
        timezone=time_log.timezone,
        created_at=time_log.created_at,
        task=time_log.task
    )

@app.delete("/time-logs/{log_id}")
def delete_time_log(log_id: int, user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    time_log = db.query(TimeLog).join(Task).filter(
        TimeLog.id == log_id,
        Task.user_id == user_id
    ).first()
    if not time_log:
        raise HTTPException(status_code=404, detail="时间记录不存在")
    db.delete(time_log)
    db.commit()
    return {"message": "时间记录删除成功"}

@app.get("/summary", response_model=List[TimeSummary])
def get_time_summary(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    task_id: Optional[int] = None,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """按任务汇总时间"""
    query = db.query(
        Task.id.label("task_id"),
        Task.name.label("task_name"),
        func.sum(TimeLog.hours).label("total_hours")
    ).join(TimeLog, Task.id == TimeLog.task_id
    ).filter(Task.user_id == user_id)

    if start_date:
        query = query.filter(TimeLog.log_date >= start_date)
    if end_date:
        query = query.filter(TimeLog.log_date <= end_date)
    if task_id:
        query = query.filter(Task.id == task_id)

    query = query.group_by(Task.id, Task.name)
    results = query.all()

    return [
        TimeSummary(task_id=r.task_id, task_name=r.task_name, total_hours=r.total_hours or 0)
        for r in results
    ]

@app.get("/preferences/{preference_key}")
def get_preference(
    preference_key: str,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    pref = db.query(UserPreference).filter(
        UserPreference.user_id == user_id,
        UserPreference.preference_key == preference_key
    ).first()

    if not pref:
        raise HTTPException(status_code=404, detail="Preference not found")

    return {"preference_key": pref.preference_key, "preference_value": pref.preference_value}

@app.put("/preferences", response_model=PreferenceResponse)
def update_preference(
    preference: PreferenceUpdate,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    pref = db.query(UserPreference).filter(
        UserPreference.user_id == user_id,
        UserPreference.preference_key == preference.preference_key
    ).first()

    if pref:
        pref.preference_value = preference.preference_value
        pref.updated_at = datetime.now(timezone.utc)
    else:
        pref = UserPreference(
            user_id=user_id,
            preference_key=preference.preference_key,
            preference_value=preference.preference_value
        )
        db.add(pref)

    db.commit()
    db.refresh(pref)
    return pref

# Admin Routes
@app.get("/admin/users", response_model=List[UserResponse])
def get_all_users(user_id: int = Depends(require_role("admin")), db: Session = Depends(get_db)):
    users = db.query(User).all()
    return users

@app.put("/admin/users/{target_user_id}")
def update_user(
    target_user_id: int,
    is_active: Optional[bool] = None,
    role: Optional[str] = None,
    user_id: int = Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    target_user = db.query(User).filter(User.id == target_user_id).first()
    if not target_user:
        raise HTTPException(status_code=404, detail="User not found")

    if is_active is not None:
        target_user.is_active = is_active

    if role is not None:
        # Only super_admin can change roles
        current_user = db.query(User).filter(User.id == user_id).first()
        if current_user.role != "super_admin":
            raise HTTPException(status_code=403, detail="Only super admin can change roles")
        target_user.role = role

    db.commit()
    return {"message": "User updated successfully"}

@app.delete("/admin/users/{target_user_id}")
def delete_user(
    target_user_id: int,
    user_id: int = Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    # Get current user and target user
    current_user = db.query(User).filter(User.id == user_id).first()
    target_user = db.query(User).filter(User.id == target_user_id).first()

    if not target_user:
        raise HTTPException(status_code=404, detail="用户不存在")

    # Cannot delete yourself
    if target_user_id == user_id:
        raise HTTPException(status_code=403, detail="不能删除自己的账号")

    # Cannot delete super_admin (only super_admin can manage other super_admins)
    if target_user.role == "super_admin":
        raise HTTPException(status_code=403, detail="不能删除超级管理员")

    # Admin can only delete regular users
    if current_user.role == "admin" and target_user.role != "user":
        raise HTTPException(status_code=403, detail="管理员只能删除普通用户")

    # Super admin can delete regular users and admins (but not super_admins, checked above)
    # Admin can only delete regular users (checked above)

    # Delete user (cascade will handle related records)
    db.delete(target_user)
    db.commit()

    return {"message": "用户删除成功"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
