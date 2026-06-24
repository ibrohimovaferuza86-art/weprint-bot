import logging
import os
from telegram import Update, ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from telegram.ext import (
    Application, CommandHandler, MessageHandler, CallbackQueryHandler,
    ContextTypes, filters, ConversationHandler
)

# ==================== SOZLAMALAR ====================
BOT_TOKEN = "8809385568:AAGzvNP0R4BKAOOucvdjrlVemcF-ZUidcdk"
ADMIN_GROUP_ID = None  # Guruh ID ni keyinroq to'ldiring: masalan -1001234567890
QR_IMAGE_PATH = "qr_code.jpg"  # QR kod rasmi

# ==================== NARX JADVALI ====================
# 1-50 bet uchun narx (1 bet, so'm)
PRICES_LOW = {
    "A4, rangli":   480,
    "A4, oq-qora":  430,
    "A5, rangli":   400,
    "A5, oq-qora":  370,
}
# 50+ bet uchun narx (1 bet, so'm)
PRICES_HIGH = {
    "A4, rangli":   365,
    "A4, oq-qora":  310,
    "A5, rangli":   280,
    "A5, oq-qora":  245,
}

# ==================== HOLATLAR ====================
(
    LANG, FILE, PAGES, BOOK_TYPE, COLOR, SIZE, QUANTITY,
    CONFIRM_PRICE, PAYMENT, CHECK, NAME, PHONE, DELIVERY,
    ADDRESS, YANDEX_WAIT
) = range(15)

# ==================== MATNLAR ====================
TEXTS = {
    "uz": {
        "welcome": "👋 Assalomu alaykum! WePrint botiga xush kelibsiz!\n\nKitob chop etish uchun faylingizni yuboring 📁",
        "send_file": "📁 Iltimos, chop ettirilajak faylni yuboring (PDF yoki Word):",
        "enter_pages": "📄 Faylingizda nechta bet bor? (Raqam kiriting):",
        "choose_size": "📐 Kitob o'lchamini tanlang:",
        "choose_color": "🎨 Rang turini tanlang:",
        "choose_binding": "📚 Muqova turini tanlang:",
        "choose_quantity": "🔢 Necha dona kerak? (Raqam kiriting):",
        "price_info": "💰 Narx hisobi:\n\n{detail}\n\n✅ Davom etasizmi?",
        "payment": "💳 To'lov uchun QR kodni skanerlang:\n\n💰 To'lanadigan summa: {amount} so'm\n\nTo'lovdan so'ng chekni yuboring 📸",
        "send_check": "🧾 To'lov chekini yuboring (rasm ko'rinishida):",
        "check_received": "✅ Chek qabul qilindi! Tekshirilmoqda...",
        "enter_name": "👤 Ismingizni kiriting:",
        "enter_phone": "📱 Telefon raqamingizni kiriting (998XXXXXXXXX):",
        "choose_delivery": "🚚 Kitobni qanday olasiz?",
        "enter_address": "📮 Pochta manzilingizni kiriting:",
        "yandex_info": "✅ Kitob tayyor bo'lgach sizga xabar beramiz.\nKitob tayyor deb xabar kelgach Yandex Go chaqiring va haydovchi linkini yuboring.",
        "order_complete": "🎉 *Buyurtmangiz qabul qilindi!*\n\n{summary}\n\n📦 Kitob tayyor bo'lgach bot orqali xabar olasiz!",
        "admin_order": "🆕 *YANGI BUYURTMA*\n\n{summary}",
        "confirm_yes": "✅ Ha, davom etaman",
        "confirm_no": "❌ Yo'q, qaytadan",
        "office": "🏢 Ofisdan o'zim olaman",
        "yandex": "🚗 Yandex Go",
        "post": "📮 Pochta orqali",
        "ready_notify": "📦 Sizning kitobingiz tayyor! Ofisga kelib olishingiz mumkin.",
        "ready_notify_yandex": "📦 Sizning kitobingiz tayyor! Iltimos Yandex Go chaqiring va haydovchi linkini yuboring.",
        "size_a4": "📄 A4",
        "size_a5": "📋 A5",
        "color_yes": "🎨 Rangli",
        "color_no": "⬛ Oq-qora",
        "binding_termo": "🔥 Termokley",
        "binding_spring": "🌀 Prujinali",
        "wrong_number": "❗ Iltimos faqat raqam kiriting:",
        "file_received": "✅ Fayl qabul qilindi!",
    },
    "ru": {
        "welcome": "👋 Добро пожаловать в WePrint!\n\nОтправьте файл для печати книги 📁",
        "send_file": "📁 Пожалуйста, отправьте файл для печати (PDF или Word):",
        "enter_pages": "📄 Сколько страниц в вашем файле? (Введите число):",
        "choose_size": "📐 Выберите формат книги:",
        "choose_color": "🎨 Выберите тип печати:",
        "choose_binding": "📚 Выберите тип переплёта:",
        "choose_quantity": "🔢 Сколько экземпляров? (Введите число):",
        "price_info": "💰 Расчёт стоимости:\n\n{detail}\n\n✅ Продолжить?",
        "payment": "💳 Отсканируйте QR-код для оплаты:\n\n💰 Сумма к оплате: {amount} сум\n\nПосле оплаты отправьте чек 📸",
        "send_check": "🧾 Отправьте чек оплаты (в виде фото):",
        "check_received": "✅ Чек получен! Проверяется...",
        "enter_name": "👤 Введите ваше имя:",
        "enter_phone": "📱 Введите номер телефона (998XXXXXXXXX):",
        "choose_delivery": "🚚 Как получите книгу?",
        "enter_address": "📮 Введите почтовый адрес:",
        "yandex_info": "✅ Уведомим вас, когда книга будет готова.\nКогда получите уведомление — вызовите Yandex Go и отправьте ссылку водителя.",
        "order_complete": "🎉 *Ваш заказ принят!*\n\n{summary}\n\n📦 Уведомим через бота, когда книга будет готова!",
        "admin_order": "🆕 *НОВЫЙ ЗАКАЗ*\n\n{summary}",
        "confirm_yes": "✅ Да, продолжить",
        "confirm_no": "❌ Нет, заново",
        "office": "🏢 Заберу сам из офиса",
        "yandex": "🚗 Yandex Go",
        "post": "📮 Почтой",
        "ready_notify": "📦 Ваша книга готова! Можете прийти в офис.",
        "ready_notify_yandex": "📦 Ваша книга готова! Пожалуйста, вызовите Yandex Go и отправьте ссылку водителя.",
        "size_a4": "📄 A4",
        "size_a5": "📋 A5",
        "color_yes": "🎨 Цветная",
        "color_no": "⬛ Чёрно-белая",
        "binding_termo": "🔥 Термоклей",
        "binding_spring": "🌀 Пружина",
        "wrong_number": "❗ Пожалуйста, введите только число:",
        "file_received": "✅ Файл получен!",
    }
}

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ==================== YORDAMCHI FUNKSIYALAR ====================

def t(lang, key):
    return TEXTS.get(lang, TEXTS["uz"]).get(key, key)

def calc_price(pages, size, color, binding, quantity):
    key = f"{size}, {'rangli' if color == 'rangli' else 'oq-qora'}"
    if pages <= 50:
        price_per_page = PRICES_LOW.get(key, 400)
    else:
        price_per_page = PRICES_HIGH.get(key, 280)
    price_per_book = price_per_page * pages
    total = price_per_book * quantity
    return price_per_book, total

def make_summary(data, lang):
    delivery_map = {
        "office": "🏢 Ofisdan o'zim" if lang == "uz" else "🏢 Из офиса",
        "yandex": "🚗 Yandex Go",
        "post": f"📮 Pochta: {data.get('address', '')}" if lang == "uz" else f"📮 Почта: {data.get('address', '')}",
    }
    lines = []
    if lang == "uz":
        lines = [
            f"👤 Ism: {data.get('name', '')}",
            f"📱 Telefon: {data.get('phone', '')}",
            f"📄 Fayl: {data.get('file_name', 'yuborilgan')}",
            f"📐 O'lcham: {data.get('size', '')}",
            f"🎨 Rang: {'Rangli' if data.get('color') == 'rangli' else 'Oq-qora'}",
            f"📚 Muqova: {'Termokley' if data.get('binding') == 'termo' else 'Prujinali'}",
            f"📄 Bet soni: {data.get('pages', '')}",
            f"🔢 Dona: {data.get('quantity', '')}",
            f"💰 Jami: {data.get('total', '')} so'm",
            f"🚚 Yetkazish: {delivery_map.get(data.get('delivery', ''), '')}",
        ]
    else:
        lines = [
            f"👤 Имя: {data.get('name', '')}",
            f"📱 Телефон: {data.get('phone', '')}",
            f"📄 Файл: {data.get('file_name', 'отправлен')}",
            f"📐 Формат: {data.get('size', '')}",
            f"🎨 Печать: {'Цветная' if data.get('color') == 'rangli' else 'Чёрно-белая'}",
            f"📚 Переплёт: {'Термоклей' if data.get('binding') == 'termo' else 'Пружина'}",
            f"📄 Страниц: {data.get('pages', '')}",
            f"🔢 Кол-во: {data.get('quantity', '')}",
            f"💰 Итого: {data.get('total', '')} сум",
            f"🚚 Доставка: {delivery_map.get(data.get('delivery', ''), '')}",
        ]
    return "\n".join(lines)

# ==================== HANDLERLAR ====================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("🇺🇿 O'zbek tili", callback_data="lang_uz"),
         InlineKeyboardButton("🇷🇺 Русский язык", callback_data="lang_ru")]
    ])
    await update.message.reply_text(
        "🌐 Tilni tanlang / Выберите язык:",
        reply_markup=keyboard
    )
    return LANG

async def lang_chosen(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    lang = "uz" if query.data == "lang_uz" else "ru"
    context.user_data["lang"] = lang
    await query.edit_message_text(t(lang, "welcome"))
    await query.message.reply_text(t(lang, "send_file"))
    return FILE

async def file_received(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lang = context.user_data.get("lang", "uz")
    doc = update.message.document or (update.message.photo[-1] if update.message.photo else None)
    if doc:
        context.user_data["file_id"] = doc.file_id
        context.user_data["file_name"] = getattr(doc, "file_name", "fayl")
    await update.message.reply_text(t(lang, "file_received"))
    await update.message.reply_text(t(lang, "enter_pages"))
    return PAGES

async def pages_received(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lang = context.user_data.get("lang", "uz")
    try:
        pages = int(update.message.text.strip())
        context.user_data["pages"] = pages
    except ValueError:
        await update.message.reply_text(t(lang, "wrong_number"))
        return PAGES

    keyboard = ReplyKeyboardMarkup(
        [[t(lang, "size_a4"), t(lang, "size_a5")]],
        resize_keyboard=True, one_time_keyboard=True
    )
    await update.message.reply_text(t(lang, "choose_size"), reply_markup=keyboard)
    return SIZE

async def size_chosen(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lang = context.user_data.get("lang", "uz")
    text = update.message.text
    context.user_data["size"] = "A4" if "A4" in text else "A5"

    keyboard = ReplyKeyboardMarkup(
        [[t(lang, "color_yes"), t(lang, "color_no")]],
        resize_keyboard=True, one_time_keyboard=True
    )
    await update.message.reply_text(t(lang, "choose_color"), reply_markup=keyboard)
    return COLOR

async def color_chosen(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lang = context.user_data.get("lang", "uz")
    text = update.message.text
    context.user_data["color"] = "rangli" if ("Rangli" in text or "Цветная" in text) else "oq-qora"

    keyboard = ReplyKeyboardMarkup(
        [[t(lang, "binding_termo"), t(lang, "binding_spring")]],
        resize_keyboard=True, one_time_keyboard=True
    )
    await update.message.reply_text(t(lang, "choose_binding"), reply_markup=keyboard)
    return BOOK_TYPE

async def binding_chosen(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lang = context.user_data.get("lang", "uz")
    text = update.message.text
    context.user_data["binding"] = "termo" if ("Termo" in text or "Термо" in text) else "prujina"
    await update.message.reply_text(t(lang, "choose_quantity"))
    return QUANTITY

async def quantity_received(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lang = context.user_data.get("lang", "uz")
    try:
        qty = int(update.message.text.strip())
        context.user_data["quantity"] = qty
    except ValueError:
        await update.message.reply_text(t(lang, "wrong_number"))
        return QUANTITY

    pages = context.user_data["pages"]
    size = context.user_data["size"]
    color = context.user_data["color"]
    binding = context.user_data["binding"]
    price_per, total = calc_price(pages, size, color, binding, qty)
    context.user_data["price_per"] = price_per
    context.user_data["total"] = total

    color_label = "Rangli" if color == "rangli" else "Oq-qora"
    binding_label = "Termokley" if binding == "termo" else "Prujinali"
    if lang == "ru":
        color_label = "Цветная" if color == "rangli" else "Чёрно-белая"
        binding_label = "Термоклей" if binding == "termo" else "Пружина"

    detail = (
        f"📐 {size} | {color_label} | {binding_label}\n"
        f"📄 {pages} bet × {qty} dona\n"
        f"💵 1 dona: {price_per:,} so'm\n"
        f"💰 Jami: {total:,} so'm"
    ) if lang == "uz" else (
        f"📐 {size} | {color_label} | {binding_label}\n"
        f"📄 {pages} стр × {qty} шт\n"
        f"💵 1 шт: {price_per:,} сум\n"
        f"💰 Итого: {total:,} сум"
    )

    keyboard = ReplyKeyboardMarkup(
        [[t(lang, "confirm_yes"), t(lang, "confirm_no")]],
        resize_keyboard=True, one_time_keyboard=True
    )
    await update.message.reply_text(
        t(lang, "price_info").format(detail=detail),
        reply_markup=keyboard
    )
    return CONFIRM_PRICE

async def confirm_price(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lang = context.user_data.get("lang", "uz")
    text = update.message.text
    if "Ha" in text or "Да" in text or "✅" in text:
        total = context.user_data["total"]
        await update.message.reply_text(
            t(lang, "payment").format(amount=f"{total:,}")
        )
        # QR kod yuborish
        if os.path.exists(QR_IMAGE_PATH):
            with open(QR_IMAGE_PATH, "rb") as f:
                await update.message.reply_photo(f)
        await update.message.reply_text(t(lang, "send_check"))
        return CHECK
    else:
        await update.message.reply_text(t(lang, "send_file"))
        return FILE

async def check_received(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lang = context.user_data.get("lang", "uz")
    if update.message.photo:
        context.user_data["check_id"] = update.message.photo[-1].file_id
    elif update.message.document:
        context.user_data["check_id"] = update.message.document.file_id
    else:
        await update.message.reply_text(t(lang, "send_check"))
        return CHECK

    await update.message.reply_text(t(lang, "check_received"))
    await update.message.reply_text(t(lang, "enter_name"))
    return NAME

async def name_received(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lang = context.user_data.get("lang", "uz")
    context.user_data["name"] = update.message.text.strip()
    await update.message.reply_text(t(lang, "enter_phone"))
    return PHONE

async def phone_received(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lang = context.user_data.get("lang", "uz")
    phone = update.message.text.strip()
    context.user_data["phone"] = phone

    keyboard = ReplyKeyboardMarkup(
        [[t(lang, "office")], [t(lang, "yandex")], [t(lang, "post")]],
        resize_keyboard=True, one_time_keyboard=True
    )
    await update.message.reply_text(t(lang, "choose_delivery"), reply_markup=keyboard)
    return DELIVERY

async def delivery_chosen(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lang = context.user_data.get("lang", "uz")
    text = update.message.text

    if "Ofis" in text or "офис" in text.lower():
        context.user_data["delivery"] = "office"
        await finish_order(update, context)
        return ConversationHandler.END
    elif "Yandex" in text:
        context.user_data["delivery"] = "yandex"
        await update.message.reply_text(t(lang, "yandex_info"))
        await finish_order(update, context)
        return ConversationHandler.END
    elif "Pochta" in text or "Почт" in text:
        context.user_data["delivery"] = "post"
        await update.message.reply_text(t(lang, "enter_address"))
        return ADDRESS
    else:
        await update.message.reply_text(t(lang, "choose_delivery"))
        return DELIVERY

async def address_received(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["address"] = update.message.text.strip()
    await finish_order(update, context)
    return ConversationHandler.END

async def finish_order(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lang = context.user_data.get("lang", "uz")
    data = context.user_data
    summary = make_summary(data, lang)

    # Mijozga xabar
    await update.message.reply_text(
        t(lang, "order_complete").format(summary=summary),
        parse_mode="Markdown"
    )

    # Adminga xabar
    if ADMIN_GROUP_ID:
        admin_text = t(lang, "admin_order").format(summary=summary)
        user_id = update.message.from_user.id
        username = update.message.from_user.username or "yo'q"

        keyboard = InlineKeyboardMarkup([[
            InlineKeyboardButton("✅ Tayyor / Готово", callback_data=f"ready_{user_id}_{lang}"),
            InlineKeyboardButton("❌ Rad etish", callback_data=f"reject_{user_id}_{lang}")
        ]])

        # Chek yuborish
        check_id = data.get("check_id")
        if check_id:
            await context.bot.send_photo(
                ADMIN_GROUP_ID,
                check_id,
                caption=f"{admin_text}\n\n👤 @{username} | ID: {user_id}",
                parse_mode="Markdown",
                reply_markup=keyboard
            )
        else:
            await context.bot.send_message(
                ADMIN_GROUP_ID,
                f"{admin_text}\n\n👤 @{username} | ID: {user_id}",
                parse_mode="Markdown",
                reply_markup=keyboard
            )

async def admin_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    if data.startswith("ready_"):
        parts = data.split("_")
        user_id = int(parts[1])
        lang = parts[2]
        msg = t(lang, "ready_notify")
        await context.bot.send_message(user_id, msg)
        await query.edit_message_reply_markup(reply_markup=None)
        await query.message.reply_text(f"✅ Mijozga xabar yuborildi!")

    elif data.startswith("reject_"):
        parts = data.split("_")
        user_id = int(parts[1])
        lang = parts[2]
        reject_msg = "❌ Buyurtmangiz rad etildi. Iltimos qayta urinib ko'ring." if lang == "uz" else "❌ Ваш заказ отклонён. Пожалуйста, попробуйте снова."
        await context.bot.send_message(user_id, reject_msg)
        await query.edit_message_reply_markup(reply_markup=None)
        await query.message.reply_text("❌ Buyurtma rad etildi.")

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lang = context.user_data.get("lang", "uz")
    msg = "❌ Bekor qilindi. Qayta boshlash uchun /start" if lang == "uz" else "❌ Отменено. Для начала напишите /start"
    await update.message.reply_text(msg)
    return ConversationHandler.END

# ==================== MAIN ====================

def main():
    app = Application.builder().token(BOT_TOKEN).build()

    conv = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            LANG: [CallbackQueryHandler(lang_chosen, pattern="^lang_")],
            FILE: [
                MessageHandler(filters.Document.ALL | filters.PHOTO, file_received),
            ],
            PAGES: [MessageHandler(filters.TEXT & ~filters.COMMAND, pages_received)],
            SIZE: [MessageHandler(filters.TEXT & ~filters.COMMAND, size_chosen)],
            COLOR: [MessageHandler(filters.TEXT & ~filters.COMMAND, color_chosen)],
            BOOK_TYPE: [MessageHandler(filters.TEXT & ~filters.COMMAND, binding_chosen)],
            QUANTITY: [MessageHandler(filters.TEXT & ~filters.COMMAND, quantity_received)],
            CONFIRM_PRICE: [MessageHandler(filters.TEXT & ~filters.COMMAND, confirm_price)],
            CHECK: [MessageHandler(filters.PHOTO | filters.Document.ALL, check_received)],
            NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, name_received)],
            PHONE: [MessageHandler(filters.TEXT & ~filters.COMMAND, phone_received)],
            DELIVERY: [MessageHandler(filters.TEXT & ~filters.COMMAND, delivery_chosen)],
            ADDRESS: [MessageHandler(filters.TEXT & ~filters.COMMAND, address_received)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
        allow_reentry=True,
    )

    app.add_handler(conv)
    app.add_handler(CallbackQueryHandler(admin_callback, pattern="^(ready|reject)_"))

    print("✅ WePrint Bot ishga tushdi!")
    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()
