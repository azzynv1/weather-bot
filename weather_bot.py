from telegram import Update, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters
import requests

BOT_TOKEN =os.getenv "8714049019:AAEZZyB6CngBPDiopTnaY6QIvg94AXRXP9s"
API_KEY =os.getenv "33d8a7af4cf0fe4498402960b3688e59"


# ---------------- MENYULAR ---------------- #

def main_menu():
    return ReplyKeyboardMarkup(
        [["🏙 Shahar tanlash", "ℹ️ Yordam"]],
        resize_keyboard=True
    )


def city_menu():
    return ReplyKeyboardMarkup([
        ["Toshkent", "Samarqand"],
        ["Andijon", "Farg'ona"],
        ["Namangan", "Buxoro"],
        ["Xorazm", "Qashqadaryo"],
        ["Surxondaryo", "Jizzax"],
        ["Navoiy", "Sirdaryo"],
        ["📍 GPS yuborish"],
        ["🏠 Orqaga"]
    ], resize_keyboard=True)


def weather_menu():
    return ReplyKeyboardMarkup([
        ["🌤 Bugungi ob-havo"],
        ["🕒 Soatlik prognoz"],
        ["📅 5 kunlik prognoz"],
        ["⬅️ Orqaga"]
    ], resize_keyboard=True)


# ---------------- EMOJI ---------------- #

def weather_emoji(desc):
    desc = desc.lower()
    if "rain" in desc:
        return "🌧"
    elif "cloud" in desc:
        return "☁️"
    elif "clear" in desc:
        return "☀️"
    elif "snow" in desc:
        return "❄️"
    return "🌤"


# ---------------- START ---------------- #

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🇺🇿 O'zbekiston Weather Bot\nMenyudan tanlang:",
        reply_markup=main_menu()
    )


# ---------------- OB-HAVO ---------------- #

async def get_current_weather(city):

    url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"
    data = requests.get(url).json()

    if data.get("cod") != 200:
        return None

    temp = data["main"]["temp"]
    humidity = data["main"]["humidity"]
    desc = data["weather"][0]["description"]

    emoji = weather_emoji(desc)

    return f"""
{emoji} {city.upper()}

🌡 Harorat: {temp}°C
💧 Namlik: {humidity}%
☁️ Holat: {desc}
"""


# ---------------- 5 KUNLIK ---------------- #

async def forecast(city):

    url = f"https://api.openweathermap.org/data/2.5/forecast?q={city}&appid={API_KEY}&units=metric"
    data = requests.get(url).json()

    if data.get("cod") != "200":
        return "Ma'lumot topilmadi"

    result = f"📅 {city} 5 kunlik prognoz:\n\n"

    for i in range(0, 40, 8):
        item = data["list"][i]
        temp = item["main"]["temp"]
        desc = item["weather"][0]["description"]
        date = item["dt_txt"].split(" ")[0]

        result += f"{date} - {temp}°C - {desc}\n"

    return result


# ---------------- BUTTONS ---------------- #

async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):

    text = update.message.text

    # SHAHAR MENYU
    if text == "🏙 Shahar tanlash":
        await update.message.reply_text("Viloyatni tanlang:", reply_markup=city_menu())

    elif text == "🏠 Orqaga":
        await update.message.reply_text("Asosiy menyu:", reply_markup=main_menu())

    elif text == "⬅️ Orqaga":
        await update.message.reply_text("Shaharlar:", reply_markup=city_menu())

    # SHAHAR TANLANDI
    elif text in ["Toshkent","Samarqand","Andijon","Farg'ona","Namangan","Buxoro",
                  "Xorazm","Qashqadaryo","Surxondaryo","Jizzax","Navoiy","Sirdaryo"]:

        context.user_data["city"] = text
        await update.message.reply_text(f"📍 {text} tanlandi", reply_markup=weather_menu())

    # YORDAM
    elif text == "ℹ️ Yordam":
        await update.message.reply_text("Bot O'zbekiston ob-havosini ko'rsatadi.")

    # BUGUNGI OB-HAVO
    elif text == "🌤 Bugungi ob-havo":
        city = context.user_data.get("city")

        if not city:
            await update.message.reply_text("Avval shahar tanlang!")
            return

        result = await get_current_weather(city)
        await update.message.reply_text(result or "Xatolik")

    # 5 KUNLIK
    elif text == "📅 5 kunlik prognoz":
        city = context.user_data.get("city")

        if not city:
            await update.message.reply_text("Avval shahar tanlang!")
            return

        result = await forecast(city)
        await update.message.reply_text(result)

    # SOATLIK (REAL)
    elif text == "🕒 Soatlik prognoz":
        city = context.user_data.get("city")

        if not city:
            await update.message.reply_text("Avval shahar tanlang!")
            return

        url = f"https://api.openweathermap.org/data/2.5/forecast?q={city}&appid={API_KEY}&units=metric"
        data = requests.get(url).json()

        msg = f"🕒 {city} soatlik prognoz:\n\n"

        for item in data["list"][:5]:
            time = item["dt_txt"].split(" ")[1][:5]
            temp = item["main"]["temp"]
            desc = item["weather"][0]["description"]

            msg += f"{time} - {temp}°C - {desc}\n"

        await update.message.reply_text(msg)

    # GPS
    elif text == "📍 GPS yuborish":
        await update.message.reply_text(
            "Joylashuvingizni yuboring:",
            reply_markup=ReplyKeyboardMarkup(
                [[KeyboardButton("📍 Location", request_location=True)]],
                resize_keyboard=True
            )
        )


# ---------------- GPS ---------------- #

async def location(update: Update, context: ContextTypes.DEFAULT_TYPE):

    lat = update.message.location.latitude
    lon = update.message.location.longitude

    url = f"http://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={API_KEY}&units=metric"

    data = requests.get(url).json()

    city = data["name"]
    context.user_data["city"] = city

    temp = data["main"]["temp"]

    await update.message.reply_text(
        f"📍 {city}\n🌡 {temp}°C",
        reply_markup=weather_menu()
    )


# ---------------- APP ---------------- #

app = Application.builder().token(BOT_TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.LOCATION, location))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, buttons))

print("Bot ishlayapti...")
app.run_polling()