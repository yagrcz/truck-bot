import logging
from telegram import Update, ReplyKeyboardMarkup, ReplyKeyboardRemove
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    filters, ContextTypes, ConversationHandler
)

# ================== НАСТРОЙКИ ==================
BOT_TOKEN = "9084444859:AAFJsnFA3Jhxy9fQCT3TytiN8TRSWHOXqI8"
# ================================================

# Твой чек-лист. Меняй под себя, добавляй/удаляй пункты.
CHECKLIST = [
    "🔑 Проверить документы: права, путевой лист, страховка",
    "🛞 Проверить давление в шинах и крепление колёс",
    "⛽ Заправиться и проверить уровень масла/антифриза",
    "📦 Проверить крепление груза (ремни, пломбы)",
    "💡 Проверить свет: фары, стопы, поворотники",
    "🧰 Взять аптечку, огнетушитель, знак аварийной остановки",
    "📱 Зарядить телефон и включить навигатор",
    "☕ Взять воду и еду в дорогу",
    "🚪 Закрыть кабину, проверить зеркала",
    "🛣️ Выезд: сообщить диспетчеру о старте",
]

# Состояния
STEP = 1

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


def main_keyboard():
    return ReplyKeyboardMarkup(
        [["✅ Сделал", "⏭ Пропустить"], ["🔄 Сбросить", "📋 Показать чек-лист"]],
        resize_keyboard=True,
    )


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["step"] = 0
    await update.message.reply_text(
        "Привет, водитель! 🚛\nЯ проведу тебя по чек-листу, чтобы ничего не забыть.\n"
        "Отвечай «✅ Сделал» — и я дам следующий пункт.\n\n"
        "Поехали!",
        reply_markup=main_keyboard(),
    )
    await send_current_step(update, context)


async def send_current_step(update: Update, context: ContextTypes.DEFAULT_TYPE):
    step = context.user_data.get("step", 0)
    if step >= len(CHECKLIST):
        await update.message.reply_text(
            "🎉 Чек-лист пройден! Ты ничего не забыл. Удачной дороги! 🚛💨\n"
            "Чтобы начать заново — нажми «🔄 Сбросить».",
            reply_markup=main_keyboard(),
        )
        return
    total = len(CHECKLIST)
    text = f"Шаг {step + 1} из {total}:\n\n{CHECKLIST[step]}"
    await update.message.reply_text(text, reply_markup=main_keyboard())


async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text

    if text == "✅ Сделал":
        context.user_data["step"] = context.user_data.get("step", 0) + 1
        await send_current_step(update, context)

    elif text == "⏭ Пропустить":
        context.user_data["step"] = context.user_data.get("step", 0) + 1
        await send_current_step(update, context)

    elif text == "🔄 Сбросить":
        context.user_data["step"] = 0
        await update.message.reply_text("🔄 Чек-лист сброшен. Начинаем заново!")
        await send_current_step(update, context)

    elif text == "📋 Показать чек-лист":
        lines = [f"{i+1}. {item}" for i, item in enumerate(CHECKLIST)]
        await update.message.reply_text("📋 Твой чек-лист:\n\n" + "\n".join(lines))

    else:
        await update.message.reply_text(
            "Я понимаю только кнопки: «✅ Сделал», «⏭ Пропустить», «🔄 Сбросить», «📋 Показать чек-лист»."
        )


def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    logger.info("Бот запущен...")
    app.run_polling()


if __name__ == "__main__":
    main()
