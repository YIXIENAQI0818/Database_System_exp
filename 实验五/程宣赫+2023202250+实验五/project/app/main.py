from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .api import users, data, reports
from app.database import SessionLocal
from app import crud, models, schemas
from app.models import Base
from app.database import engine


Base.metadata.create_all(bind=engine)

app = FastAPI()

app.include_router(users.router, prefix="/users", tags=["users"])
app.include_router(data.router, prefix="/data", tags=["data"])
app.include_router(reports.router, prefix="/reports", tags=["reports"])

    
origins = [
    "http://localhost:8080",
    "http://172.17.103.139:8080",
    "http://localhost:5173",
    "http://172.17.103.139:5173",
]


app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,  # 允许的来源
    allow_credentials=True,
    allow_methods=["*"],  # 允许所有方法
    allow_headers=["*"],  # 允许所有头部
)