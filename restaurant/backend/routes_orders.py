from fastapi import APIRouter, HTTPException
from database import get_db
from schemas import OrderCreate
from ws_manager import manager

router = APIRouter(prefix="/api/orders", tags=["orders"])


@router.post("")
async def create_order(order: OrderCreate):
    conn = get_db()
    total = sum(item.price * item.quantity for item in order.items)
    cur = conn.execute(
        "INSERT INTO orders (table_no, total_price) VALUES (?, ?)",
        (order.table_no, total),
    )
    order_id = cur.lastrowid
    for item in order.items:
        conn.execute(
            "INSERT INTO order_items (order_id, dish_id, dish_name, price, quantity, flavor, remark) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (order_id, item.dish_id, item.dish_name, item.price, item.quantity, item.flavor, item.remark),
        )
    conn.commit()
    row = conn.execute("SELECT * FROM orders WHERE id=?", (order_id,)).fetchone()
    items = conn.execute("SELECT * FROM order_items WHERE order_id=?", (order_id,)).fetchall()
    conn.close()
    result = dict(row)
    result["items"] = [dict(i) for i in items]
    await manager.broadcast({"type": "new_order", "order": result})
    return result


@router.get("")
def list_orders(status: str = ""):
    conn = get_db()
    if status:
        rows = conn.execute("SELECT * FROM orders WHERE status=? ORDER BY id DESC", (status,)).fetchall()
    else:
        rows = conn.execute("SELECT * FROM orders ORDER BY id DESC").fetchall()
    orders = []
    for row in rows:
        o = dict(row)
        items = conn.execute("SELECT * FROM order_items WHERE order_id=?", (o["id"],)).fetchall()
        o["items"] = [dict(i) for i in items]
        orders.append(o)
    conn.close()
    return orders


@router.put("/{order_id}/complete")
async def complete_order(order_id: int):
    conn = get_db()
    existing = conn.execute("SELECT * FROM orders WHERE id=?", (order_id,)).fetchone()
    if not existing:
        conn.close()
        raise HTTPException(status_code=404, detail="订单不存在")
    conn.execute(
        "UPDATE orders SET status='completed', completed_at=datetime('now','localtime') WHERE id=?",
        (order_id,),
    )
    conn.commit()
    conn.close()
    await manager.broadcast({"type": "order_completed", "order_id": order_id})
    return {"ok": True}


@router.get("/today-stats")
def today_stats():
    conn = get_db()
    row = conn.execute(
        "SELECT COUNT(*) as count, COALESCE(SUM(total_price),0) as revenue FROM orders WHERE date(created_at)=date('now','localtime')"
    ).fetchone()
    conn.close()
    return {"order_count": row["count"], "revenue": row["revenue"]}
