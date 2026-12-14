import os, hmac, hashlib, json, secrets, asyncio, time, logging
from urllib.parse import parse_qsl
from contextlib import asynccontextmanager

import asyncpg
from fastapi import FastAPI, Header, HTTPException, Depends, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from aiogram import Bot, Dispatcher
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.client.telegram import TelegramAPIServer
from aiogram.filters import CommandStart
from aiogram.types import Message, WebAppInfo, InlineKeyboardMarkup, InlineKeyboardButton

logging.basicConfig(level=logging.INFO)

TOKEN = os.environ["TOKEN"].strip()
DATABASE_URL = os.environ["DATABASE_URL"].strip()
ADMIN_KEY = os.environ["ADMIN_KEY"].strip()
WEBAPP_URL = os.environ["WEBAPP_URL"].strip().rstrip("/")
HOUSE_EDGE = float(os.getenv("HOUSE_EDGE", "0.05"))
MAX_REQ = 10_000_000

API_BASE = os.getenv("API_BASE", "").strip().rstrip("/")
if API_BASE:
    session = AiohttpSession(api=TelegramAPIServer.from_base(API_BASE))
    if os.getenv("API_INSECURE") == "1":
        session._connector_init["ssl"] = False
    bot = Bot(TOKEN, session=session)
else:
    bot = Bot(TOKEN)
dp = Dispatcher()
pool: asyncpg.Pool = None

SCHEMA = """
create table if not exists users(
  id bigint primary key, name text not null default '',
  balance bigint not null default 0 check (balance >= 0),
  server_seed text not null, client_seed text not null default 'beedrop',
  nonce int not null default 0, created timestamptz not null default now());
create table if not exists items(
  id serial primary key, name text not null, emoji text not null default '🎁',
  price bigint not null check (price > 0));
create table if not exists cases(
  id serial primary key, name text not null, emoji text not null default '📦',
  price bigint not null check (price > 0), active bool not null default true);
create table if not exists case_items(
  case_id int references cases(id) on delete cascade,
  item_id int references items(id), weight int not null check (weight > 0),
  primary key (case_id, item_id));
create table if not exists inventory(
  id serial primary key, user_id bigint not null references users(id),
  item_id int not null references items(id), created timestamptz not null default now());
create table if not exists requests(
  id serial primary key, user_id bigint not null references users(id),
  kind text not null, amount bigint not null, note text not null default '',
  status text not null default 'pending', created timestamptz not null default now());
create table if not exists history(
  id serial primary key, user_id bigint not null, kind text not null,
  detail jsonb not null, created timestamptz not null default now());
"""

SEED_ITEMS = [("Конфета", "🍬", 20), ("Кепка", "🧢", 60), ("Наушники", "🎧", 120),
              ("Часы", "⌚", 250), ("Телефон", "📱", 600), ("Ноутбук", "💻", 1500), ("Корона", "👑", 4000)]
SEED_CASES = [("Старт", "📦", 100, {"Конфета": 40, "Кепка": 30, "Наушники": 18, "Часы": 8, "Телефон": 4}),
              ("Премиум", "🎁", 500, {"Наушники": 38, "Часы": 32, "Телефон": 20, "Ноутбук": 7, "Корона": 3})]


async def init_db():
    async with pool.acquire() as c:
        await c.execute(SCHEMA)
        if await c.fetchval("select count(*) from items") == 0:
            ids = {}
            for n, e, p in SEED_ITEMS:
                ids[n] = await c.fetchval("insert into items(name,emoji,price) values($1,$2,$3) returning id", n, e, p)
            for n, e, p, drops in SEED_CASES:
                cid = await c.fetchval("insert into cases(name,emoji,price) values($1,$2,$3) returning id", n, e, p)
                for iname, w in drops.items():
                    await c.execute("insert into case_items values($1,$2,$3)", cid, ids[iname], w)


@dp.message(CommandStart())
async def start(m: Message):
    kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🐝 Открыть beedrop", web_app=WebAppInfo(url=WEBAPP_URL))]])
    await m.answer("Добро пожаловать в beedrop! Кейсы и апгрейдер ниже 👇", reply_markup=kb)


@asynccontextmanager
async def lifespan(app):
    global pool
    pool = await asyncpg.create_pool(DATABASE_URL, min_size=1, max_size=5, statement_cache_size=0)
    await init_db()
    await bot.delete_webhook(drop_pending_updates=True)
    task = asyncio.create_task(dp.start_polling(bot, handle_signals=False))
    yield
    task.cancel()
    await bot.session.close()
    await pool.close()


app = FastAPI(lifespan=lifespan)


def roll(server_seed: str, client_seed: str, nonce: int) -> float:
    h = hmac.new(server_seed.encode(), f"{client_seed}:{nonce}".encode(), hashlib.sha256).hexdigest()
    return int(h[:13], 16) / 16 ** 13


def sha(s: str) -> str:
    return hashlib.sha256(s.encode()).hexdigest()


def auth(x_init_data: str = Header("")):
    data = dict(parse_qsl(x_init_data, keep_blank_values=True))
    h = data.pop("hash", None)
    check = "\n".join(f"{k}={v}" for k, v in sorted(data.items()))
    secret = hmac.new(b"WebAppData", TOKEN.encode(), hashlib.sha256).digest()
    ok = h and hmac.compare_digest(hmac.new(secret, check.encode(), hashlib.sha256).hexdigest(), h)
    if not ok or time.time() - int(data.get("auth_date", 0)) > 86400:
        raise HTTPException(401, "Откройте приложение через Telegram")
    return json.loads(data["user"])


FAILS: dict = {}


def admin(request: Request, x_admin_key: str = Header("")):
    ip = (request.headers.get("x-forwarded-for") or request.client.host or "?").split(",")[0].strip()
    n, t0 = FAILS.get(ip, (0, time.time()))
    if time.time() - t0 > 600:
        n, t0 = 0, time.time()
    if n >= 5:
        raise HTTPException(429, "Слишком много попыток, подождите 10 минут")
    if not hmac.compare_digest(x_admin_key.encode(), ADMIN_KEY.encode()):
        FAILS[ip] = (n + 1, t0)
        raise HTTPException(401, "Неверный пароль")
    FAILS.pop(ip, None)


async def get_user(tg):
    row = await pool.fetchrow("select * from users where id=$1", tg["id"])
    if not row:
        name = f'{tg.get("first_name", "")} {tg.get("last_name", "")}'.strip()
        row = await pool.fetchrow(
            "insert into users(id,name,server_seed) values($1,$2,$3) on conflict(id) do update set name=excluded.name returning *",
            tg["id"], name, secrets.token_hex(32))
    return row


async def locked(c, uid):
    return await c.fetchrow("select * from users where id=$1 for update", uid)


async def hist(c, uid, kind, detail):
    await c.execute("insert into history(user_id,kind,detail) values($1,$2,$3::jsonb)", uid, kind, json.dumps(detail))


async def notify(uid, text):
    try:
        await bot.send_message(uid, text)
    except Exception:
        pass


@app.get("/health")
async def health():
    return {"ok": True}


@app.get("/api/me")
async def me(tg=Depends(auth)):
    u = await get_user(tg)
    inv = await pool.fetch("select v.id, i.id item_id, i.name, i.emoji, i.price from inventory v join items i on i.id=v.item_id where v.user_id=$1 order by v.id desc", u["id"])
    reqs = await pool.fetch("select id,kind,amount,note,status,created from requests where user_id=$1 order by id desc limit 10", u["id"])
    hs = await pool.fetch("select kind,detail,created from history where user_id=$1 order by id desc limit 20", u["id"])
    return {"id": u["id"], "name": u["name"], "balance": u["balance"], "client_seed": u["client_seed"],
            "nonce": u["nonce"], "seed_hash": sha(u["server_seed"]), "house_edge": HOUSE_EDGE,
            "inventory": [dict(r) for r in inv], "requests": [dict(r) for r in reqs],
            "history": [{"kind": r["kind"], "detail": json.loads(r["detail"]), "created": r["created"]} for r in hs]}


@app.get("/api/cases")
async def cases(tg=Depends(auth)):
    out = []
    for cs in await pool.fetch("select * from cases where active order by price"):
        rows = await pool.fetch("select i.id,i.name,i.emoji,i.price,ci.weight from case_items ci join items i on i.id=ci.item_id where ci.case_id=$1 order by i.id", cs["id"])
        total = sum(r["weight"] for r in rows)
        out.append({**dict(cs), "items": [{**dict(r), "odds": round(r["weight"] * 100 / total, 2)} for r in rows]})
    return out


@app.get("/api/items")
async def items(tg=Depends(auth)):
    return [dict(r) for r in await pool.fetch("select id,name,emoji,price from items order by price")]


class OpenIn(BaseModel):
    case_id: int


@app.post("/api/open")
async def open_case(b: OpenIn, tg=Depends(auth)):
    await get_user(tg)
    async with pool.acquire() as c, c.transaction():
        u = await locked(c, tg["id"])
        cs = await c.fetchrow("select * from cases where id=$1 and active", b.case_id)
        if not cs:
            raise HTTPException(404, "Кейс не найден")
        if u["balance"] < cs["price"]:
            raise HTTPException(400, "Недостаточно монет")
        rows = await c.fetch("select i.id,i.name,i.emoji,i.price,ci.weight from case_items ci join items i on i.id=ci.item_id where ci.case_id=$1 order by i.id", b.case_id)
        total = sum(r["weight"] for r in rows)
        r = roll(u["server_seed"], u["client_seed"], u["nonce"]) * total
        acc, win = 0, rows[-1]
        for it in rows:
            acc += it["weight"]
            if r < acc:
                win = it
                break
        inv = await c.fetchval("insert into inventory(user_id,item_id) values($1,$2) returning id", u["id"], win["id"])
        await c.execute("update users set balance=balance-$1, nonce=nonce+1 where id=$2", cs["price"], u["id"])
        await hist(c, u["id"], "case", {"case": cs["name"], "price": cs["price"], "item": win["name"], "emoji": win["emoji"],
                                        "nonce": u["nonce"], "client_seed": u["client_seed"]})
    return {"inv_id": inv, "item": {k: win[k] for k in ("id", "name", "emoji", "price")}}


class SellIn(BaseModel):
    inv_id: int


@app.post("/api/sell")
async def sell(b: SellIn, tg=Depends(auth)):
    async with pool.acquire() as c, c.transaction():
        u = await locked(c, tg["id"])
        r = await c.fetchrow("select v.id, i.price, i.name from inventory v join items i on i.id=v.item_id where v.id=$1 and v.user_id=$2 for update of v", b.inv_id, tg["id"])
        if not r:
            raise HTTPException(404, "Предмет не найден")
        await c.execute("delete from inventory where id=$1", r["id"])
        await c.execute("update users set balance=balance+$1 where id=$2", r["price"], u["id"])
        await hist(c, u["id"], "sell", {"item": r["name"], "price": r["price"]})
    return {"ok": True, "price": r["price"]}


class UpIn(BaseModel):
    inv_ids: list[int]
    target_item_id: int


@app.post("/api/upgrade")
async def upgrade(b: UpIn, tg=Depends(auth)):
    ids = list(set(b.inv_ids))
    if not ids or len(ids) > 20:
        raise HTTPException(400, "Выберите от 1 до 20 предметов")
    async with pool.acquire() as c, c.transaction():
        u = await locked(c, tg["id"])
        rows = await c.fetch("select v.id, i.price, i.name from inventory v join items i on i.id=v.item_id where v.id=any($1) and v.user_id=$2 for update of v", ids, tg["id"])
        if len(rows) != len(ids):
            raise HTTPException(400, "Предметы не найдены")
        tgt = await c.fetchrow("select * from items where id=$1", b.target_item_id)
        if not tgt:
            raise HTTPException(404, "Цель не найдена")
        stake = sum(r["price"] for r in rows)
        if tgt["price"] <= stake:
            raise HTTPException(400, "Цель должна быть дороже вашей ставки")
        chance = stake / tgt["price"] * (1 - HOUSE_EDGE)
        if chance < 0.01:
            raise HTTPException(400, "Шанс меньше 1% — выберите цель ближе")
        r = roll(u["server_seed"], u["client_seed"], u["nonce"])
        win = r < chance
        await c.execute("delete from inventory where id=any($1)", ids)
        if win:
            await c.execute("insert into inventory(user_id,item_id) values($1,$2)", u["id"], tgt["id"])
        await c.execute("update users set nonce=nonce+1 where id=$1", u["id"])
        await hist(c, u["id"], "upgrade", {"stake": stake, "target": tgt["name"], "chance": round(chance * 100, 2), "roll": round(r * 100, 4),
                                           "win": win, "nonce": u["nonce"], "client_seed": u["client_seed"]})
    return {"win": win, "chance": round(chance * 100, 2), "roll": round(r * 100, 4),
            "item": {k: tgt[k] for k in ("id", "name", "emoji", "price")}}


class SeedIn(BaseModel):
    client_seed: str


@app.post("/api/seed/client")
async def set_client_seed(b: SeedIn, tg=Depends(auth)):
    s = b.client_seed.strip()[:32]
    if not s:
        raise HTTPException(400, "Пустой сид")
    async with pool.acquire() as c, c.transaction():
        await locked(c, tg["id"])
        await c.execute("update users set client_seed=$1, nonce=0 where id=$2", s, tg["id"])
    return {"ok": True}


@app.post("/api/seed/rotate")
async def rotate_seed(tg=Depends(auth)):
    async with pool.acquire() as c, c.transaction():
        u = await locked(c, tg["id"])
        new = secrets.token_hex(32)
        await c.execute("update users set server_seed=$1, nonce=0 where id=$2", new, u["id"])
    return {"revealed": u["server_seed"], "old_hash": sha(u["server_seed"]), "new_hash": sha(new)}


class ReqIn(BaseModel):
    kind: str
    amount: int
    note: str = ""


@app.post("/api/request")
async def make_request(b: ReqIn, tg=Depends(auth)):
    if b.kind not in ("deposit", "withdraw") or not (0 < b.amount <= MAX_REQ):
        raise HTTPException(400, "Неверная заявка")
    async with pool.acquire() as c, c.transaction():
        u = await locked(c, tg["id"])
        if await c.fetchval("select count(*) from requests where user_id=$1 and status='pending'", u["id"]) >= 5:
            raise HTTPException(400, "Слишком много открытых заявок")
        if b.kind == "withdraw":
            if u["balance"] < b.amount:
                raise HTTPException(400, "Недостаточно монет")
            await c.execute("update users set balance=balance-$1 where id=$2", b.amount, u["id"])
        await c.execute("insert into requests(user_id,kind,amount,note) values($1,$2,$3,$4)", u["id"], b.kind, b.amount, b.note[:200])
    return {"ok": True}


@app.get("/api/admin/stats", dependencies=[Depends(admin)])
async def a_stats():
    r = await pool.fetchrow("select count(*) n, coalesce(sum(balance),0) bal from users")
    p = await pool.fetchval("select count(*) from requests where status='pending'")
    return {"users": r["n"], "balances": r["bal"], "pending": p}


@app.get("/api/admin/requests", dependencies=[Depends(admin)])
async def a_requests(status: str = "pending"):
    rows = await pool.fetch("select r.*, u.name from requests r join users u on u.id=r.user_id where r.status=$1 order by r.id desc limit 100", status)
    return [dict(r) for r in rows]


class ResolveIn(BaseModel):
    approve: bool


@app.post("/api/admin/requests/{rid}", dependencies=[Depends(admin)])
async def a_resolve(rid: int, b: ResolveIn):
    async with pool.acquire() as c, c.transaction():
        r = await c.fetchrow("select * from requests where id=$1 for update", rid)
        if not r or r["status"] != "pending":
            raise HTTPException(400, "Заявка уже обработана")
        await locked(c, r["user_id"])
        if b.approve and r["kind"] == "deposit":
            await c.execute("update users set balance=balance+$1 where id=$2", r["amount"], r["user_id"])
        if not b.approve and r["kind"] == "withdraw":
            await c.execute("update users set balance=balance+$1 where id=$2", r["amount"], r["user_id"])
        await c.execute("update requests set status=$1 where id=$2", "approved" if b.approve else "rejected", rid)
    verb = {"deposit": "Пополнение", "withdraw": "Вывод"}[r["kind"]]
    await notify(r["user_id"], f'{verb} {r["amount"]} монет: {"одобрено ✅" if b.approve else "отклонено ❌"}')
    return {"ok": True}


@app.get("/api/admin/users", dependencies=[Depends(admin)])
async def a_users(q: str = ""):
    rows = await pool.fetch("select id,name,balance,nonce,created from users where name ilike $1 or id::text=$2 order by balance desc limit 50", f"%{q}%", q)
    return [dict(r) for r in rows]


class BalIn(BaseModel):
    delta: int


@app.post("/api/admin/users/{uid}/balance", dependencies=[Depends(admin)])
async def a_balance(uid: int, b: BalIn):
    async with pool.acquire() as c, c.transaction():
        u = await locked(c, uid)
        if not u or u["balance"] + b.delta < 0:
            raise HTTPException(400, "Баланс не может быть отрицательным")
        await c.execute("update users set balance=balance+$1 where id=$2", b.delta, uid)
        await hist(c, uid, "admin", {"delta": b.delta})
    return {"ok": True}


class ItemIn(BaseModel):
    name: str
    emoji: str = "🎁"
    price: int


@app.get("/api/admin/items", dependencies=[Depends(admin)])
async def a_items():
    return [dict(r) for r in await pool.fetch("select * from items order by price")]


@app.post("/api/admin/items", dependencies=[Depends(admin)])
async def a_add_item(b: ItemIn):
    if b.price <= 0:
        raise HTTPException(400, "Цена должна быть > 0")
    await pool.execute("insert into items(name,emoji,price) values($1,$2,$3)", b.name, b.emoji, b.price)
    return {"ok": True}


class DropIn(BaseModel):
    item_id: int
    weight: int


class CaseIn(BaseModel):
    name: str
    emoji: str = "📦"
    price: int
    drops: list[DropIn]


@app.get("/api/admin/cases", dependencies=[Depends(admin)])
async def a_cases():
    out = []
    for cs in await pool.fetch("select * from cases order by id"):
        rows = await pool.fetch("select i.name,i.emoji,i.price,ci.weight from case_items ci join items i on i.id=ci.item_id where ci.case_id=$1", cs["id"])
        total = sum(r["weight"] for r in rows) or 1
        ev = sum(r["price"] * r["weight"] for r in rows) / total
        out.append({**dict(cs), "rtp": round(ev * 100 / cs["price"], 1), "items": [dict(r) for r in rows]})
    return out


@app.post("/api/admin/cases", dependencies=[Depends(admin)])
async def a_add_case(b: CaseIn):
    if b.price <= 0 or not b.drops or any(d.weight <= 0 for d in b.drops):
        raise HTTPException(400, "Неверные данные кейса")
    async with pool.acquire() as c, c.transaction():
        cid = await c.fetchval("insert into cases(name,emoji,price) values($1,$2,$3) returning id", b.name, b.emoji, b.price)
        for d in b.drops:
            await c.execute("insert into case_items values($1,$2,$3) on conflict do nothing", cid, d.item_id, d.weight)
    return {"ok": True}


@app.post("/api/admin/cases/{cid}/toggle", dependencies=[Depends(admin)])
async def a_toggle(cid: int):
    await pool.execute("update cases set active = not active where id=$1", cid)
    return {"ok": True}


@app.get("/admin")
async def admin_page():
    return FileResponse("static/admin.html")


app.mount("/", StaticFiles(directory="static", html=True), name="static")
# ---- вход без initData (приватный Telegram) ----
from urllib.parse import urlencode, unquote


def sign_login(uid: int) -> str:
    ts = int(time.time())
    sig = hmac.new(b"login:" + TOKEN.encode(), f"{uid}:{ts}".encode(), hashlib.sha256).hexdigest()
    return f"{uid}.{ts}.{sig}"


def auth2(x_init_data: str = Header(""), x_login: str = Header(""), x_name: str = Header("")):
    if x_init_data:
        return auth(x_init_data)
    try:
        uid, ts, sig = x_login.split(".")
        good = hmac.new(b"login:" + TOKEN.encode(), f"{uid}:{ts}".encode(), hashlib.sha256).hexdigest()
        if hmac.compare_digest(good, sig) and time.time() - int(ts) < 30 * 86400:
            return {"id": int(uid), "first_name": unquote(x_name)[:40]}
    except Exception:
        pass
    raise HTTPException(401, "Сессия устарела: отправьте боту /start и откройте приложение заново")
# ---- вход без initData (приватный Telegram) ----
from urllib.parse import urlencode, unquote


def sign_login(uid: int) -> str:
    ts = int(time.time())
    sig = hmac.new(b"login:" + TOKEN.encode(), f"{uid}:{ts}".encode(), hashlib.sha256).hexdigest()
    return f"{uid}.{ts}.{sig}"


def auth2(x_init_data: str = Header(""), x_login: str = Header(""), x_name: str = Header("")):
    if x_init_data:
        return auth(x_init_data)
    try:
        uid, ts, sig = x_login.split(".")
        good = hmac.new(b"login:" + TOKEN.encode(), f"{uid}:{ts}".encode(), hashlib.sha256).hexdigest()
        if hmac.compare_digest(good, sig) and time.time() - int(ts) < 30 * 86400:
            return {"id": int(uid), "first_name": unquote(x_name)[:40]}
    except Exception:
        pass
    raise HTTPException(401, "Сессия устарела: отправьте боту /start и откройте приложение заново")


app.dependency_overrides[auth] = auth2

dp.message.handlers.clear()


@dp.message(CommandStart())
async def start2(m: Message):
    u = m.from_user
    url = f"{WEBAPP_URL}/?" + urlencode({"t": sign_login(u.id), "n": (u.first_name or "")[:40]})
    kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🐝 Открыть beedrop", web_app=WebAppInfo(url=url))]])
    await m.answer("Добро пожаловать в beedrop! Кейсы и апгрейдер ниже 👇", reply_markup=kb)# ---- оплата звёздами ----
from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, LabeledPrice, PreCheckoutQuery

pay_router = Router()
STAR_PACKS = (50, 100, 250, 500)


@pay_router.message(Command("deposit"))
async def deposit(m: Message):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f"⭐ {s}", callback_data=f"dep:{s}")] for s in STAR_PACKS])
    await m.answer("Выберите сумму пополнения:", reply_markup=kb)


@pay_router.callback_query(F.data.startswith("dep:"))
async def dep_pick(c: CallbackQuery):
    s = int(c.data.split(":")[1])
    if s not in STAR_PACKS:
        return await c.answer("Неверная сумма", show_alert=True)
    await c.answer()
    await c.message.answer_invoice(
        title=f"Пополнение {s} ⭐", description="Баланс Beedrop",
        payload=f"dep:{s}", currency="XTR",
        prices=[LabeledPrice(label="Баланс", amount=s)], provider_token="")


@pay_router.pre_checkout_query()
async def pre(q: PreCheckoutQuery):
    await q.answer(ok=True)


@pay_router.message(F.successful_payment)
async def paid(m: Message):
    sp = m.successful_payment
    s = sp.total_amount
    async with pool.acquire() as c, c.transaction():
        await c.execute(
            "create table if not exists stars_payments("
            "charge_id text primary key, user_id bigint not null, "
            "amount bigint not null, created timestamptz not null default now())")
        ok = await c.fetchval(
            "insert into stars_payments(charge_id,user_id,amount) values($1,$2,$3) "
            "on conflict do nothing returning 1",
            sp.telegram_payment_charge_id, m.from_user.id, s)
        if not ok:
            return
        await c.execute(
            "insert into users(id,name,server_seed) values($1,$2,$3) on conflict do nothing",
            m.from_user.id, m.from_user.full_name, secrets.token_hex(32))
        await c.execute("update users set balance=balance+$1 where id=$2", s, m.from_user.id)
        await hist(c, m.from_user.id, "deposit", {"stars": s})
    await m.answer(f"✅ Баланс пополнен на {s} ⭐")


dp.include_router(pay_router)
