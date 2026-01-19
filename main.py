
from datetime import datetime
from collections import defaultdict
from fastapi import FastAPI, Path, Query, HTTPException, status
from typing import Optional
from pydantic import BaseModel
from fastapi import Depends
from sqlalchemy.orm import Session

from database import engine, SessionLocal
from models import Base, Session as SessionModel

class Item(BaseModel):
    name: str
    price: float
    brand: Optional[str] = None

class UpdateItem(BaseModel):
    name: Optional[str] = None
    price: Optional[float] = None
    brand: Optional[str] = None


Base.metadata.create_all(bind=engine)
app = FastAPI()

inventory= {}


class SessionCreate(BaseModel):
    title: str
    dates: str | None = None
    tag: str | None = None

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
@app.post("/sessions")
def create_session(payload: SessionCreate, db: Session = Depends(get_db)):
    #convert request payload -> ORM object
    session_row = SessionModel(
        title=payload.title,
        dates=payload.dates,
        tag=payload.tag,
    )

    # insert
    db.add(session_row)
    # Commit writes it to the DB file
    db.commit()
    # Refresh loads generated fields (like id) back into the object

    db.refresh(session_row)

    return {
        "id": session_row.id,
        "title": session_row.title,
        "dates": session_row.dates,
        "tag": session_row.tag,
        "created_at": session_row.created_at,
    }

@app.get("/sessions")
def list_sessions(db: Session = Depends(get_db)):
    rows =db.query(SessionModel).order_by(SessionModel.id.desc()).all()
    return [
        {
            "id": r.id,
            "title": r.title,
            "dates": r.dates,
            "tag": r.tag,
            "created_at": r.created_at,
            "ended_at": r.ended_at,
        }
        for r in rows
    ]

@app.post("/sessions/{id}/end")
def end_session(id1: int, db: Session = Depends(get_db)):
    # 1. Look up the session
    session = db.query(SessionModel).filter(SessionModel.id == id1).first()

    #2 If missing -> error
    if session is None:
        raise HTTPException(status_code=404, detail="Session not found")
    elif session.ended_at is not None:
        raise HTTPException(status_code=404, detail="Session already ended")

    #3 Set end time
    session.ended_at = datetime.utcnow()

    # Save
    db.commit()
    db.refresh(session)

    # Return confirmation

    return {
        "id": session.id,
        "ended_at": session.ended_at,
    }
@app.get("/stats/summary")
def summary(db: Session = Depends(get_db)):
    #Get all Session that have ended
    sessions = (db.query(SessionModel)
                .filter(SessionModel.ended_at.isnot(None))
                .all()
                )

    total_sessions = len(sessions)
    total_minutes = 0

    # group sessions duration by tag
    minutes_by_tag = defaultdict(list)

    for session in sessions:
        duration = session.ended_at - session.created_at
        minutes = int(duration.total_seconds() / 60)

        total_minutes += minutes
        tag = session.tag or "unknown"
        minutes_by_tag[tag].append(minutes)

    return {
        "total_sessions": total_sessions,
        "total_minutes": total_minutes,
        "minutes_by_tag": minutes_by_tag,
    }
# @app.get("/get-item/{item_id}")
# def get_item(item_id: int = Path(description="The ID of the item to get", gt=0, lt=100)):
#     return inventory[item_id]
#
# @app.get("/get-by-name/{item_id}")
# def get_item(name: Optional[str] = None):
#     for item_id in inventory:
#         if inventory[item_id].name == name:
#             return inventory[item_id]
#     return HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")
#
# @app.post("/create-item/{item_id}")
# def create_item(item_id: int, item: Item):
#     if item_id in inventory:
#         return {"Error":"Item already exists"}
#     inventory[item_id] = item
#     return inventory[item_id]
#
# @app.put("/update-item/{item_id}")
# def update_item(item_id: int, item: UpdateItem):
#     if item_id not in inventory:
#         return {"Error": "Item does not exists"}
#
#     inventory[item_id]=item
#     return inventory[item_id]
#
# @app.delete("/delete-item")
# def delete_item(item_id: int):
#     if item_id not in inventory:
#         return {"Error": "Item does not exists"}
#     del inventory[item_id]
#     return {"message":"Item deleted"}

# This is a sample Python script.

# Press Ctrl+F5 to execute it or replace it with your code.
# Press Double Shift to search everywhere for classes, files, tool windows, actions, and settings.


def print_hi(name):
    # Use a breakpoint in the code line below to debug your script.
    print(f'Hi, {name}')  # Press F9 to toggle the breakpoint.


# Press the green button in the gutter to run the script.
if __name__ == '__main__':
    print_hi('PyCharm')

