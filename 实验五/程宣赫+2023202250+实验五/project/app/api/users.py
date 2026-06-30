from app import crud, schemas, dependencies
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from .. import crud, schemas, models
from ..dependencies import get_db, get_current_user


router = APIRouter()

@router.post("/register", response_model=schemas.UserCreate)
def register(user: schemas.UserCreate, db: Session = Depends(dependencies.get_db), current_user: models.User = Depends(get_current_user)):
    if not crud.check_permission(current_user.permissions, "mu"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins can create new users.",
        )
    return crud.create_user(db=db, user=user)

@router.post("/token")
def login_for_access_token(user: schemas.UserLogin, db: Session = Depends(dependencies.get_db)):
    db_user = crud.get_user_by_username(db, username=user.username)
    if db_user is None or db_user.password != user.password:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    access_token = dependencies.create_access_token(data={"sub": db_user.username})
    return {"access_token": access_token, "token_type": "bearer", "user_role": db_user.role}

@router.delete("/delete/{username}", response_model=schemas.UserResponse)
def delete_user(username: str, db: Session = Depends(dependencies.get_db), current_user: models.User = Depends(dependencies.get_current_user)):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins can delete users.",
        )
    
    db_user = crud.delete_user(db=db, username=username)
    if db_user:
        return {
            "id": db_user.id,
            "username": db_user.username,
            "role": db_user.role,
            "permissions": db_user.permissions
        }
    raise HTTPException(status_code=404, detail="User not found")

@router.post("/info", response_model=schemas.UserResponse)
def get_user_info(current_user: models.User = Depends(get_current_user)):
    return {
        "id": current_user.id,
        "username": current_user.username,
        "role": current_user.role,
        "permissions": current_user.permissions  # 假设 permissions 是一个列表
    }
