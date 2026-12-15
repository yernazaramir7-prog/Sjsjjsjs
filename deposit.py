from aiogram import F
from aiogram.filters import Command, CommandObject
from aiogram.types import (Message, CallbackQuery, PreCheckoutQuery, LabeledPrice,
                           InlineKeyboardMarkup, InlineKeyboardButton)
import main as M

AMOUNTS = [50, 100, 250, 500]
MIN_STARS, MAX_STARS = 1, 10000


async def send_invoice(chat_id, amount):
    await M.bot.send_invoice(
        chat_id=chat_id,
        title=f"Пополнение {amount} ⭐",
        description="Баланс Beedrop",
        payload=f"dep:{amount}",
        currency="XTR",
        prices=[LabeledPrice(label="Пополнение", amount=amount)],
        provider_token="",
    )


@M.dp.message(Command("deposit"))
async def deposit(m: Message, command: CommandObject):
    arg = (command.args or "").strip()
    if arg.isdigit():
        n = int(arg)
        if MIN_STARS <= n <= MAX_STARS:
            return await send_invoice(m.chat.id, n)
        return await m.answer(f"Сумма от {MIN_STARS} до {MAX_STARS} ⭐")
    kb = InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text=f"⭐ {a}", callback_data=f"dep:{a}") for a in AMOUNTS]])
    await m.answer("Выберите сумму или напишите /deposit 123", reply_markup=kb)


@M.dp.callback_query(F.data.startswith("dep:"))
async def dep_click(cb: CallbackQuery):
    await cb.answer()
    await send_invoice(cb.message.chat.id, int(cb.data.split(":")[1]))


@M.dp.pre_checkout_query()
async def pre(q: PreCheckoutQuery):
    await q.answer(ok=True)


@M.dp.message(F.successful_payment)
async def paid(m: Message):
    pay = m.successful_payment
    stars = pay.total_amount
    uid = m.from_user.id
    await M.get_user({"id": uid, "first_name": m.from_user.first_name or "",
                      "last_name": m.from_user.last_name or ""})
    async with M.pool.acquire() as c, c.transaction():
        await M.locked(c, uid)
        done = await c.fetchval("select 1 from history where kind='deposit' and detail->>'charge'=$1",
                                pay.telegram_payment_charge_id)
        if done:
            return
        await c.execute("update users set balance=balance+$1 where id=$2", stars, uid)
        await M.hist(c, uid, "deposit", {"stars": stars, "charge": pay.telegram_payment_charge_id})
    await m.answer(f"✅ Баланс пополнен на {stars} ⭐")
