from sqlalchemy.orm import Session
from . import models, schemas
from sqlalchemy.orm import Session
from .models import User, Role
from .schemas import UserCreate
from .database import SessionLocal
from typing import List, Optional
from typing import Dict, Any
from fastapi import HTTPException, status
from datetime import datetime
from fastapi import APIRouter


# 角色与权限的映射
role_permissions = {
    "admin": ["mu", "vr", "vrd", "vid", "ved", "vfd", "vpd", "mr", "mrd", "mid", "med", "mfd", "mpd", "ad"],
    "analyst": ["vr", "vrd", "vid", "ved", "vfd", "vpd", "ad"],
    "decision_maker": ["vr", "vrd", "vid", "ved", "vfd", "vpd", "mpd"],
    "employment_staff": ["vr", "vrd", "ved", "vpd", "med"],
    "finance_staff": ["vr", "vrd", "vfd", "vpd", "mfd"],
    "industry_staff": ["vr", "vrd", "vid", "vpd", "mid"],
}

MODEL_MAP = {
    "region": models.Region,
    "region-data": models.RegionData,
    "industry-data": models.IndustryData,
    "employment-data": models.EmploymentData,
    "financial-data": models.FinancialData,
    "policy-data" : models.PolicyData,
}

MANAGE_PERMISSION_MAP = {
    "region": "mr",
    "region-data": "mrd",
    "industry-data": "mid",
    "employment-data": "med",
    "financial-data": "mfd",
    "policy-data": "mpd",
}

def create_user(db: Session, user: schemas.UserCreate):
    db_user = models.User(username=user.username, password=user.password, role=user.role, permissions=role_permissions.get(user.role, []))
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def delete_user(db: Session, username: str):
    db_user = db.query(models.User).filter(models.User.username == username).first()
    if db_user:
        db.delete(db_user)
        db.commit()
        return db_user
    return None

def get_user_by_username(db: Session, username: str):
    return db.query(models.User).filter(models.User.username == username).first()

def check_permission(permissions: List[str], permission_to_check: str) -> bool:
    return permission_to_check in permissions

# 数据操作：数据查询
def get_all_region(db: Session):
    return db.query(models.Region).all()

def get_all_region_data(db: Session, region_id: Optional[int] = None, year: Optional[int] = None):
    query = db.query(models.RegionData)
    
    if region_id is not None:
        query = query.filter(models.RegionData.region_id == region_id)

    if year is not None:
        query = query.filter(models.RegionData.year == year)

    return query.all()

def get_all_industry_data(db: Session, region_id: Optional[int] = None, year: Optional[int] = None):
    query = db.query(models.IndustryData)

    if region_id is not None:
        query = query.filter(models.IndustryData.region_id == region_id)

    if year is not None:
        query = query.filter(models.IndustryData.year == year)

    return query.all()

def get_all_employment_data(db: Session, region_id: Optional[int] = None, year: Optional[int] = None):
    query = db.query(models.EmploymentData)

    if region_id is not None:
        query = query.filter(models.EmploymentData.region_id == region_id)

    if year is not None:
        query = query.filter(models.EmploymentData.year == year)
        
    return query.all()

def get_all_financial_data(db: Session, region_id: Optional[int] = None, year: Optional[int] = None):
    query = db.query(models.FinancialData)

    if region_id is not None:
        query = query.filter(models.FinancialData.region_id == region_id)

    if year is not None:
        query = query.filter(models.FinancialData.year == year)
        
    return query.all()

def get_all_policy_data(db: Session, region_id: Optional[int] = None, year: Optional[int] = None):
    query = db.query(models.PolicyData)

    if region_id is not None:
        query = query.filter(models.PolicyData.region_id == region_id)

    if year is not None:
        query = query.filter(models.PolicyData.year == year)

    return query.all()


# 数据操作：数据修改
def get_model_by_table_name(table_name: str):
    model = MODEL_MAP.get(table_name)
    if model is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unknown table name: {table_name}",
        )
    return model

def get_manage_permission_for_table(table_name: str) -> str:
    try:
        return MANAGE_PERMISSION_MAP[table_name]
    except KeyError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unknown table name: {table_name}",
        )

def create_record(db: Session, table_name: str, data: Dict[str, Any]):
    model = get_model_by_table_name(table_name)
    try:
        obj = model(**data)
    except TypeError as e:
        # 字段名不对、缺字段等
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid fields for {table_name}: {e}",
        )

    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj

def update_record(db: Session, table_name: str, item_id: int, data: Dict[str, Any]):
    model = get_model_by_table_name(table_name)
    obj = db.query(model).get(item_id)
    if not obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"{table_name} record with id={item_id} not found.",
        )

    # 只更新有传的字段
    for key, value in data.items():
        if hasattr(obj, key):
            setattr(obj, key, value)

    db.commit()
    db.refresh(obj)
    return obj

def delete_record_by_id(db: Session, table_name: str, item_id: int):
    model = get_model_by_table_name(table_name)
    obj = db.query(model).get(item_id)
    if not obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"{table_name} record with id={item_id} not found.",
        )

    db.delete(obj)
    db.commit()
    
    
    
def create_report(db: Session, author: models.User, report_in: schemas.ReportCreate) -> models.Report:
    db_report = models.Report(
        title=report_in.title,
        content=report_in.content,
        region_id=report_in.region_id,
        created_by=author.id,
        status=models.ReportStatus.unpublished,
        published_at=None,
    )
    db.add(db_report)
    db.commit()
    db.refresh(db_report)
    return db_report


def get_report(db: Session, report_id: int) -> Optional[models.Report]:
    return db.query(models.Report).filter(models.Report.id == report_id).first()


def list_reports(
    db: Session,
    *,
    region_id: Optional[int] = None,
    created_by: Optional[int] = None,
    status: Optional[models.ReportStatus] = None,
    only_published: bool = False,
) -> List[models.Report]:
    query = db.query(models.Report)

    if region_id is not None:
        query = query.filter(models.Report.region_id == region_id)
    if created_by is not None:
        query = query.filter(models.Report.created_by == created_by)
    if status is not None:
        query = query.filter(models.Report.status == status)
    if only_published:
        query = query.filter(models.Report.status == models.ReportStatus.published)

    # 默认按发布时间 / 创建时间倒序
    query = query.order_by(models.Report.published_at.desc(), models.Report.id.desc())
    return query.all()


def update_report(db: Session, report: models.Report, report_in: schemas.ReportUpdate) -> models.Report:
    data = report_in.dict(exclude_unset=True)
    for field, value in data.items():
        setattr(report, field, value)
    db.commit()
    db.refresh(report)
    return report


def publish_report(db: Session, report: models.Report) -> models.Report:
    report.status = models.ReportStatus.published
    report.published_at = datetime.utcnow()
    db.commit()
    db.refresh(report)
    return report


def delete_report(db: Session, report: models.Report) -> None:
    db.delete(report)
    db.commit()