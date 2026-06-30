from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

SQLALCHEMY_DATABASE_URL = "mysql+pymysql://myuser:mypassword@localhost/mydatabase"

# 创建数据库引擎    
engine = create_engine(SQLALCHEMY_DATABASE_URL, echo=True)

# 创建SessionLocal类
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 基类，用于定义模型
Base = declarative_base()

Base.metadata.create_all(bind=engine)
