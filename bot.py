



import json
import os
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

TOKEN = os.getenv("8716475589:AAGWigCKIObYPvJgOXkh3gZIiEnKTToCS2U")
ADMIN_ID = int(os.getenv("8707889119", "0"))
CHANNEL_USERNAME = "@SunnahNikoh"
CHANNEL_LINK = "https://t.me/SunnahNikoh"
DATA_FILE = "anketalar.json"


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



def format_application(data, short=False):
    text = (
        f"Jins: {data.get('gender', '-')}\n"
        f"Yosh: {data.get('age', '-')}\n"
        f"Bo‘y: {data.get('height', '-')} sm\n"
        f"Vazn: {data.get('weight', '-')} kg\n"
        f"Millat: {data.get('nationality', '-')}\n"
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
        f"Sana: {data.get('created_at', '-')}"
    )

    if short:
        text = (
            f"Jins: {data.get('gender', '-')}\n"
            f"Yosh: {data.get('age', '-')}\n"
            f"Shahar: {data.get('city', '-')}\n"
            f"Oilaviy holati: {data.get('marital_status', '-')}\n"
            f"Username: {data.get('username', '-')}\n"
            f"Sana: {data.get('created_at', '-')}"
        )

    return text


async def check_subscription(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    try:
        member = await context.bot.get_chat_member(CHANNEL_USERNAME, user_id)
        return member.status in ["member", "administrator", "creator"]
    except Exception:
        return False


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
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
        await query.message.reply_text(
            "Kanalga qo‘shildingiz! Endi /start bosing va davom eting ✅"
        )
    else:
        await query.message.reply_text("Iltimos, avval kanalga qo‘shiling ❗")


async def get_gender(update: Update, context: ContextTypes.DEFAULT_TYPE):
    gender = update.message.text.strip()

    if gender not in ["👨 Erkak", "👩 Ayol"]:
        await update.message.reply_text("Iltimos, tugmalardan birini tanlang.")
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

    reply_markup = ReplyKeyboardMarkup(
        keyboard,
        resize_keyboard=True,
        one_time_keyboard=True
    )

    await update.message.reply_text(
        "Oilaviy holatingizni tanlang:",
        reply_markup=reply_markup
    )
    return MARITAL_STATUS


async def get_marital_status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    gender = context.user_data.get("gender")

    male_options = ["Bo‘ydoq", "Ajrashgan", "Uylangan"]
    female_options = ["Turmushga chiqmagan", "Ajrashgan", "Beva"]

    if gender == "👨 Erkak" and text not in male_options:
        await update.message.reply_text("Iltimos, tugmadan tanlang.")
        return MARITAL_STATUS

    if gender == "👩 Ayol" and text not in female_options:
        await update.message.reply_text("Iltimos, tugmadan tanlang.")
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
    reply_markup = ReplyKeyboardMarkup(
        keyboard,
        resize_keyboard=True,
        one_time_keyboard=True
    )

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
        await update.message.reply_text("Iltimos, tugmadan tanlang.")
        return PRAYER_QURAN

    context.user_data["prayer_quran"] = text

    keyboard = [["Ha", "Yo‘q"], ["Biroz bilaman"]]
    reply_markup = ReplyKeyboardMarkup(
        keyboard,
        resize_keyboard=True,
        one_time_keyboard=True
    )

    await update.message.reply_text(
        "Arab tilini bilasizmi?",
        reply_markup=reply_markup
    )
    return ARABIC


async def get_arabic(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    options = ["Ha", "Yo‘q", "Biroz bilaman"]

    if text not in options:
        await update.message.reply_text("Iltimos, tugmadan tanlang.")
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
    reply_markup = ReplyKeyboardMarkup(
        keyboard,
        resize_keyboard=True,
        one_time_keyboard=True
    )

    await update.message.reply_text(
        "Anketani kim to‘ldirmoqda?",
        reply_markup=reply_markup
    )
    return FILLED_BY


async def get_filled_by(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    options = ["O‘zi", "Valiysi", "Boshqa yaqin inson"]

    if text not in options:
        await update.message.reply_text("Iltimos, tugmadan tanlang.")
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
    data["telegram_user_id"] = update.effective_user.id
    data["telegram_full_name"] = update.effective_user.full_name
    data["created_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    add_application(data)

    await update.message.reply_text(
        "Anketangiz qabul qilindi ✅\n\n"
        "Tez orada ko‘rib chiqiladi."
    )

    await context.bot.send_message(
        chat_id=ADMIN_ID,
        text="Yangi anketa 📩\n\n" + format_application(data)
    )

    return ConversationHandler.END


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Jarayon bekor qilindi.",
        reply_markup=ReplyKeyboardRemove()
    )
    return ConversationHandler.END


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
        await update.message.reply_text(
            f"Anketa #{i}\n\n{format_application(item, short=True)}"
        )


async def men_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return

    data = load_data()
    men = [x for x in data if x.get("gender") == "👨 Erkak"]

    if not men:
        await update.message.reply_text("Erkaklar anketasi topilmadi.")
        return

    await update.message.reply_text(f"Erkaklar anketasi soni: {len(men)}")


async def women_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return

    data = load_data()
    women = [x for x in data if x.get("gender") == "👩 Ayol"]

    if not women:
        await update.message.reply_text("Ayollar anketasi topilmadi.")
        return

    await update.message.reply_text(f"Ayollar anketasi soni: {len(women)}")

print("TOKEN_BOR:", bool(TOKEN))
print("TOKEN_BOSHI:", TOKEN[:10] if TOKEN else "YOQ")
print("ADMIN_ID:", ADMIN_ID)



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
app.add_handler(CallbackQueryHandler(check_button, pattern="check_sub"))

app.add_handler(CommandHandler("count", count_cmd))
app.add_handler(CommandHandler("anketalar", anketalar_cmd))
app.add_handler(CommandHandler("erkaklar", men_cmd))
app.add_handler(CommandHandler("ayollar", women_cmd))

app.run_polling()