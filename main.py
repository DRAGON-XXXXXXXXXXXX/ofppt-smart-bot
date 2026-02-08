import os
import io
import logging
import telebot
import google.generativeai as genai
from PIL import Image
from dotenv import load_dotenv

# 1. إعداد السجلات (Logging) لمراقبة أداء السيرفر
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# 2. تحميل المتغيرات البيئية
load_dotenv()
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

# 3. إعداد نموذج الذكاء الاصطناعي (Gemini 1.5 Flash)
try:
    genai.configure(api_key=GOOGLE_API_KEY)
    ai_model = genai.GenerativeModel('gemini-1.5-flash')
    bot = telebot.TeleBot(TELEGRAM_TOKEN)
    logger.info("تم تشغيل السيرفر بنجاح...")
except Exception as e:
    logger.error(f"فشل في إعداد السيرفر: {e}")

# 4. التعليمات البرمجية (System Prompt) لضمان الدقة والاختصار
STUDY_PROMPT = """
Rôle : Expert en ingénierie électrique (OFPPT/TDI/ESA).
Tâche : Résoudre des problèmes de 'Courant Continu' ou tout exercice technique.
Instructions :
- Répondre impérativement en DEUX langues : Français et Arabe.
- Être très concis (Direct to the point).
- Formule mathématique -> Calcul -> Résultat final avec unité (V, A, Ω, W).
- Si l'image est floue, demande une photo plus claire.
"""

# 5. معالج الصور (لحل التمارين المصورة)
@bot.message_handler(content_types=['photo'])
def handle_visual_queries(message):
    try:
        logger.info(f"استلام صورة من المستخدم: {message.from_user.id}")
        file_info = bot.get_file(message.photo[-1].file_id)
        downloaded_file = bot.download_file(file_info.file_path)
        
        # تحويل البيانات إلى صورة
        img = Image.open(io.BytesIO(downloaded_file))
        
        # معالجة الطلب عبر Gemini
        response = ai_model.generate_content([STUDY_PROMPT, img])
        bot.reply_to(message, response.text, parse_mode="Markdown")
        
    except Exception as e:
        logger.error(f"خطأ في معالجة الصورة: {e}")
        bot.reply_to(message, "⚠️ Erreur de traitement / خطأ في المعالجة")

# 6. معالج النصوص (للأسئلة المكتوبة)
@bot.message_handler(func=lambda m: True)
def handle_text_queries(message):
    try:
        response = ai_model.generate_content([STUDY_PROMPT, message.text])
        bot.reply_to(message, response.text, parse_mode="Markdown")
    except Exception as e:
        bot.reply_to(message, "❌ Désolé, une erreur est survenue.")

# 7. تشغيل السيرفر بنظام عدم التوقف
if __name__ == "__main__":
    bot.infinity_polling()