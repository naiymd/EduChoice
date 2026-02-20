import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes

# Получение токена из Environment Variable
TOKEN = os.getenv("TOKEN")

# Вопросы для теста
quiz_questions = [
    {
        "question": "Do you prefer learning at your own pace?",
        "options": ["Yes", "No"]
    },
    {
        "question": "Do you enjoy face-to-face interaction with teachers?",
        "options": ["Yes", "No"]
    },
    {
        "question": "Do you find online platforms convenient for learning?",
        "options": ["Yes", "No"]
    },
    {
        "question": "Do you like a structured classroom schedule?",
        "options": ["Yes", "No"]
    },
    {
        "question": "Are you self-motivated to study without supervision?",
        "options": ["Yes", "No"]
    },
]

# Советы для разных стилей обучения
learning_tips = {
    "Traditional": [
        "Attend classes regularly.",
        "Participate actively in group discussions.",
        "Use library resources for deeper study."
    ],
    "Online": [
        "Create a daily schedule for online study.",
        "Use interactive platforms to stay engaged.",
        "Join online communities for support."
    ],
    "Blended": [
        "Combine online resources with classroom sessions.",
        "Balance self-study and teacher guidance.",
        "Use online quizzes to reinforce classroom learning."
    ]
}

# Полезные ресурсы
resources = {
    "Traditional": [
        "https://www.khanacademy.org/",
        "https://www.coursera.org/",
        "https://www.edx.org/"
    ],
    "Online": [
        "https://www.udemy.com/",
        "https://www.coursera.org/",
        "https://www.khanacademy.org/"
    ],
    "Blended": [
        "Use both: Khan Academy + attend local classes.",
        "Coursera + in-person workshops.",
    ]
}

# Для хранения ответов пользователей
user_answers = {}

# Стартовое сообщение
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user_answers[user_id] = {"index": 0, "responses": []}
    await send_question(update, context, user_id)

# Отправка вопроса
async def send_question(update, context, user_id):
    index = user_answers[user_id]["index"]
    if index < len(quiz_questions):
        q = quiz_questions[index]
        buttons = [
            [InlineKeyboardButton(opt, callback_data=opt)] for opt in q["options"]
        ]
        reply_markup = InlineKeyboardMarkup(buttons)
        if update.callback_query:
            await update.callback_query.edit_message_text(
                text=q["question"], reply_markup=reply_markup
            )
        else:
            await update.message.reply_text(q["question"], reply_markup=reply_markup)
    else:
        await show_result(update, context, user_id)

# Обработка нажатия кнопки
async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    answer = query.data
    user_answers[user_id]["responses"].append(answer)
    user_answers[user_id]["index"] += 1
    await send_question(update, context, user_id)

# Определение подходящего стиля и показ результата
async def show_result(update, context, user_id):
    responses = user_answers[user_id]["responses"]

    # Простая логика определения стиля обучения
    score = {"Traditional": 0, "Online": 0, "Blended": 0}

    # Распределение баллов
    if responses[0] == "Yes":  # self-paced
        score["Online"] += 1
        score["Blended"] += 1
    else:
        score["Traditional"] += 1

    if responses[1] == "Yes":  # face-to-face
        score["Traditional"] += 1
        score["Blended"] += 1
    else:
        score["Online"] += 1

    if responses[2] == "Yes":
        score["Online"] += 1
        score["Blended"] += 1
    else:
        score["Traditional"] += 1

    if responses[3] == "Yes":
        score["Traditional"] += 1
        score["Blended"] += 1
    else:
        score["Online"] += 1

    if responses[4] == "Yes":
        score["Online"] += 1
        score["Blended"] += 1
    else:
        score["Traditional"] += 1

    # Определяем максимальный балл
    learning_style = max(score, key=score.get)

    # Формируем текст с советами и ресурсами
    tips_text = "\n".join(f"- {tip}" for tip in learning_tips[learning_style])
    resources_text = "\n".join(f"- {res}" for res in resources[learning_style])

    result_text = f"Your recommended learning style is: {learning_style}\n\n"
    result_text += f"Tips for you:\n{tips_text}\n\n"
    result_text += f"Useful resources:\n{resources_text}"

    if update.callback_query:
        await update.callback_query.edit_message_text(result_text)
    else:
        await update.message.reply_text(result_text)

# Команды
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "/start - Begin the quiz\n"
        "/help - Show instructions"
    )
    await update.message.reply_text(text)

# Создание приложения и обработчиков
app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("help", help_command))
app.add_handler(CallbackQueryHandler(button))

# Запуск бота
app.run_polling()