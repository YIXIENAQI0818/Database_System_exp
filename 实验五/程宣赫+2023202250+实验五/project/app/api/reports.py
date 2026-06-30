from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from app import crud, schemas, models
from ..dependencies import get_db, get_current_user

router = APIRouter()


@router.post("/", response_model=schemas.Report)
def create_report_api(
    report_in: schemas.ReportCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    # 需要具备 "ad" 权限（分析/报告相关）
    if not crud.check_permission(current_user.permissions, "ad"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to create reports.",
        )
    return crud.create_report(db, current_user, report_in)


@router.get("/", response_model=List[schemas.Report])
def list_reports_api(
    region_id: Optional[int] = Query(None),
    created_by: Optional[int] = Query(None),
    status: Optional[schemas.ReportStatus] = Query(None),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """
    - 拥有 'ad' 权限（admin/analyst）的人：可以看所有报告（含未发布），并按 created_by / status 过滤
    - 其他角色（decision_maker、各 staff）：只能看到已发布报告
    """
    is_editor = crud.check_permission(current_user.permissions, "ad")

    if not is_editor:
        # 只允许查看已发布报告
        reports = crud.list_reports(
            db,
            region_id=region_id,
            created_by=None,  # 非编辑角色不能按作者筛
            status=models.ReportStatus.published,
            only_published=True,
        )
    else:
        # 编辑角色可以看到所有
        # status 用 schemas.ReportStatus 传进来，需要转成 models.ReportStatus
        status_model = models.ReportStatus(status) if status is not None else None
        reports = crud.list_reports(
            db,
            region_id=region_id,
            created_by=created_by,
            status=status_model,
            only_published=False,
        )

    return reports


@router.get("/{report_id}", response_model=schemas.Report)
def get_report_api(
    report_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    report = crud.get_report(db, report_id)
    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report not found.",
        )

    is_editor = crud.check_permission(current_user.permissions, "ad")
    # 非编辑角色不能看未发布报告
    if (not is_editor) and report.status != models.ReportStatus.published:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to view this report.",
        )

    return report


@router.put("/{report_id}", response_model=schemas.Report)
def update_report_api(
    report_id: int,
    report_in: schemas.ReportUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    if not crud.check_permission(current_user.permissions, "ad"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to edit reports.",
        )

    report = crud.get_report(db, report_id)
    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report not found.",
        )

    # 只有管理员或作者本人可以编辑
    if current_user.role != models.Role.admin and report.created_by != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only edit your own reports.",
        )

    return crud.update_report(db, report, report_in)


@router.put("/{report_id}/publish", response_model=schemas.Report)
def publish_report_api(
    report_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    if not crud.check_permission(current_user.permissions, "ad"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to publish reports.",
        )

    report = crud.get_report(db, report_id)
    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report not found.",
        )

    # 只有管理员或作者本人可以发布
    if current_user.role != models.Role.admin and report.created_by != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only publish your own reports.",
        )

    return crud.publish_report(db, report)


@router.delete("/{report_id}")
def delete_report_api(
    report_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    if not crud.check_permission(current_user.permissions, "ad"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to delete reports.",
        )

    report = crud.get_report(db, report_id)
    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report not found.",
        )

    # 只有管理员或作者本人可以删除
    if current_user.role != models.Role.admin and report.created_by != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only delete your own reports.",
        )

    crud.delete_report(db, report)
    return {"message": f"Report {report_id} deleted."}
