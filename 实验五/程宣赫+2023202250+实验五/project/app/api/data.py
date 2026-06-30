from fastapi import APIRouter, Depends, HTTPException, status, Body
from sqlalchemy.orm import Session
from typing import List, Optional
from app import crud, schemas, dependencies, models
from ..dependencies import get_db, get_current_user
from typing import List, Dict, Any
from sqlalchemy import func

router = APIRouter()

@router.get("/region", response_model=List[schemas.Region])
def get_region(db: Session = Depends(dependencies.get_db), current_user: models.User = Depends(get_current_user)):
    if not crud.check_permission(current_user.permissions, "vr"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have enough permissions.",
        )
    return crud.get_all_region(db=db)

@router.get("/region-data", response_model=List[schemas.RegionData])
def get_region_data(region_id: Optional[int] = None, year: Optional[int] = None, db: Session = Depends(dependencies.get_db), current_user: models.User = Depends(get_current_user)):
    if not crud.check_permission(current_user.permissions, "vrd"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have enough permissions.",
        )
    return crud.get_all_region_data(db=db, region_id = region_id, year = year)

@router.get("/industry-data", response_model=List[schemas.IndustryData])
def get_industry_data(region_id: Optional[int] = None, year: Optional[int] = None, db: Session = Depends(dependencies.get_db), current_user: models.User = Depends(get_current_user)):
    if not crud.check_permission(current_user.permissions, "vid"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have enough permissions.",
        )
    return crud.get_all_industry_data(db=db, region_id = region_id, year = year)

@router.get("/employment-data", response_model=List[schemas.EmploymentData])
def get_employment_data(region_id: Optional[int] = None, year: Optional[int] = None, db: Session = Depends(dependencies.get_db), current_user: models.User = Depends(get_current_user)):
    if not crud.check_permission(current_user.permissions, "ved"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have enough permissions.",
        )
    return crud.get_all_employment_data(db=db, region_id = region_id, year = year)

@router.get("/financial-data", response_model=List[schemas.FinancialData])
def get_financial_data(region_id: Optional[int] = None, year: Optional[int] = None, db: Session = Depends(dependencies.get_db), current_user: models.User = Depends(get_current_user)):
    if not crud.check_permission(current_user.permissions, "vfd"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have enough permissions.",
        )
    return crud.get_all_financial_data(db=db, region_id = region_id, year = year)

@router.get("/policy-data", response_model=List[schemas.PolicyData])
def get_policy_data(region_id: Optional[int] = None, year: Optional[int] = None, db: Session = Depends(dependencies.get_db), current_user: models.User = Depends(get_current_user)):
    if not crud.check_permission(current_user.permissions, "vpd"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have enough permissions.",
        )
    return crud.get_all_policy_data(db=db, region_id = region_id, year = year)

@router.post("/manage/{table_name}")
def create_record_api(
    table_name: str,
    data: Dict[str, Any] = Body(...),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(dependencies.get_current_user),
):
    if not crud.check_permission(current_user.permissions, crud.get_manage_permission_for_table(table_name)):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have enough permissions.",
        )
    return crud.create_record(db, table_name, data)

@router.put("/manage/{table_name}/{item_id}")
def update_record_api(
    table_name: str,
    item_id: int,
    data: Dict[str, Any] = Body(...),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(dependencies.get_current_user),
):
    if not crud.check_permission(current_user.permissions, crud.get_manage_permission_for_table(table_name)):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have enough permissions.",
        )
    return crud.update_record(db=db, table_name=table_name, item_id=item_id, data=data,)
    
@router.delete("/manage/{table_name}/{item_id}")
def delete_record_by_id_api(
    table_name: str,
    item_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(dependencies.get_current_user),
):
    if not crud.check_permission(current_user.permissions, crud.get_manage_permission_for_table(table_name)):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have enough permissions.",
        )
    crud.delete_record_by_id(db=db, table_name=table_name, item_id=item_id)
    return {"message": f"{table_name} record with id={item_id} deleted."}



@router.get("/analysis/region-overview", response_model=schemas.RegionOverviewResponse)
def region_overview(
    region_id: int,
    start_year: Optional[int] = None,
    end_year: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """
    按地区 + 年份区间返回年度综合指标，用于画 GDP / 失业率 / 城镇化率等趋势图。
    """
    # 权限控制：需要 "ad" 分析权限
    if not crud.check_permission(current_user.permissions, "ad"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have enough permissions for analysis.",
        )

    # 如果你希望 decision_maker 也能用，把 crud.role_permissions["decision_maker"] 里加上 "ad"

    # 1. 获取地区名称（顺便校验 region 存不存在）
    region = db.query(models.Region).filter(models.Region.id == region_id).first()
    if not region:
        raise HTTPException(status_code=404, detail="Region not found")

    # 2. 拉取 financial / employment / region_data 三张表的原始数据
    fin_q = db.query(models.FinancialData).filter(
        models.FinancialData.region_id == region_id
    )
    emp_q = db.query(models.EmploymentData).filter(
        models.EmploymentData.region_id == region_id
    )
    reg_q = db.query(models.RegionData).filter(
        models.RegionData.region_id == region_id
    )

    if start_year is not None:
        fin_q = fin_q.filter(models.FinancialData.year >= start_year)
        emp_q = emp_q.filter(models.EmploymentData.year >= start_year)
        reg_q = reg_q.filter(models.RegionData.year >= start_year)
    if end_year is not None:
        fin_q = fin_q.filter(models.FinancialData.year <= end_year)
        emp_q = emp_q.filter(models.EmploymentData.year <= end_year)
        reg_q = reg_q.filter(models.RegionData.year <= end_year)

    financial_rows = fin_q.all()
    employment_rows = emp_q.all()
    region_data_rows = reg_q.all()

    # 3. 先按 year 建一个索引
    fin_by_year = {row.year: row for row in financial_rows}
    emp_by_year = {row.year: row for row in employment_rows}
    reg_by_year = {row.year: row for row in region_data_rows}

    # 取所有出现过的年份并排序
    years = sorted(set(fin_by_year.keys()) | set(emp_by_year.keys()) | set(reg_by_year.keys()))
    items: List[schemas.RegionOverviewItem] = []

    last_gdp: Optional[float] = None

    for y in years:
        fin = fin_by_year.get(y)
        emp = emp_by_year.get(y)
        regd = reg_by_year.get(y)

        # GDP 相关
        gdp = float(fin.GDP) if fin and fin.GDP is not None else 0.0
        p1 = float(fin.primary_industry_GDP) if fin and fin.primary_industry_GDP is not None else 0.0
        p2 = float(fin.secondary_industry_GDP) if fin and fin.secondary_industry_GDP is not None else 0.0
        p3 = float(fin.tertiary_industry_GDP) if fin and fin.tertiary_industry_GDP is not None else 0.0

        primary_share = p1 / gdp if gdp else 0.0
        secondary_share = p2 / gdp if gdp else 0.0
        tertiary_share = p3 / gdp if gdp else 0.0

        # 就业相关
        employment_total = None
        unemployed_number = None
        unemployment_rate = None
        if emp:
            practitioners = float(emp.practitioners_number or 0.0)
            unemployed = float(emp.unemployed_number or 0.0)
            employment_total = practitioners + unemployed
            unemployed_number = unemployed
            if employment_total > 0:
                unemployment_rate = unemployed / employment_total

        # 人口 & 城镇化率
        population = None
        urbanization_rate = None
        if regd:
            population = float(regd.population or 0.0)
            urbanization_rate = float(regd.urbanization_rate or 0.0)

        # GDP 增长率
        gdp_growth_rate = None
        if last_gdp is not None and last_gdp > 0:
            gdp_growth_rate = (gdp - last_gdp) / last_gdp * 100.0

        item = schemas.RegionOverviewItem(
            year=y,
            gdp=gdp,
            primary_share=primary_share,
            secondary_share=secondary_share,
            tertiary_share=tertiary_share,
            gdp_growth_rate=gdp_growth_rate,
            employment_total=employment_total,
            unemployed_number=unemployed_number,
            unemployment_rate=unemployment_rate,
            population=population,
            urbanization_rate=urbanization_rate,
        )
        items.append(item)
        last_gdp = gdp if gdp > 0 else last_gdp

    return schemas.RegionOverviewResponse(
        region_id=region_id,
        region_name=region.name,
        items=items,
    )



@router.get("/overview", response_model=schemas.OverviewStats)
def get_overview_stats(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """
    系统概览统计：
    - 地区数量（Region）
    - 用户数量（User）
    - 已发布报告数量（Report.status = 'published'）
    - 数据记录数量：region_data + industry_data + employment_data + financial_data 的总条数
    """

    # 如果你想限制权限，可以改成只允许 admin/analyst：
    # if current_user.role not in [models.Role.admin, models.Role.analyst]:
    #     raise HTTPException(
    #         status_code=status.HTTP_403_FORBIDDEN,
    #         detail="You don't have permission to view overview.",
    #     )

    # 1. 地区数量
    region_count = db.query(models.Region).count()

    # 2. 用户数量
    user_count = db.query(models.User).count()

    # 3. 已发布报告数量（Report + ReportStatus）
    # 如果你的枚举名或字段名跟我之前给的不一样，这里对应改一下
    published_report_count = 0
    if hasattr(models, "Report"):
        published_report_count = (
            db.query(models.Report)
            .filter(models.Report.status == models.ReportStatus.published)
            .count()
        )

    # 4. 数据记录数量（宏观/产业/就业/财政）
    data_record_count = 0
    if hasattr(models, "RegionData"):
        data_record_count += db.query(models.RegionData).count()
    if hasattr(models, "IndustryData"):
        data_record_count += db.query(models.IndustryData).count()
    if hasattr(models, "EmploymentData"):
        data_record_count += db.query(models.EmploymentData).count()
    if hasattr(models, "FinancialData"):
        data_record_count += db.query(models.FinancialData).count()

    return schemas.OverviewStats(
        region_count=region_count,
        user_count=user_count,
        published_report_count=published_report_count,
        data_record_count=data_record_count,
    )