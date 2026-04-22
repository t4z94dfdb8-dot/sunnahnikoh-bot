
import json
import os
import logging
from datetime import datetime

from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    ReplyKeyboardMarkup,
    ReplyKeyboardRemove,
)
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ConversationHandler,
    ContextTypes,
    filters,
)

# =========================
# SOZLAMALAR
# =========================
TOKEN = os.getenv("8716475589:AAGWigCKIObYPvJgOXkh3gZIiEnKTToCS2U") or "8716475589:AAGWigCKIObYPvJgOXkh3gZIiEnKTToCS2U"
ADMIN_ID = int(os.getenv("8707889119", "0")) or 8707889119
CHANNEL_USERNAME = "@SunnahNikoh"
CHANNEL_LINK = "https://t.me/SunnahNikoh"
CARD_NUMBER = "9860 1666 5316 4953"
DATA_FILE = "anketalar.json"

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

(
    GENDER,
    AGE,
    HEIGHT,
    WEIGHT,
    NATIONALITY,
    MARITAL_STATUS,
    CHILDREN,
    CITY,
    PRAYER_QURAN,
    ARABIC,
    LANG_COUNT,
    AGE_RANGE,
    ABOUT,
    REQUIREMENTS,
    FILLED_BY,
    USERNAME,
) = range(16)


# =========================
# JSON FUNKSIYALAR
# =========================
def load_data():
    if not os.path.exists(DATA_FILE):
        return []
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []


def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def add_application(application_data):
    data = load_data()
    data.append(application_data)
    save_data(data)


def get_application(user_id: int):
    data = load_data()
    for item in reversed(data):
        if item.get("telegram_user_id") == user_id:
            return item
    return None


def update_application(user_id: int, updates: dict):
    data = load_data()
    updated = None
    for item in data:
        if item.get("telegram_user_id") == user_id:
            item.update(updates)
            updated = item
            break
    save_data(data)
    return updated


def format_application(data, short=False):
    if short:
        return (
            f"Jins: {data.get('gender', '-')}\n"
            f"Yosh: {data.get('age', '-')}\n"
            f"Shahar: {data.get('city', '-')}\n"
            f"Oilaviy holati: {data.get('marital_status', '-')}\n"
            f"Username: {data.get('username', '-')}\n"
            f"To‘lov holati: {data.get('payment_status', '-')}\n"
            f"Status: {data.get('status', '-')}"
        )

    return (
        f"Jins: {data.get('gender', '-')}\n"
        f"Yosh: {data.get('age', '-')}\n"
        f"Bo‘yi: {data.get('height', '-')} sm\n"
        f"Vazni: {data.get('weight', '-')} kg\n"
        f"Millati: {data.get('nationality', '-')}\n"
        f"Oilaviy holati: {data.get('marital_status', '-')}\n"
        f"Farzandlar soni: {data.get('children', 'Yo‘q')}\n"
        f"Shahar: {data.get('city', '-')}\n"
        f"Namoz va Qur’on: {data.get('prayer_quran', '-')}\n"
        f"Arab tili: {data.get('arabic', '-')}\n"
        f"Biladigan tillari soni: {data.get('lang_count', '-')}\n"
        f"Yosh chegarasi: {data.get('age_range', '-')}\n"
        f"O‘zi haqida: {data.get('about', '-')}\n"
        f"Talablar: {data.get('requirements', '-')}\n"
        f"Anketani kim to‘ldirdi: {data.get('filled_by', '-')}\n"
        f"Username: {data.get('username', '-')}\n"
        f"To‘lov holati: {data.get('payment_status', '-')}\n"
        f"Status: {data.get('status', '-')}\n"
        f"Sana: {data.get('created_at', '-')}"
    )


# =========================
# YORDAMCHI FUNKSIYALAR
# =========================
async def send_admin_text(context: ContextTypes.DEFAULT_TYPE, text: str):
    try:
        await context.bot.send_message(chat_id=ADMIN_ID, text=text)
        return True
    except Exception as e:
        logger.error("Admin text yuborishda xato: %s", e)
        return False


async def send_admin_photo(context: ContextTypes.DEFAULT_TYPE, photo_id: str, caption: str, reply_markup=None):
    try:
        await context.bot.send_photo(
            chat_id=ADMIN_ID,
            photo=photo_id,
            caption=caption,
            reply_markup=reply_markup
        )
        return True
    except Exception as e:
        logger.error("Admin photo yuborishda xato: %s", e)
        return False


async def check_subscription(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    try:
        member = await context.bot.get_chat_member(CHANNEL_USERNAME, user_id)
        return member.status in ["member", "administrator", "creator"]
    except Exception:
        return False


# =========================
# ERROR HANDLER
# =========================
async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE):
    logger.error("Botda xato:", exc_info=context.error)
    try:
        if isinstance(update, Update) and update.effective_message:
            await update.effective_message.reply_text(
                "Botda vaqtinchalik xatolik yuz berdi. Iltimos, /start ni qayta bosing."
            )
    except Exception:
        pass


# =========================
# START
# =========================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()

    is_subscribed = await check_subscription(update, context)

    if not is_subscribed:
        keyboard = [
            [InlineKeyboardButton("📢 Kanalga qo‘shilish", url=CHANNEL_LINK)],
            [InlineKeyboardButton("✅ Tekshirish", callback_data="check_sub")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        await update.message.reply_text(
            "Botdan foydalanish uchun avval kanalimizga qo‘shiling.\n\n"
            "Quyidagi tugma orqali qo‘shilishingiz mumkin:",
            reply_markup=reply_markup
        )
        return ConversationHandler.END

    keyboard = [["👨 Erkak", "👩 Ayol"]]
    reply_markup = ReplyKeyboardMarkup(
        keyboard,
        resize_keyboard=True,
        one_time_keyboard=True
    )

    await update.message.reply_text(
        "Assalomu alaykum.\n\n"
        "Botdan to‘liq foydalanish uchun avval jinsingizni tanlang:",
        reply_markup=reply_markup
    )
    return GENDER


async def check_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    is_subscribed = await check_subscription(update, context)

    if is_subscribed:
        await query.message.reply_text("Kanalga qo‘shildingiz! Endi /start bosing ✅")
    else:
        await query.message.reply_text("Iltimos, avval kanalga qo‘shiling ❗")


# =========================
# ANKETA SAVOLLARI
# =========================
async def get_gender(update: Update, context: ContextTypes.DEFAULT_TYPE):
    gender = update.message.text.strip()

    if gender not in ["👨 Erkak", "👩 Ayol"]:
        await update.message.reply_text("Iltimos, tugmadagi variantlardan birini tanlang.")
        return GENDER

    context.user_data["gender"] = gender

    await update.message.reply_text(
        "Bu NIKOH platformasi. Anketani faqat valiyingiz "
        "(ota-ona, aka-uka) roziligi bilan to‘ldiring.\n\n"
        "Valiysiz e’lon berish dinimizga va odatimizga zid.\n"
        "O‘zingizga va boshqalarga zulm qilmang.\n\n"
        "Profilni to‘ldirish orqali siz maxfiy e’lon joylashtirasiz.\n"
        "Raqamingiz va username’ingiz faqat VIP a’zolarga ko‘rsatilishi mumkin.\n\n"
        "Yoshingiz nechida?",
        reply_markup=ReplyKeyboardRemove()
    )
    return AGE


async def get_age(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    if not text.isdigit():
        await update.message.reply_text("Iltimos, yoshingizni raqamda kiriting. Masalan: 23")
        return AGE

    context.user_data["age"] = text
    await update.message.reply_text("Bo‘yingizni kiriting (sm da). Masalan: 175")
    return HEIGHT


async def get_height(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    if not text.isdigit():
        await update.message.reply_text("Iltimos, bo‘yingizni raqamda kiriting. Masalan: 175")
        return HEIGHT

    context.user_data["height"] = text
    await update.message.reply_text("Vazningizni kiriting (kg da). Masalan: 68")
    return WEIGHT


async def get_weight(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    if not text.isdigit():
        await update.message.reply_text("Iltimos, vazningizni raqamda kiriting. Masalan: 68")
        return WEIGHT

    context.user_data["weight"] = text
    await update.message.reply_text("Millatingiz?")
    return NATIONALITY


async def get_nationality(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["nationality"] = update.message.text.strip()

    gender = context.user_data.get("gender")
    if gender == "👨 Erkak":
        keyboard = [["Bo‘ydoq", "Ajrashgan"], ["Uylangan"]]
    else:
        keyboard = [["Turmushga chiqmagan", "Ajrashgan"], ["Beva"]]

    reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True, one_time_keyboard=True)
    await update.message.reply_text("Oilaviy holatingizni tanlang:", reply_markup=reply_markup)
    return MARITAL_STATUS


async def get_marital_status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    gender = context.user_data.get("gender")

    male_options = ["Bo‘ydoq", "Ajrashgan", "Uylangan"]
    female_options = ["Turmushga chiqmagan", "Ajrashgan", "Beva"]

    if gender == "👨 Erkak" and text not in male_options:
        await update.message.reply_text("Iltimos, tugmadagi variantni tanlang.")
        return MARITAL_STATUS

    if gender == "👩 Ayol" and text not in female_options:
        await update.message.reply_text("Iltimos, tugmadagi variantni tanlang.")
        return MARITAL_STATUS

    context.user_data["marital_status"] = text

    if gender == "👩 Ayol" and text in ["Ajrashgan", "Beva"]:
        await update.message.reply_text(
            "Nechta farzandingiz bor?",
            reply_markup=ReplyKeyboardRemove()
        )
        return CHILDREN

    context.user_data["children"] = "Yo‘q"
    await update.message.reply_text(
        "Qayerdansiz? (Shahar yoki viloyat)",
        reply_markup=ReplyKeyboardRemove()
    )
    return CITY


async def get_children(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    if not text.isdigit():
        await update.message.reply_text("Iltimos, farzandlar sonini raqamda kiriting. Masalan: 2")
        return CHILDREN

    context.user_data["children"] = text
    await update.message.reply_text("Qayerdansiz? (Shahar yoki viloyat)")
    return CITY


async def get_city(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["city"] = update.message.text.strip()

    keyboard = [
        ["Ha, ikkalasini ham"],
        ["Faqat namoz o‘qiyman", "Faqat Qur’on o‘qiyman"],
        ["Yo‘q"]
    ]
    reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True, one_time_keyboard=True)

    await update.message.reply_text(
        "Namoz o‘qiysizmi va Qur’on tilovat qilasizmi?",
        reply_markup=reply_markup
    )
    return PRAYER_QURAN


async def get_prayer_quran(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    options = [
        "Ha, ikkalasini ham",
        "Faqat namoz o‘qiyman",
        "Faqat Qur’on o‘qiyman",
        "Yo‘q",
    ]

    if text not in options:
        await update.message.reply_text("Iltimos, tugmadagi variantni tanlang.")
        return PRAYER_QURAN

    context.user_data["prayer_quran"] = text

    keyboard = [["Ha", "Yo‘q"], ["Biroz bilaman"]]
    reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True, one_time_keyboard=True)
    await update.message.reply_text("Arab tilini bilasizmi?", reply_markup=reply_markup)
    return ARABIC


async def get_arabic(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    options = ["Ha", "Yo‘q", "Biroz bilaman"]

    if text not in options:
        await update.message.reply_text("Iltimos, tugmadagi variantni tanlang.")
        return ARABIC

    context.user_data["arabic"] = text
    await update.message.reply_text(
        "Nechta til bilasiz?",
        reply_markup=ReplyKeyboardRemove()
    )
    return LANG_COUNT


async def get_lang_count(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    if not text.isdigit():
        await update.message.reply_text("Iltimos, nechta til bilishingizni raqamda kiriting. Masalan: 2")
        return LANG_COUNT

    context.user_data["lang_count"] = text

    gender = context.user_data.get("gender")
    if gender == "👨 Erkak":
        msg = "Kelin uchun yosh chegarasini kiriting. Masalan: 18-25"
    else:
        msg = "Kuyov uchun yosh chegarasini kiriting. Masalan: 20-30"

    await update.message.reply_text(msg)
    return AGE_RANGE


async def get_age_range(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()

    if "-" not in text:
        await update.message.reply_text("Iltimos, yosh chegarasini shunday yozing: 18-25")
        return AGE_RANGE

    parts = text.split("-")
    if len(parts) != 2 or not parts[0].strip().isdigit() or not parts[1].strip().isdigit():
        await update.message.reply_text("Iltimos, yosh chegarasini shunday yozing: 18-25")
        return AGE_RANGE

    min_age = int(parts[0].strip())
    max_age = int(parts[1].strip())

    if min_age > max_age:
        await update.message.reply_text("Iltimos, to‘g‘ri kiriting. Masalan: 18-25")
        return AGE_RANGE

    context.user_data["age_range"] = f"{min_age}-{max_age}"
    await update.message.reply_text("O‘zingiz haqingizda qisqacha ma’lumot yozing:")
    return ABOUT


async def get_about(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["about"] = update.message.text.strip()

    gender = context.user_data.get("gender")
    if gender == "👨 Erkak":
        text = "Kelin uchun talablaringizni yozing:"
    else:
        text = "Kuyov uchun talablaringizni yozing:"

    await update.message.reply_text(text)
    return REQUIREMENTS


async def get_requirements(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["requirements"] = update.message.text.strip()

    keyboard = [["O‘zi", "Valiysi"], ["Boshqa yaqin inson"]]
    reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True, one_time_keyboard=True)
    await update.message.reply_text("Anketani kim to‘ldirmoqda?", reply_markup=reply_markup)
    return FILLED_BY


async def get_filled_by(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    options = ["O‘zi", "Valiysi", "Boshqa yaqin inson"]

    if text not in options:
        await update.message.reply_text("Iltimos, tugmadagi variantni tanlang.")
        return FILLED_BY

    context.user_data["filled_by"] = text

    await update.message.reply_text(
        "Bog‘lanish uchun Telegram username’ingizni yozing.\n"
        "Masalan: @username",
        reply_markup=ReplyKeyboardRemove()
    )
    return USERNAME


async def get_username(update: Update, context: ContextTypes.DEFAULT_TYPE):
    username = update.message.text.strip()

    if not username.startswith("@"):
        await update.message.reply_text("Iltimos, username’ni @ bilan yozing. Masalan: @username")
        return USERNAME

    context.user_data["username"] = username

    data = context.user_data.copy()
    gender = data.get("gender")
    user_id = update.effective_user.id

    payment_required = gender == "👨 Erkak"
    payment_status = "unpaid" if payment_required else "free"
    status = "waiting_payment" if payment_required else "pending_free_review"

    data["telegram_user_id"] = user_id
    data["telegram_full_name"] = update.effective_user.full_name
    data["created_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    data["status"] = status
    data["payment_required"] = payment_required
    data["payment_status"] = payment_status
    data["receipt_sent"] = False

    add_application(data)

    # userga to‘liq anketa ko‘rinishi
    await update.message.reply_text(
        "Anketangiz qabul qilindi ✅\n\n"
        "Sizning anketangiz:\n\n"
        + format_application(data)
    )

    if gender == "👩 Ayol":
        await update.message.reply_text(
            "Siz uchun e’lon joylashtirish bepul.\n"
            "Admin tasdiqlashidan so‘ng e’loningiz kanalga joylashtiriladi."
        )

        ok = await send_admin_text(
            context,
            "Yangi bepul ayol anketa 📩\n\n" + format_application(data)
        )
        if not ok:
            await update.message.reply_text("Adminga xabar yuborishda muammo bo‘ldi.")
    else:
        keyboard = [[InlineKeyboardButton("📢 E’lon joylashtirish", callback_data="post_ad")]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(
            "E’lon joylashtirish uchun quyidagi tugmani bosing:",
            reply_markup=reply_markup
        )

    return ConversationHandler.END


# =========================
# ERKAK TO‘LOV FLOW
# =========================
async def post_ad_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id
    app_data = get_application(user_id)

    if not app_data:
        await query.message.reply_text("Anketa topilmadi.")
        return

    if app_data.get("gender") != "👨 Erkak":
        await query.message.reply_text("Bu bo‘lim faqat kuyovlar uchun.")
        return

    update_application(user_id, {"status": "waiting_receipt"})

    await query.message.reply_text(
        "E’lon joylashtirish — 40,000 UZS.\n"
       
        f"To‘lov uchun karta:\n{CARD_NUMBER}\n\n"
         "ASADULLO N.\n\n"
        "To‘lovni amalga oshirib, chekni rasm ko‘rinishida yuboring va admin tasdiqlashini kuting."
    )


async def handle_receipt_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    app_data = get_application(user_id)

    if not app_data:
        return

    if app_data.get("gender") != "👨 Erkak":
        return

    if app_data.get("status") != "waiting_receipt":
        return

    photo = update.message.photo[-1]

    updated = update_application(
        user_id,
        {
            "receipt_sent": True,
            "payment_status": "waiting_approval",
            "status": "receipt_sent",
            "receipt_file_id": photo.file_id,
        }
    )

    await update.message.reply_text("Chek qabul qilindi ✅\nAdmin tasdiqlashini kuting.")

    keyboard = [[
        InlineKeyboardButton("✅ To‘lovni tasdiqlash", callback_data=f"approve_payment|{user_id}"),
        InlineKeyboardButton("❌ To‘lovni rad etish", callback_data=f"reject_payment|{user_id}")
    ]]
    reply_markup = InlineKeyboardMarkup(keyboard)

    ok = await send_admin_photo(
        context,
        photo.file_id,
        "Yangi to‘lov cheki 📸\n\n" + format_application(updated, short=True),
        reply_markup=reply_markup
    )

    if not ok:
        await update.message.reply_text("Chekni adminga yuborishda muammo bo‘ldi.")


async def handle_receipt_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    app_data = get_application(user_id)

    if not app_data:
        return

    if app_data.get("gender") == "👨 Erkak" and app_data.get("status") == "waiting_receipt":
        await update.message.reply_text("Iltimos, chekni rasm ko‘rinishida yuboring.")


async def admin_payment_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.from_user.id != ADMIN_ID:
        await query.message.reply_text("Bu tugma faqat admin uchun.")
        return

    action, user_id_str = query.data.split("|")
    user_id = int(user_id_str)

    app_data = get_application(user_id)
    if not app_data:
        await query.message.reply_text("Anketa topilmadi.")
        return

    if action == "approve_payment":
        update_application(
            user_id,
            {
                "payment_status": "approved",
                "status": "approved",
            }
        )
        await query.message.reply_text("To‘lov tasdiqlandi ✅")
        try:
            await context.bot.send_message(
                chat_id=user_id,
                text="✅ Sizning 80,000 UZS to‘lovingiz tasdiqlandi! E’lon kanalga qo‘yildi."
            )
        except Exception as e:
            logger.error("Userga approve yuborishda xato: %s", e)

    elif action == "reject_payment":
        update_application(
            user_id,
            {
                "payment_status": "rejected",
                "status": "payment_rejected",
            }
        )
        await query.message.reply_text("To‘lov rad etildi ❌")
        try:
            await context.bot.send_message(
                chat_id=user_id,
                text="❌ Siz yuborgan chek tasdiqlanmadi. Iltimos, tekshirib qayta yuboring."
            )
        except Exception as e:
            logger.error("Userga reject yuborishda xato: %s", e)


# =========================
# ADMIN TEST
# =========================
async def testadmin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        await context.bot.send_message(chat_id=ADMIN_ID, text="Admin test xabar ✅")
        await update.message.reply_text("Adminga test yuborildi.")
    except Exception as e:
        await update.message.reply_text(f"Xato: {e}")


# =========================
# ADMIN COMMANDLAR
# =========================
async def count_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return
    data = load_data()
    await update.message.reply_text(f"Jami anketalar soni: {len(data)}")


async def anketalar_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return

    data = load_data()
    if not data:
        await update.message.reply_text("Hali anketalar yo‘q.")
        return

    last_items = data[-5:]
    for i, item in enumerate(reversed(last_items), start=1):
        await update.message.reply_text(f"Anketa #{i}\n\n{format_application(item, short=True)}")


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    await update.message.reply_text(
        "Jarayon bekor qilindi.",
        reply_markup=ReplyKeyboardRemove()
    )
    return ConversationHandler.END


# =========================
# APP
# =========================
app = ApplicationBuilder().token(TOKEN).build()

conv_handler = ConversationHandler(
    entry_points=[CommandHandler("start", start)],
    states={
        GENDER: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_gender)],
        AGE: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_age)],
        HEIGHT: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_height)],
        WEIGHT: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_weight)],
        NATIONALITY: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_nationality)],
        MARITAL_STATUS: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_marital_status)],
        CHILDREN: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_children)],
        CITY: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_city)],
        PRAYER_QURAN: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_prayer_quran)],
        ARABIC: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_arabic)],
        LANG_COUNT: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_lang_count)],
        AGE_RANGE: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_age_range)],
        ABOUT: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_about)],
        REQUIREMENTS: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_requirements)],
        FILLED_BY: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_filled_by)],
        USERNAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_username)],
    },
    fallbacks=[CommandHandler("cancel", cancel)],
)

app.add_handler(conv_handler)

# callbacklar
app.add_handler(CallbackQueryHandler(check_button, pattern="^check_sub$"))
app.add_handler(CallbackQueryHandler(post_ad_callback, pattern="^post_ad$"))
app.add_handler(CallbackQueryHandler(admin_payment_callback, pattern="^(approve_payment|reject_payment)\|"))

# global handlerlar
app.add_handler(MessageHandler(filters.PHOTO, handle_receipt_photo))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_receipt_text))

# komandalar
app.add_handler(CommandHandler("count", count_cmd))
app.add_handler(CommandHandler("anketalar", anketalar_cmd))
app.add_handler(CommandHandler("testadmin", testadmin))

# error handler
app.add_error_handler(error_handler)

app.run_polling()