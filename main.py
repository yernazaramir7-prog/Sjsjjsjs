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
    await m.answer("Добро пожаловать в beedrop! Кейсы и апгрейдер ниже 👇", reply_markup=kb)
