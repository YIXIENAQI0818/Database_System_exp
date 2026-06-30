from pydantic import BaseModel
from sqlalchemy import JSON
from typing import List
from enum import Enum
from datetime import date, datetime
from typing import Optional


class Role(str, Enum):
    admin = "admin"
    analyst = "analyst"
    decision_maker = "decision_maker"
    employment_staff = "employment_staff"
    finance_staff = "finance_staff"
    industry_staff = "industry_staff"

# 用户创建请求的数据模型
class UserCreate(BaseModel):
    username: str
    password: str
    role: Role 

    class Config:
        use_enum_values = True  # 让枚举类型的值直接作为字符串处理
        
# 用户登录请求的数据模型
class UserLogin(BaseModel):
    username: str
    password: str

# 用户响应数据模型（返回的数据）
class UserResponse(BaseModel):
    id: int
    username: str
    role: Role
    permissions: List[str]

    class Config:
        orm_mode = True  # 使模型支持 ORM 模式
        
class Region(BaseModel):
    id: int
    name: str
    
    class Config:
        orm_mode = True
        
class RegionData(BaseModel):
    id: int
    region_id: int
    year: int
    population: float
    land_area: float
    urbanization_rate: float
    
    class Config:
        orm_mode = True

# 产业数据模型
class IndustryData(BaseModel):
    id: int
    region_id: int
    year: int
    primary_industry_investment_growth_rate: float
    secondary_industry_investment_growth_rate: float
    tertiary_industry_investment_growth_rate: float

    class Config:
        orm_mode = True

# 就业数据模型
class EmploymentData(BaseModel):
    id: int
    region_id: int
    year: int
    practitioners_number: float
    professional_number: float
    unemployed_number: float
    new_jobs_number: float
    
    class Config:
        orm_mode = True

# 财政数据模型
class FinancialData(BaseModel):
    id: int
    region_id: int
    year: int
    GDP: float
    primary_industry_GDP: float
    secondary_industry_GDP: float
    tertiary_industry_GDP: float

    class Config:
        orm_mode = True
        
class PolicyData(BaseModel):
    id: int
    policy_name: str
    policy_type: str
    region_id: int
    implemented_at: date
    summary: str

    class Config:
        orm_mode = True


class RegionOverviewItem(BaseModel):
    year: int
    gdp: float
    primary_share: float          # 第一产业占 GDP 的比例（0~1）
    secondary_share: float        # 第二产业占比
    tertiary_share: float         # 第三产业占比
    gdp_growth_rate: Optional[float] = None  # 相比上一年的增长率（百分比，例如 5.2 表示 5.2%）
    employment_total: Optional[float] = None
    unemployed_number: Optional[float] = None
    unemployment_rate: Optional[float] = None
    population: Optional[float] = None
    urbanization_rate: Optional[float] = None

class RegionOverviewResponse(BaseModel):
    region_id: int
    region_name: str
    items: List[RegionOverviewItem]


class OverviewStats(BaseModel):
    region_count: int
    user_count: int
    published_report_count: int
    data_record_count: int
    
    
    
class ReportStatus(str, Enum):
    unpublished = "unpublished"
    published = "published"


class ReportBase(BaseModel):
    title: str
    content: str
    region_id: Optional[int] = None


class ReportCreate(ReportBase):
    pass


class ReportUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    region_id: Optional[int] = None
    # 一般不让前端随便改状态，如果你想只通过发布接口改，可以不写 status
    status: Optional[ReportStatus] = None


class Report(BaseModel):
    id: int
    title: str
    content: str
    created_by: int
    region_id: Optional[int] = None
    status: ReportStatus
    published_at: Optional[datetime] = None

    class Config:
        orm_mode = True
