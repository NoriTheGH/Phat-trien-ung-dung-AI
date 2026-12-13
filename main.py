import os
from typing import List, Optional
from fastapi import BackgroundTasks, Depends, FastAPI, HTTPException, status
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session, joinedload

from ai_service import generate_and_save_email
from auth import verify_api_key
from database import Base, engine, get_db
from ml_service import predict_priority
from models import Order, OrderLog
from schemas import OrderCreate, OrderLogResponse, OrderResponse, OrderUpdate

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Smart Order Classification System")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


@app.get("/", response_class=HTMLResponse)
async def home():
    html_path = os.path.join(BASE_DIR, "index.html")
    with open(html_path, "r", encoding="utf-8") as f:
        return f.read()


@app.post("/api/orders", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
async def create_order(
    order_data: OrderCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    _: str = Depends(verify_api_key),
):
    predicted_priority = predict_priority(order_data.product_description)

    new_order = Order(
        customer_name=order_data.customer_name,
        product_description=order_data.product_description,
        priority=predicted_priority,
        status=order_data.status or "Pending",
    )
    db.add(new_order)
    db.commit()
    db.refresh(new_order)

    if predicted_priority == "High":
        background_tasks.add_task(
            generate_and_save_email,
            new_order.order_id,
            new_order.customer_name,
            new_order.product_description,
        )

    return new_order


@app.get("/api/orders", response_model=List[OrderResponse])
async def get_orders(
    priority: Optional[str] = None,
    db: Session = Depends(get_db),
    _: str = Depends(verify_api_key),
):
    query = db.query(Order).options(joinedload(Order.logs)).order_by(Order.order_id.desc())
    if priority:
        query = query.filter(Order.priority == priority)
    return query.all()


@app.get("/api/orders/{order_id}", response_model=OrderResponse)
async def get_order(
    order_id: int,
    db: Session = Depends(get_db),
    _: str = Depends(verify_api_key),
):
    order = (
        db.query(Order)
        .options(joinedload(Order.logs))
        .filter(Order.order_id == order_id)
        .first()
    )
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order


@app.put("/api/orders/{order_id}", response_model=OrderResponse)
async def update_order(
    order_id: int,
    order_data: OrderUpdate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    _: str = Depends(verify_api_key),
):
    order = db.query(Order).filter(Order.order_id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    if order_data.customer_name is not None:
        order.customer_name = order_data.customer_name
    if order_data.status is not None:
        order.status = order_data.status
    if order_data.product_description is not None:
        order.product_description = order_data.product_description
        new_priority = predict_priority(order_data.product_description)
        order.priority = new_priority
        if new_priority == "High":
            background_tasks.add_task(
                generate_and_save_email,
                order.order_id,
                order.customer_name,
                order.product_description,
            )

    db.commit()
    db.refresh(order)
    return order


@app.delete("/api/orders/{order_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_order(
    order_id: int,
    db: Session = Depends(get_db),
    _: str = Depends(verify_api_key),
):
    order = db.query(Order).filter(Order.order_id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    db.delete(order)
    db.commit()
    return None


@app.get("/api/logs", response_model=List[OrderLogResponse])
async def get_order_logs(
    db: Session = Depends(get_db),
    _: str = Depends(verify_api_key),
):
    return db.query(OrderLog).order_by(OrderLog.log_id.desc()).all()