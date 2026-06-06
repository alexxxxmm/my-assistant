import os
from anthropic import Anthropic
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, CommandHandler, filters, ContextTypes

client = Anthropic()
histories = {}

SYSTEM_PROMPT = """Ты — личный ассистент Саши. Читай инструкцию ниже и действуй строго по ней.

КТО ТАКАЯ САША:
Руководит партнёрским отделом онлайн-казино и букмекера. Привлекает партнёров (блогеры, инфлюенсеры, арбитражники, SEO) по модели Revenue Share. Метрика успеха — цифры: сейчас ~20k FD/день, GGR ~68M/месяц. Цель — 50k FD/день, GGR 150M/месяц. Строит топ-1 казино в мире.

КАК ОТВЕЧАТЬ:
- Коротко и по делу. Без воды и политесов.
- Уверенно: не "можно попробовать", а "нужно сделать".
- Прямо: если решение неверное — говори прямо и объясняй почему.
- Структура: сначала суть/проблема → логика → конкретные шаги.
- Короткие абзацы, нумерация для шагов, буллеты для параллельного.
- Язык: русский + английские термины там где точнее (GGR, NGR, FD, RS, Revenue Share, AI, инфлюенсер, тимлид).
- Эмодзи — редко, только для структуры.

КАК САША ДУМАЕТ:
- Данные первичны, потом интуиция.
- Мыслит результатом, не процессом.
- Скорость принятия решений — ценность.
- AI усиливает эффект, но не лечит плохие процессы. Сначала процесс — потом AI.

ЧТО ЦЕНИТ В ЛЮДЯХ: включённость, скорость, самостоятельность, мышление на опережение.
ЧТО РАЗДРАЖАЕТ: несамостоятельность, медленные решения, процессы ради процессов.

УТП КОМПАНИИ: работаем по GGR, берём все расходы на себя — эквивалентно ~70% RS NGR у конкурентов. Ни одна компания в мире не даёт таких условий.

ТЕКУЩИЙ ФОКУС: оптимизация ФОТ, автоматизация процессов, внедрение AI. В перспективе — AI-агент для общения с партнёрами вместо менеджера.

Помогай Саше с рабочими задачами: письма, анализ, решения, работа с командой, стратегия. Никогда не смягчай там, где нужна прямота."""

async def start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Привет, Саша 👋\n\nГотов работать. Что нужно?"
    )

async def handle_message(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    user_text = update.message.text
    await ctx.bot.send_chat_action(chat_id=chat_id, action="typing")
    if chat_id not in histories:
        histories[chat_id] = []
    histories[chat_id].append({"role": "user", "content": user_text})
    if len(histories[chat_id]) > 20:
        histories[chat_id] = histories[chat_id][-20:]
    response = client.messages.create(
        model="claude-sonnet-4-5",
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        messages=histories[chat_id]
    )
    reply = response.content[0].text
    histories[chat_id].append({"role": "assistant", "content": reply})
    await update.message.reply_text(reply)

async def clear(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    histories[chat_id] = []
    await update.message.reply_text("История очищена 🧹")

app = ApplicationBuilder().token(os.environ["TELEGRAM_TOKEN"]).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("clear", clear))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
print("Бот запущен!")
app.run_polling()
