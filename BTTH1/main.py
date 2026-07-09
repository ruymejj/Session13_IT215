from fastapi import FastAPI, Depends, Request, status
from sqlalchemy.orm import Session
from datetime import datetime, timezone
from typing import Any

from database import engine, Base, get_db
from models import MenuItem
from schemas import MenuItemCreate, MenuItemUpdate, MenuItemResponse

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Catering Menu Management API")

def make_response(status_code: int, message: str, path: str, data: Any = None, error: str = None):
    return {
        "statusCode": status_code,
        "message": message,
        "error": error,
        "data": data,
        "path": path,
        "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    }

@app.post("/menu-items", status_code=status.HTTP_201_CREATED)
def create_menu_item(request: Request, item_in: MenuItemCreate, db: Session = Depends(get_db)):
    try:
        existing_item = db.query(MenuItem).filter(MenuItem.dish_code == item_in.dish_code).first()
        if existing_item:
            return make_response(
                status_code=400,
                message="Mã món ăn đã tồn tại trên hệ thống",
                error="Bad Request",
                path=request.url.path
            )
            
        new_item = MenuItem(**item_in.model_dump())
        db.add(new_item)
        db.commit()
        db.refresh(new_item)
        
        data_res = MenuItemResponse.model_validate(new_item).model_dump()
        return make_response(201, "Thêm món ăn mới thành công", request.url.path, data=data_res)
        
    except Exception as e:
        db.rollback()
        return make_response(500, "Lỗi hệ thống khi thêm món ăn", request.url.path, error=str(e))

@app.get("/menu-items")
def get_all_menu_items(request: Request, db: Session = Depends(get_db)):
    items = db.query(MenuItem).all()
    data_res = [MenuItemResponse.model_validate(item).model_dump() for item in items]
    return make_response(200, "Lấy danh sách món ăn thành công", request.url.path, data=data_res)

@app.get("/menu-items/{item_id}")
def get_menu_item_detail(item_id: int, request: Request, db: Session = Depends(get_db)):
    item = db.query(MenuItem).filter(MenuItem.id == item_id).first()
    if not item:
        return make_response(404, "Menu item not found", request.url.path, error="Not Found")
        
    data_res = MenuItemResponse.model_validate(item).model_dump()
    return make_response(200, "Lấy chi tiết món ăn thành công", request.url.path, data=data_res)

@app.put("/menu-items/{item_id}")
def update_menu_item(item_id: int, request: Request, item_in: MenuItemUpdate, db: Session = Depends(get_db)):
    try:
        item = db.query(MenuItem).filter(MenuItem.id == item_id).first()
        if not item:
            return make_response(404, "Menu item not found", request.url.path, error="Not Found")
            
        update_data = item_in.model_dump(exclude_unset=True)
        
        if "dish_code" in update_data and update_data["dish_code"] != item.dish_code:
            duplicate = db.query(MenuItem).filter(MenuItem.dish_code == update_data["dish_code"]).first()
            if duplicate:
                return make_response(400, "Mã món ăn cập nhật đã bị trùng lặp", request.url.path, error="Bad Request")

        for key, value in update_data.items():
            setattr(item, key, value)
            
        db.commit()
        db.refresh(item)
        
        data_res = MenuItemResponse.model_validate(item).model_dump()
        return make_response(200, "Cập nhật món ăn thành công", request.url.path, data=data_res)
        
    except Exception as e:
        db.rollback()
        return make_response(500, "Lỗi hệ thống khi cập nhật món ăn", request.url.path, error=str(e))

@app.delete("/menu-items/{item_id}")
def delete_menu_item(item_id: int, request: Request, db: Session = Depends(get_db)):
    try:
        item = db.query(MenuItem).filter(MenuItem.id == item_id).first()
        if not item:
            return make_response(404, "Menu item not found", request.url.path, error="Not Found")
            
        db.delete(item)
        db.commit()
        
        return make_response(200, "Xóa món ăn thành công", request.url.path, data=None)
        
    except Exception as e:
        db.rollback()
        return make_response(500, "Lỗi hệ thống khi xóa món ăn", request.url.path, error=str(e))