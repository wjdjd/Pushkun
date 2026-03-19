"""
utils/texts.py — Barcha bot xabarlari (async, dinamik admin username)

Har bir funksiya await bilan chaqiriladi.
Admin username DBdan olinadi — dinamik.
"""

from config import cfg


async def _admin_contact() -> str:
    from services.settings_service import get_admin_username
    uname = await get_admin_username()
    if uname:
        return f"📩 Murojaat uchun: @{uname}"
    return "📩 <i>Murojaat uchun admin hozircha mavjud emas.</i>"


async def get_contact_kb():
    from services.settings_service import get_admin_username
    from aiogram.utils.keyboard import InlineKeyboardBuilder
    uname = await get_admin_username()
    if not uname:
        return None
    b = InlineKeyboardBuilder()
    b.button(text="📩 Admin bilan bog'lanish", url=f"https://t.me/{uname}")
    return b.as_markup()


async def get_vip_kb():
    from services.settings_service import get_admin_username
    from aiogram.utils.keyboard import InlineKeyboardBuilder
    uname = await get_admin_username()
    b = InlineKeyboardBuilder()
    if uname:
        b.button(text="💎 VIP OLISH — To'lov qilish", url=f"https://t.me/{uname}")
    b.button(
        text=f"🎁 BEPUL VIP — {cfg.REFERRAL_VIP_THRESHOLD} do'st taklif qiling",
        callback_data="referral_info",
    )
    if uname:
        b.button(text="📩 Admin bilan bog'lanish", url=f"https://t.me/{uname}")
    b.adjust(1)
    return b.as_markup()


# ─── XUSH KELIBSIZ ────────────────────────────────────────────────────────────

async def welcome_text(name: str) -> str:
    c = await _admin_contact()
    return (
        f"👑 <b>Assalomu alaykum, {name}!</b>\n\n"
        "Siz <b>Milliarderlar Klubi</b>ga qadam qo'ydingiz.\n"
        "Bu — Telegram'dagi eng noyob bilim platformasi.\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "Bu yerda siz:\n"
        "🎬 Dunyo milliardyorlarining intervyularini ko'rasiz\n"
        "🧠 Boylar fikrlash tarzini o'rganasiz\n"
        "📈 Investitsiya va biznes sirlarini o'rganasiz\n"
        "🔥 Har kuni yangi motivatsiya va bilim olasiz\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n\n"
        "<i>💡 Bilim — eng qimmatli investitsiya.</i>\n\n"
        f"{c}"
    )


async def welcome_referred_text(name: str) -> str:
    c = await _admin_contact()
    return (
        f"🎉 <b>Xush kelibsiz, {name}!</b>\n\n"
        "Siz do'stingiz tavsiyasi orqali\n"
        "<b>Milliarderlar Klubi</b>ga qo'shildingiz!\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "Bu <b>yashirin bilim platformasi</b> —\n"
        "faqat maqsadli insonlar uchun.\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"{c}"
    )


# ─── VIP ──────────────────────────────────────────────────────────────────────

async def vip_info_text() -> str:
    c = await _admin_contact()
    t = cfg.REFERRAL_VIP_THRESHOLD
    return (
        "╔══════════════════════╗\n"
        "║   💎  VIP  A'ZOLIK  💎   ║\n"
        "╚══════════════════════╝\n\n"
        "🔒 <b>Bu yerda oddiy a'zolar ko'rmagan\n"
        "   narsalar yashiringan.</b>\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "✅ <b>VIP a'zoga nima beriladi?</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n\n"
        "🎬 <b>200+ eksklyuziv to'liq intervyu</b>\n"
        "   Elon Musk, Bezos, Buffett va boshqalar\n\n"
        "🎙 <b>Premium podcastlar to'plami</b>\n"
        "   Biznes, investitsiya, psixologiya\n\n"
        "🧠 <b>Milliarder aqlini shakllantirish</b>\n"
        "   Maxsus darslar va tahlillar\n\n"
        "📈 <b>Biznes strategiyalari</b>\n"
        "   Real hayotdan olingan saboqlar\n\n"
        "🚫 <b>Reklama yo'q — faqat sof bilim</b>\n\n"
        "💬 <b>VIP chat — to'g'ridan muloqot</b>\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🎁 <b>BEPUL:</b> {t} ta do'st taklif qiling\n"
        f"💳 <b>TO'LOV:</b> Admin orqali\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"{c}\n\n"
        "⬇️ Quyidagi tugmani bosing:"
    )


async def vip_locked_text() -> str:
    c = await _admin_contact()
    t = cfg.REFERRAL_VIP_THRESHOLD
    return (
        "🔒 <b>Bu kontent — VIP a'zolar uchun</b>\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🎁 <b>BEPUL:</b> {t} ta do'st taklif qiling\n"
        f"💳 <b>TO'LOV:</b> Admin orqali\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"{c}\n\n"
        "⬇️ VIP olish uchun:"
    )


# ─── REFERRAL ─────────────────────────────────────────────────────────────────

async def referral_info_text(link: str, count: int) -> str:
    c = await _admin_contact()
    t = cfg.REFERRAL_VIP_THRESHOLD
    done      = min(count, t)
    remaining = max(0, t - count)
    bar       = "🟡" * done + "⚫️" * remaining

    if count >= t:
        status = "✅ <b>VIP oldiniz! Tabriklaymiz!</b>"
    elif remaining == 1:
        status = "🔥 <b>Faqat 1 ta qoldi — VIP yaqin!</b>"
    else:
        status = f"⏳ Yana <b>{remaining} ta</b> taklif → VIP!"

    return (
        "🔗 <b>Sizning taklif havolangiz</b>\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        f"<code>{link}</code>\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"{bar}  <b>{count}/{t}</b>\n\n"
        f"{status}\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "📌 Faqat yangi foydalanuvchilar hisoblanadi\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"{c}"
    )


# ─── KONTENT ──────────────────────────────────────────────────────────────────

async def video_list_text(items: list, kind: str) -> str:
    c    = await _admin_contact()
    icon = "🎬" if kind == "video" else "🎙"
    name = "Intervyular" if kind == "video" else "Podcastlar"
    lines = [f"{icon} <b>Mavjud {name}:</b>\n"]
    for v in items:
        lock = "🔒" if v["is_vip"] else "🔓"
        lines.append(f"{lock} <code>{v['code']}</code> — {v['title']}")
    lines.append(f"\n📌 Kodni yuboring → kontent ochiladi\n\n{c}")
    return "\n".join(lines)


async def video_caption_text(title: str, category: str, views: int) -> str:
    c = await _admin_contact()
    return (
        f"🎬 <b>{title}</b>\n\n"
        f"📂 {category}  •  👁 {views} ko'rilgan\n\n"
        f"{c}"
    )


async def no_content_text() -> str:
    c = await _admin_contact()
    return f"📭 <b>Hozircha kontent yo'q</b>\n\nTez orada yangilanadi.\n\n{c}"


async def not_found_text() -> str:
    c = await _admin_contact()
    return (
        "❌ <b>Bunday kodli kontent topilmadi</b>\n\n"
        "Kodni to'g'ri kiritganingizga ishonch hosil qiling.\n\n"
        f"{c}"
    )


async def search_hint_text() -> str:
    c = await _admin_contact()
    return (
        "🔍 <b>Qidirish</b>\n\n"
        "Video yoki podcast <b>kodini</b> yuboring.\n"
        "<i>Masalan: <code>ELON001</code></i>\n\n"
        f"{c}"
    )


# ─── SHORTS ───────────────────────────────────────────────────────────────────

async def short_card_text(title: str, text: str, num: int, total: int) -> str:
    c = await _admin_contact()
    return (
        f"🔥 <b>{title}</b>\n\n"
        f"{text}\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        f"<i>— Milliarderlar Klubi</i>  •  {num}/{total}\n\n"
        f"{c}"
    )


async def no_shorts_text() -> str:
    c = await _admin_contact()
    return f"📭 <b>Shorts bo'limi hozircha bo'sh</b>\n\nTez orada qo'shiladi.\n\n{c}"


# ─── MARKETING ────────────────────────────────────────────────────────────────

async def hamkorlik_text() -> str:
    c = await _admin_contact()
    return (
        "🤝 <b>Hamkorlik — Katta Imkoniyat</b>\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "<b>Milliarderlar Klubi</b> bilan hamkorlik qiling\n"
        "va 50,000+ maqsadli auditoriyaga yeting.\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n\n"
        "🎙 <b>Podcast buyurtma</b>\n"
        "🎬 <b>Intervyu buyurtma</b>\n"
        "🤝 <b>Uzoq muddatli hamkorlik</b>\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"{c}"
    )


async def reklama_text() -> str:
    c = await _admin_contact()
    return (
        "📢 <b>Reklama — Maqsadli Auditoriya</b>\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "• 50,000+ faol foydalanuvchi\n"
        "• Yosh: 18–45\n"
        "• Biznes, investitsiya, o'sish\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"{c}"
    )


async def buyurtma_text() -> str:
    c = await _admin_contact()
    return (
        "📦 <b>Buyurtma berish</b>\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "Podcast yoki intervyu buyurtma\n"
        "berish uchun admin bilan bog'laning.\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"{c}"
    )


# ─── ADMIN STATISTIKA ─────────────────────────────────────────────────────────

def stats_text(s: dict) -> str:
    top     = s.get("top_video")
    top_str = f"<b>{top['title']}</b> ({top['views']} ko'rish)" if top else "—"
    return (
        "📊 <b>STATISTIKA PANELI</b>\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "👥 <b>Foydalanuvchilar</b>\n"
        f"   Jami:  <b>{s['total_users']:,}</b>\n"
        f"   Bugun: <b>+{s['today_users']}</b>\n"
        f"   VIP:   <b>{s['vip_users']}</b>\n\n"
        "🎬 <b>Kontent</b>\n"
        f"   Video:    <b>{s['total_videos']}</b>\n"
        f"   Podcast:  <b>{s['total_podcasts']}</b>\n"
        f"   Shorts:   <b>{s['total_shorts']}</b>\n"
        f"   Ko'rishlar: <b>{s['total_views']:,}</b>\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🏆 Top: {top_str}\n"
        "━━━━━━━━━━━━━━━━━━━━━━"
    )
