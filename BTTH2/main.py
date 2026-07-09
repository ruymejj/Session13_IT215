from fastapi import FastAPI, Depends, Request
from sqlalchemy.orm import Session
from models import BoardingSlot
from database import Base, engine, get_db
from schemas import BoardingSlotCreate, BoardingSlotUpdate
from datetime import datetime

app = FastAPI()

Base.metadata.create_all(bind=engine)

def api_response(statusCode, message, error, data, path):
    return{
        "status_code": statusCode,
        "message": message,
        "error": error,
        "data": data,
        "path": path,
        "timestamp": datetime.utcnow().isoformat()+"Z"
    }

@app.post("/boarding-slots")
def create_boarding_slot(
    slot: BoardingSlotCreate,
    request: Request,
    db: Session = Depends(get_db)
):
    try:
        exist = db.query(BoardingSlot).filter(
            BoardingSlot.slot_number == slot.slot_number
        ).first()
        if exist:
            return api_response(
                400,
                "Slot number already exists",
                "Bad Request",
                None,
                request.url.path
            )
        new_slot = BoardingSlot(
            slot_number=slot.slot_number,
            room_size=slot.room_size,
            price_per_day=slot.price_per_day,
            status=slot.status
        )
        db.add(new_slot)
        db.commit()
        db.refresh(new_slot)
        return api_response(
            201,
            "Created successfully",
            None,
            {
                "id": new_slot.id,
                "slot_number": new_slot.slot_number,
                "room_size": new_slot.room_size,
                "price_per_day": new_slot.price_per_day,
                "status": new_slot.status
            },
            request.url.path
        )
    except Exception:
        db.rollback()
        return api_response(
            500,
            "Internal Server Error",
            "Database Error",
            None,
            request.url.path
        )


@app.get("/boarding-slots")
def get_all_boarding_slots(
    request: Request,
    db: Session = Depends(get_db)
):
    slots = db.query(BoardingSlot).all()
    data = []
    for slot in slots:
        data.append({
            "id": slot.id,
            "slot_number": slot.slot_number,
            "room_size": slot.room_size,
            "price_per_day": slot.price_per_day,
            "status": slot.status
        })
    return api_response(
        200,
        "Lấy danh sách thành công",
        None,
        data,
        request.url.path
    )


@app.get("/boarding-slots/{slot_id}")
def get_boarding_slot(
    slot_id: int,
    request: Request,
    db: Session = Depends(get_db)
):
    slot = db.query(BoardingSlot).filter(BoardingSlot.id == slot_id).first()
    if not slot:
        return api_response(
            404,
            "Boarding Slot not found",
            "Not Found",
            None,
            request.url.path
        )
    data = {
        "id": slot.id,
        "slot_number": slot.slot_number,
        "room_size": slot.room_size,
        "price_per_day": slot.price_per_day,
        "status": slot.status
    }
    return api_response(
        200,
        "Lấy thông tin thành công",
        None,
        data,
        request.url.path
    )


@app.put("/boarding-slots/{slot_id}")
def update_boarding_slot(
    slot_id: int,
    slot: BoardingSlotUpdate,
    request: Request,
    db: Session = Depends(get_db)
):

    old_slot = db.query(BoardingSlot).filter(BoardingSlot.id == slot_id).first()

    if not old_slot:
        return api_response(
            404,
            "Boarding Slot not found",
            "Not Found",
            None,
            request.url.path
        )

    try:
        update_data = slot.model_dump(exclude_unset=True)
        if "slot_number" in update_data:

            exist = db.query(BoardingSlot).filter(
                BoardingSlot.slot_number == update_data["slot_number"],
                BoardingSlot.id != slot_id).first()
            if exist:
                return api_response(
                    400,
                    "Slot number already exists",
                    "Bad Request",
                    None,
                    request.url.path
                )
        for key, value in update_data.items():
            setattr(old_slot, key, value)
        db.commit()
        db.refresh(old_slot)

        data = {
            "id": old_slot.id,
            "slot_number": old_slot.slot_number,
            "room_size": old_slot.room_size,
            "price_per_day": old_slot.price_per_day,
            "status": old_slot.status
        }
        return api_response(
            200,
            "Updated successfully",
            None,
            data,
            request.url.path
        )
    except Exception:
        db.rollback()
        return api_response(
            500,
            "Internal Server Error",
            "Database Error",
            None,
            request.url.path
        )


@app.delete("/boarding-slots/{slot_id}")
def delete_boarding_slot(
    slot_id: int,
    request: Request,
    db: Session = Depends(get_db)
):

    slot = db.query(BoardingSlot).filter(BoardingSlot.id == slot_id).first()

    if not slot:
        return api_response(
            404,
            "Boarding Slot not found",
            "Not Found",
            None,
            request.url.path
        )
    try:
        db.delete(slot)
        db.commit()
        return api_response(
            200,
            "Deleted successfully",
            None,
            None,
            request.url.path
        )
    except Exception:
        db.rollback()
        return api_response(
            500,
            "Internal Server Error",
            "Database Error",
            None,
            request.url.path
        )
