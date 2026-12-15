import os
from aiogram import F
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
import main as M

RELAY_IDS = {int(x) for x in os.getenv("RELAY_IDS", "1086").replace(" ", "").split(",") if x}
ALLOWED = RELAY_IDS | M.ADMIN_IDS


async def notify_withdraw(rid, tg, amount, note):
    kb = InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="✅ Выплачено", callback_data=f"rq:ok:{rid}"),
        InlineKeyboardButton(text="❌ Отклонить", callback_data=f"rq:no:{rid}")]])
    uname = await M.pool.fetchval("select username from users where id=$1", tg["id"])
    who = f"@{uname}" if uname else "без юзернейма"
    text = f"➖ Вывод #{rid}\n⭐ {amount}\nИгрок: {tg.get('first_name', '')} ({who}, id {tg['id']})\nКомментарий: {note or '—'}"
    for uid in RELAY_IDS:
        try:
            await M.bot.send_message(uid, text, reply_markup=kb)
        except Exception:
            pass


@M.dp.callback_query(F.data.startswith("rq:"))
async def on_click(cb: CallbackQuery):
    if cb.from_user.id not in ALLOWED:
        return await cb.answer("Нет доступа", show_alert=True)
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
    await cb.message.edit_text(cb.message.text + ("\n\n✅ Выплачено" if approve else "\n\n❌ Отклонено"))
    await cb.answer("Готово")
