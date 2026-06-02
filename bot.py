import os
import telebot
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

TELEGRAM_TOKEN = os.environ.get("BOT_TOKEN")
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")

if not TELEGRAM_TOKEN or not GROQ_API_KEY:
    raise ValueError("BOT_TOKEN and GROQ_API_KEY must be set in your .env file")

groq_client = Groq(api_key=GROQ_API_KEY)
bot = telebot.TeleBot(TELEGRAM_TOKEN)

# Customize your bot's personality here
name = "ai assistant"
SYSTEM_PROMPT = (
    f"You are {name}, a helpful and friendly AI assistant. "
    "Be concise, clear, and a little warm in your tone."
)

# Stores conversation history per Telegram user
user_histories: dict[int, list] = {}


@bot.message_handler(commands=["start"])
def handle_start(message):
    user_histories[message.chat.id] = []
    bot.reply_to(message, f"Hi! I'm {name}, your AI assistant. Ask me anything!")


@bot.message_handler(commands=["clear"])
def handle_clear(message):
    user_histories[message.chat.id] = []
    bot.reply_to(message, "Conversation cleared! Let's start fresh.")


@bot.message_handler(func=lambda m: True)
def handle_message(message):
    chat_id = message.chat.id

    if chat_id not in user_histories:
        user_histories[chat_id] = []

    user_histories[chat_id].append({"role": "user", "content": message.text})

    messages = [{"role": "system", "content": SYSTEM_PROMPT}] + user_histories[chat_id]

    try:
        response = groq_client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages,
            temperature=0.7,
            max_tokens=1024,
        )
        reply = response.choices[0].message.content
        user_histories[chat_id].append({"role": "assistant", "content": reply})
    except Exception as e:
        reply = f"Sorry, something went wrong: {e}"

    bot.reply_to(message, reply)


print(f"{name} is running... Press Ctrl+C to stop.")
bot.polling(none_stop=True)
