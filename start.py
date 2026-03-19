"""handlers/start.py — /start va /admin parol tizimi."""

import logging
from aiogram import Router, F
from aiogram.filters import CommandStart, CommandObject, Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message

from config import cfg
from keyboards.main_kb import main_menu_kb, admin_menu_kb
from services.user_service import get_or_create_user, get_user
from services.referral_service import parse_referral_payload, process_referral
from utils.filters import is_admin_id, add_session_admin
from utils.texts import welcome_text, welcome_referred_text

logger = logging.getLogger(__name__)
router = Router()


class AdminAuth(StatesGroup):
    waiting_password = State()


# ─── /start ───────────────────────────────────────────────────────────────────

@router.message(CommandStart())
async def cmd_start(message: Message, command: CommandObject, state: FSMContext) -> None:
    await state.clear()
    user = message.from_user
    payload = command.args or ""
    referrer_id = parse_referral_payload(payload)

    await get_or_create_user(
        tg_id=user.id,
        username=user.username,
        full_name=user.full_name,
        referred_by=referrer_id,
    )

    if is_admin_id(user.id):
        await _show_admin_panel(message)
        return

    if referrer_id and referrer_id != user.id:
        referrer = await get_user(referrer_id)
        if referrer:
            await process_referral(
                bot=message.bot,
                new_user_tg_id=user.id,
                referrer_tg_id=referrer_id,
            )
        text = await welcome_referred_text(user.first_name or "Do'st")
    else:
        text = await welcome_text(user.first_name or "Do'st")

    await message.answer(text, parse_mode="HTML", reply_markup=main_menu_kb())


# ─── /admin — parol so'rash ───────────────────────────────────────────────────

@router.message(Command("admin"))
async def cmd_admin_entry(message: Message, state: FSMContext) -> None:
    if is_admin_id(message.from_user.id):
        await state.clear()
        await _show_admin_panel(message)
        return
    await state.set_state(AdminAuth.waiting_password)
    await message.answer(
        "🔐 <b>Admin paneli</b>\n\n"
        "Kirish uchun parolni yuboring:",
        parse_mode="HTML",
    )


# ─── Parol tekshirish ─────────────────────────────────────────────────────────

@router.message(AdminAuth.waiting_password)
async def check_password(message: Message, state: FSMContext) -> None:
    entered = (message.text or "").strip()
    try:
        await message.delete()
    except Exception:
        pass

    if entered == cfg.ADMIN_PASSWORD:
        add_session_admin(message.from_user.id)
        await state.clear()
        logger.info("Admin kirdi (parol): %s", message.from_user.id)
        await _show_admin_panel(message)
    else:
        await state.clear()
        await message.answer(
            "❌ <b>Noto'g'ri parol!</b>\n\n"
            "Qaytadan urinish uchun /admin yuboring.",
            parse_mode="HTML",
        )


# ─── Admin panel ko'rsatish ───────────────────────────────────────────────────

async def _show_admin_panel(message: Message) -> None:
    from services.settings_service import get_admin_username
    name = message.from_user.first_name or "Admin"
    username = await get_admin_username()
    u_line = f"@{username}" if username else "⚠️ Hali o'rnatilmagan"

    await message.answer(
        f"🛡 <b>Xush kelibsiz, {name}!</b>\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "⚙️ <b>MILLIARDERLAR KLUBI</b>\n"
        "    <i>Admin Boshqaruv Paneli</i>\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"📌 <b>Murojaat username:</b> {u_line}\n\n"
        "📹 <b>Kontent:</b>\n"
        "  ├ 🎬 Video qo'shish\n"
        "  ├ 🎙 Podcast qo'shish\n"
        "  ├ 🔥 Short qo'shish\n"
        "  └ 🗑 Video o'chirish\n\n"
        "👥 <b>Foydalanuvchilar:</b>\n"
        "  ├ 👑 VIP berish\n"
        "  └ ❌ VIP olish\n\n"
        "📊 <b>Boshqaruv:</b>\n"
        "  ├ 📊 Statistika\n"
        "  ├ 📢 Broadcast\n"
        "  └ ⚙️ Admin username o'zgartirish\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━",
        parse_mode="HTML",
        reply_markup=admin_menu_kb(),
    )
