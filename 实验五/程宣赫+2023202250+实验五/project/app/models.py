from sqlalchemy import Column, Integer, String, Float, Date, ForeignKey, Enum as SQLEnum, JSON, Text, DateTime
from sqlalchemy.orm import relationship
from .database import Base
from enum import Enum


class Role(str, Enum):
    admin = "admin"
    analyst = "analyst"
    decision_maker = "decision_maker"
    employment_staff = "employment_staff"
    finance_staff = "finance_staff"
    industry_staff = "industry_staff"
    
    
# 用户模型
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(255), unique=True, index=True)
    password = Column(String(255))
    role = Column(SQLEnum(Role), nullable=False)  # 使用 Role 枚举类型
    
    # 根据需求添加权限字段
    permissions = Column(JSON)  # 可以根据实际需要进行修改
    
    reports = relationship("Report", back_populates="author")
    
# 地区数据模型
class Region(Base):
    __tablename__ = "region"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255))

    regiondata = relationship("RegionData", back_populates="region")
    industries = relationship("IndustryData", back_populates="region")
    employment = relationship("EmploymentData", back_populates="region")
    financials = relationship("FinancialData", back_populates="region")
    policies = relationship("PolicyData", back_populates="region")
    reports = relationship("Report", back_populates="region")

class RegionData(Base):
    __tablename__ = "region_data"

    id = Column(Integer, primary_key=True, index=True)
    region_id = Column(Integer, ForeignKey("region.id"))
    year = Column(Integer)
    population = Column(Float)
    land_area = Column(Float)
    urbanization_rate = Column(Float)
    
    region = relationship("Region", back_populates="regiondata")

# 产业数据模型
class IndustryData(Base):
    __tablename__ = "industry_data"

    id = Column(Integer, primary_key=True, index=True)
    region_id = Column(Integer, ForeignKey("region.id"))
    year = Column(Integer)
    primary_industry_investment_growth_rate = Column(Float)
    secondary_industry_investment_growth_rate = Column(Float)
    tertiary_industry_investment_growth_rate = Column(Float)

    region = relationship("Region", back_populates="industries")

# 就业数据模型
class EmploymentData(Base):
    __tablename__ = "employment_data"

    id = Column(Integer, primary_key=True, index=True)
    region_id = Column(Integer, ForeignKey("region.id"))
    year = Column(Integer)
    practitioners_number = Column(Float)
    professional_number = Column(Float)
    unemployed_number = Column(Float)
    new_jobs_number = Column(Float)

    region = relationship("Region", back_populates="employment")

# 财政数据模型
class FinancialData(Base):
    __tablename__ = "financial_data"

    id = Column(Integer, primary_key=True, index=True)
    region_id = Column(Integer, ForeignKey("region.id"))
    year = Column(Integer)
    GDP = Column(Integer)
    primary_industry_GDP = Column(Integer)
    secondary_industry_GDP = Column(Integer)
    tertiary_industry_GDP = Column(Integer)
    
    region = relationship("Region", back_populates="financials")
    
# 政策数据模型
class PolicyData(Base):
    __tablename__ = "policy_data"

    id = Column(Integer, primary_key=True, index=True)
    policy_name = Column(String(255), nullable=False)
    policy_type = Column(String(100), nullable=True)
    region_id = Column(Integer, ForeignKey("region.id"), nullable=False)
    implemented_at = Column(Date, nullable=True)
    summary = Column(Text, nullable=True)  # 用 TEXT，摘要写长一点也没问题

    # 关联到 Region
    region = relationship("Region", back_populates="policies")
    
class ReportStatus(str, Enum):
    unpublished = "unpublished"
    published = "published"
    

class Report(Base):
    __tablename__ = "report"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    content = Column(Text, nullable=False)  # 可以存很多字
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)  # 如果你的用户表不是 users，改成实际表名
    region_id = Column(Integer, ForeignKey("region.id"), nullable=True)
    status = Column(SQLEnum(ReportStatus), nullable=False, default=ReportStatus.unpublished)
    published_at = Column(DateTime, nullable=True)

    # 关系字段（可选，如果你愿意在 User 那边也加 back_populates）
    author = relationship("User", back_populates="reports")
    region = relationship("Region", back_populates="reports")

    
