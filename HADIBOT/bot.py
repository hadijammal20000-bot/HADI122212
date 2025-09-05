from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, MessageHandler, CallbackQueryHandler, ContextTypes, filters
import random
import re

# تخزين الحالة حسب المحادثة
sessions = {}

def generate_message(chat_id):
    session = sessions.get(chat_id, {"players": [], "winners_count": 1})
    return (
        f"🎲 روليت {session['winners_count']}\n"
        f"• مرحباً بكم في لعبة الروليت 👑\n"
        f"- يمكنكم التسجيل فيها عن طريق ضغط زر مشاركة\n"
        f"• عدد اللاعبين: {len(session['players'])}\n"
        f"• عدد الفائزين: {session['winners_count']}"
    )

def get_buttons():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("مشاركة", callback_data='join')],
        [InlineKeyboardButton("بدء اللعبة", callback_data='start_game')]
    ])

async def roulette_message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    text = update.message.text.strip()
    match = re.match(r"روليت\s*(\d+)", text)
    if not match:
        return  # تجاهل الرسائل غير المطابقة

    winners_count = int(match.group(1))
    sessions[chat_id] = {"players": [], "winners_count": winners_count}
    await update.message.reply_text(
        generate_message(chat_id),
        reply_markup=get_buttons()
    )

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    chat_id = query.message.chat.id
    session = sessions.get(chat_id)

    if not session:
        await query.edit_message_text("❗ لم تبدأ أي لعبة بعد. اكتب: روليت 2")
        return

    # أخذ اسم المستخدم إن وجد، أو الاسم الكامل كخطة بديلة
    user = f"@{query.from_user.username}" if query.from_user.username else query.from_user.full_name

    if query.data == "join":
        if user not in session["players"]:
            session["players"].append(user)
        await query.edit_message_text(
            generate_message(chat_id),
            reply_markup=get_buttons()
        )

    elif query.data == "start_game":
        players = session["players"]
        winners_count = session["winners_count"]

        if len(players) < winners_count:
            await query.edit_message_text("❗ عدد اللاعبين أقل من عدد الفائزين!")
            return

        winners = random.sample(players, winners_count)
        result = "\n".join(f"{i+1}. {name}" for i, name in enumerate(winners))
        await query.edit_message_text(f"🎉 الفائزين هم:\n{result}")

# تشغيل البوت
app = Application.builder().token("8018031531:AAHruEeWmcxS9_PdoHTounQRoeBEyjqacj0").build()

# هذا يسمع لأي رسالة تحتوي على "روليت رقم"
app.add_handler(MessageHandler(filters.TEXT & filters.Regex(r"^روليت\s*\d+$"), roulette_message_handler))
app.add_handler(CallbackQueryHandler(button))

app.run_polling()
