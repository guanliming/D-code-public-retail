from fastapi import APIRouter, HTTPException
from database import get_db
from schemas import DishCreate, DishUpdate

router = APIRouter(prefix="/api/dishes", tags=["dishes"])


@router.get("")
def list_dishes(available_only: bool = False):
    conn = get_db()
    if available_only:
        rows = conn.execute("SELECT * FROM dishes WHERE is_available=1 ORDER BY category, id").fetchall()
    else:
        rows = conn.execute("SELECT * FROM dishes ORDER BY category, id").fetchall()
    conn.close()
    return [dict(r) for r in rows]


@router.post("")
def create_dish(dish: DishCreate):
    conn = get_db()
    cur = conn.execute(
        "INSERT INTO dishes (name, price, category, image, description) VALUES (?, ?, ?, ?, ?)",
        (dish.name, dish.price, dish.category, dish.image, dish.description),
    )
    conn.commit()
    row = conn.execute("SELECT * FROM dishes WHERE id=?", (cur.lastrowid,)).fetchone()
    conn.close()
    return dict(row)


@router.put("/{dish_id}")
def update_dish(dish_id: int, dish: DishUpdate):
    conn = get_db()
    existing = conn.execute("SELECT * FROM dishes WHERE id=?", (dish_id,)).fetchone()
    if not existing:
        conn.close()
        raise HTTPException(status_code=404, detail="菜品不存在")
    updates = {k: v for k, v in dish.model_dump().items() if v is not None}
    if not updates:
        conn.close()
        return dict(existing)
    set_clause = ", ".join(f"{k}=?" for k in updates)
    values = list(updates.values()) + [dish_id]
    conn.execute(f"UPDATE dishes SET {set_clause} WHERE id=?", values)
    conn.commit()
    row = conn.execute("SELECT * FROM dishes WHERE id=?", (dish_id,)).fetchone()
    conn.close()
    return dict(row)


@router.delete("/{dish_id}")
def delete_dish(dish_id: int):
    conn = get_db()
    conn.execute("DELETE FROM dishes WHERE id=?", (dish_id,))
    conn.commit()
    conn.close()
    return {"ok": True}
