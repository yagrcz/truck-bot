import os
import logging
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

BOT_TOKEN = os.environ["9084444859:AAFJsnFA3Jhxy9fQCT3TytiN8TRSWHOXqI8"]

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# ================== ЭТАПЫ И ШАГИ ==================
STAGES = {
    "НА ЗАГРУЗКУ": [
        "SpeedTrans — отправить статус: «Oczekiwanie na załadunek» (ожидание загрузки)",
        "Открыть Amazon Relay",
        "Начать работу → выбрать авто → выбрать прицеп → найти референс (номер)",
        "Пройти регистрацию, получить номер рампы",
    ],
    "ПОЕХАЛ К РАМПЕ": [
        "Остановиться за 5 метров до рампы",
        "Поднять прицеп на уровень рампы",
        "Открыть ворота, снять ремни",
        "Упереться в рампу",
        "Поставить откатник (противооткат)",
        "Забрать всё нужное из кабины и идти в комнату отдыха",
    ],
    "КОНЕЦ ЗАГРУЗКИ": [
        "Убрать откатник",
        "Отъехать от рампы",
        "Опустить прицеп",
        "Повесить ремни и СДЕЛАТЬ ФОТО",
        "Закрыть двери",
        "Натянуть канат для пломбы",
        "Повесить пломбу и СДЕЛАТЬ ФОТО",
        "Забрать CMR (если не отдали у рампы — забрать на выезде)",
        "Сравнить пломбу с CMR",
        "Выехать за территорию",
        "Сразу заполнить CMR",
        "SpeedTrans — статус: «Załadowano» (загружено)",
        "Отправить в SpeedTrans 3 фото: CMR, INNE, INNE",
        "Отправить 3 фото в WhatsApp: CMR, INNE, INNE",
        "Обязательно включить навигацию в Amazon Relay",
        "Заполнить ведомость о прибытии и отправлении",
    ],
    "ВЫГРУЗКА": [
        "В Amazon Relay зафиксировать прибытие",
        "SpeedTrans — статус: «Oczekiwanie na rozładunek» (ожидание разгрузки)",
        "CMR — на регистрации",
        "Получить рампу",
        "Подъехать под рампу до 5 метров",
        "Поднять прицеп",
        "Снять пломбу",
        "Открыть ворота",
        "Снять ремни и заехать под рампу",
        "Отдать ключи",
        "Идти в комнату отдыха",
    ],
    "КОНЕЦ ВЫГРУЗКИ": [
        "По окончании забрать CMR",
        "Отъехать от рампы",
        "Опустить прицеп",
        "Закрыть ворота",
        "SpeedTrans — отправить фото CMR с печатями",
        "В WhatsApp — повторить отправку",
        "Заполнить ведомость водителя",
        "Выехать за пределы территории и следовать дальнейшим инструкциям менеджера",
    ],
}

STAGE_BUTTONS = list(STAGES.keys())
BTN_DONE = "✅ Сделал"
BTN_NEXT = "⏭ Пропустить"
BTN_BACK = "⬅️ Назад"
BTN_MENU = "📋 Меню этапов"


def main_keyboard():
    rows = [[BTN_DONE, BTN_NEXT], [BTN_BACK, BTN_MENU]]
    return ReplyKeyboardMarkup(rows, resize_keyboard=True)


def stages_keyboard():
    rows = [[s] for s in STAGE_BUTTONS]
    return ReplyKeyboardMarkup(rows, resize_keyboard=True)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    await update.message.reply_text(
        "Привет, водитель! 🚛\nВыбери этап, и я проведу по шагам.",
        reply_markup=stages_keyboard(),
    )


async def menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Выбери этап:", reply_markup=stages_keyboard()
    )


async def show_step(update: Update, context: ContextTypes.DEFAULT_TYPE):
    stage = context.user_data.get("stage")
    if not stage:
        await update.message.reply_text("Сначала выбери этап:", reply_markup=stages_keyboard())
        return
    step = context.user_data.get("step", 0)
    steps = STAGES[stage]
    if step >= len(steps):
        await update.message.reply_text(
            f"🎉 Этап «{stage}» пройден! Выбери следующий этап или нажми «{BTN_MENU}».",
            reply_markup=main_keyboard(),
        )
        return
    await update.message.reply_text(
        f"Этап: {stage}\nШаг {step + 1} из {len(steps)}:\n\n{steps[step]}",
        reply_markup=main_keyboard(),
    )


async def choose_stage(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    if text in STAGES:
        context.user_data["stage"] = text
        context.user_data["step"] = 0
        await show_step(update, context)


async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text

    if text in STAGES:
        context.user_data["stage"] = text
        context.user_data["step"] = 0
        await show_step(update, context)
        return

    if text == BTN_DONE or text == BTN_NEXT:
        context.user_data["step"] = context.user_data.get("step", 0) + 1
        await show_step(update, context)
        return

    if text == BTN_BACK:
        context.user_data["step"] = max(0, context.user_data.get("step", 0) - 1)
        await show_step(update, context)
        return

    if text == BTN_MENU:
        await menu(update, context)
        return

    await update.message.reply_text("Не понял. Выбери этап или нажми кнопку.")


def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("menu", menu))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    logger.info("Бот запущен...")
    app.run_polling()


if __name__ == "__main__":
    main()
