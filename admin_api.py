from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
import main as M

router = APIRouter(prefix="/api/admin", dependencies=[Depends(M.admin)])


@router.get("/stats")
async def a_stats():
    r = await M.pool.fetchrow("select count(*) n, coalesce(sum(balance),0) bal from users")
    p = await M.pool.fetchval("select count(*) from requests where status='pending'")
    return {"users": r["n"], "balances": r["bal"], "pending": p}


@router.get("/requests")
async def a_requests(status: str = "pending"):
    rows = await M.pool.fetch("select r.*, u.name, u.username from requests r join users u on u.id=r.user_id where r.status=$1 order by r.id desc limit 100", status)
    return [dict(r) for r in rows]


class ResolveIn(BaseModel):
    approve: bool


@router.post("/requests/{rid}")
async def a_resolve(rid: int, b: ResolveIn):
    async with M.pool.acquire() as c, c.transaction():
        r = await c.fetchrow("select * from requests where id=$1 for update", rid)
        if not r or r["status"] != "pending":
            raise HTTPException(400, "Заявка уже обработана")
        await M.locked(c, r["user_id"])
        if b.approve and r["kind"] == "deposit":
            await c.execute("update users set balance=balance+$1 where id=$2", r["amount"], r["user_id"])
        if not b.approve and r["kind"] == "withdraw":
            await c.execute("update users set balance=balance+$1 where id=$2", r["amount"], r["user_id"])
        await c.execute("update requests set status=$1 where id=$2", "approved" if b.approve else "rejected", rid)
    verb = {"deposit": "Пополнение", "withdraw": "Вывод"}[r["kind"]]
    await M.notify(r["user_id"], f'{verb} {r["amount"]} монет: {"одобрено ✅" if b.approve else "отклонено ❌"}')
    return {"ok": True}


@router.get("/users")
async def a_users(q: str = ""):
    rows = await M.pool.fetch("select id,name,username,balance,nonce,created from users where name ilike $1 or username ilike $1 or id::text=$2 order by balance desc limit 50", f"%{q}%", q)
    return [dict(r) for r in rows]


class BalIn(BaseModel):
    delta: int


@router.post("/users/{uid}/balance")
async def a_balance(uid: int, b: BalIn):
    async with M.pool.acquire() as c, c.transaction():
        u = await M.locked(c, uid)
        if not u or u["balance"] + b.delta < 0:
            raise HTTPException(400, "Баланс не может быть отрицательным")
        await c.execute("update users set balance=balance+$1 where id=$2", b.delta, uid)
        await M.hist(c, uid, "admin", {"delta": b.delta})
    return {"ok": True}


class ItemIn(BaseModel):
    name: str
    emoji: str = "🎁"
    price: int


@router.get("/items")
async def a_items():
    return [dict(r) for r in await M.pool.fetch("select * from items order by price")]


@router.post("/items")
async def a_add_item(b: ItemIn):
    if b.price <= 0:
        raise HTTPException(400, "Цена должна быть > 0")
    await M.pool.execute("insert into items(name,emoji,price) values($1,$2,$3)", b.name, b.emoji, b.price)
    return {"ok": True}


class DropIn(BaseModel):
    item_id: int
    weight: int


class CaseIn(BaseModel):
    name: str
    emoji: str = "📦"
    price: int
    drops: list[DropIn]


@router.get("/cases")
async def a_cases():
    out = []
    for cs in await M.pool.fetch("select * from cases order by id"):
        rows = await M.pool.fetch("select i.name,i.emoji,i.price,ci.weight from case_items ci join items i on i.id=ci.item_id where ci.case_id=$1", cs["id"])
        total = sum(r["weight"] for r in rows) or 1
        ev = sum(r["price"] * r["weight"] for r in rows) / total
        out.append({**dict(cs), "rtp": round(ev * 100 / cs["price"], 1), "items": [dict(r) for r in rows]})
    return out


@router.post("/cases")
async def a_add_case(b: CaseIn):
    if b.price <= 0 or not b.drops or any(d.weight <= 0 for d in b.drops):
        raise HTTPException(400, "Неверные данные кейса")
    async with M.pool.acquire() as c, c.transaction():
        cid = await c.fetchval("insert into cases(name,emoji,price) values($1,$2,$3) returning id", b.name, b.emoji, b.price)
        for d in b.drops:
            await c.execute("insert into case_items values($1,$2,$3) on conflict do nothing", cid, d.item_id, d.weight)
    return {"ok": True}


@router.post("/cases/{cid}/toggle")
async def a_toggle(cid: int):
    await M.pool.execute("update cases set active = not active where id=$1", cid)
    return {"ok": True}
    
