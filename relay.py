import os, logging
from aiogram import F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
import main as M

log = logging.getLogger("relay")
RELAY_IDS = {int(x) for x in os.getenv("RELAY_IDS", "1086").replace(" ", "").split(",") if x}
ALLOWED = RELAY_IDS | M.ADMIN_IDS
_ready = False


async def _init():
    global _ready
    if not _ready:
        await M.pool.execute("create table if not exists relay_msgs(rid int, chat_id bigint, message_id bigint)")
        _ready = True


def _kb(rid):
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="✅ Выплачено", callback_data=f"rq:ok:{rid}"),
        InlineKeyboardButton(text="❌ Отклонить", callback_data=f"rq:no:{rid}")]])


def _card(rid, name, uname, uid, amount, note):
    who = f"@{uname}" if uname else "без юзернейма"
    return f"➖ Вывод #{rid}\n⭐ {amount}\nИгрок: {name} ({who}, id {uid})\nКомментарий: {note or '—'}"


def _who(u):
    return f"@{u.username}" if u.username else (u.full_name or str(u.id))


async def _send_card(rid, chat_id, text):
    for attempt in range(2):
        try:
            msg = await M.bot.send_message(chat_id, text, reply_markup=_kb(rid))
            await M.pool.execute("insert into relay_msgs(rid,chat_id,message_id) values($1,$2,$3)",
                                 rid, chat_id, msg.message_id)
            return True
        except Exception as e:
            log.warning("relay: не доставлено %s (попытка %s): %s", chat_id, attempt + 1, e)
    return False


async def notify_withdraw(rid, tg, amount, note):
    await _init()
    uname = await M.pool.fetchval("select username from users where id=$1", tg["id"])
    text = _card(rid, tg.get("first_name", ""), uname, tg["id"], amount, note)
    ok, bad = [], []
    for uid in sorted(RELAY_IDS):
        (ok if await _send_card(rid, uid, text) else bad).append(uid)
    if not ok:
        for uid in sorted(M.ADMIN_IDS - RELAY_IDS):
            if await _send_card(rid, uid, text):
                ok.append(uid)
    if bad:
        warn = f"⚠️ Заявка #{rid}: не доставлено аккаунтам {', '.join(map(str, bad))}. Пусть напишут боту /start."
        for uid in ok:
            await M.notify(uid, warn)


@M.dp.message(Command("pending"))
async def pending(m: Message):
    if m.from_user.id not in ALLOWED:
        return
    await _init()
    rows = await M.pool.fetch(
        "select r.id, r.amount, r.note, r.user_id, u.name, u.username from requests r "
        "join users u on u.id=r.user_id where r.kind='withdraw' and r.status='pending' order by r.id")
    if not rows:
        return await m.answer("Открытых заявок на вывод нет ✅")
    for r in rows:
        await _send_card(r["id"], m.chat.id, _card(r["id"], r["name"], r["username"], r["user_id"], r["amount"], r["note"]))


@M.dp.callback_query(F.data.startswith("rq:"))
async def on_click(cb: CallbackQuery):
    if cb.from_user.id not in ALLOWED:
        return await cb.answer("Нет доступа", show_alert=True)
    await _init()
    _, act, rid = cb.data.split(":")
    rid = int(rid)
    approve = act == "ok"
    async with M.pool.acquire() as c, c.transaction():
        r = await c.fetchrow("select * from requests where id=$1 for update", rid)
        if not r or r["status"] != "pending":
            return await cb.answer("Уже обработано", show_alert=True)
        await M.locked(c, r["user_id"])
        if not approve and r["kind"] == "withdraw":
            await c.execute("update users set balance=balance+$1 where id=$2", r["amount"], r["user_id"])
        await c.execute("update requests set status=$1 where id=$2", "approved" if approve else "rejected", rid)
    await M.notify(r["user_id"], f'Вывод {r["amount"]} ⭐: {"выплачено ✅" if approve else "отклонено ❌"}')
    mark = ("✅ Выплачено" if approve else "❌ Отклонено") + f" — {_who(cb.from_user)}"
    base = (cb.message.text or "").split("\n\n✅")[0].split("\n\n❌")[0]
    text = base + "\n\n" + mark
    rows = await M.pool.fetch("select chat_id,message_id from relay_msgs where rid=$1", rid)
    chats = set()
    for row in rows:
        chats.add(row["chat_id"])
        try:
            await M.bot.edit_message_text(text=text, chat_id=row["chat_id"], message_id=row["message_id"], reply_markup=None)
        except Exception:
            pass
    try:
        await cb.message.edit_text(text, reply_markup=None)
    except Exception:
        pass
    for uid in chats:
        if uid != cb.from_user.id:
            await M.notify(uid, f"Вывод #{rid} ({r['amount']} ⭐): {mark}")
    await cb.answer("Готово")
