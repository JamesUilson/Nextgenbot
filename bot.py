import logging
import json
import os
from datetime import datetime
from telegram import Update, WebAppInfo, ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters, CallbackQueryHandler

# Bot token
BOT_TOKEN = "7981850125:AAHByJ-yvv2H1HLEf5Q-eZ0tjOwbOgrYeKY"

# Database fayl
DB_FILE = "nextgen_db.json"

# Adminlar ro'yxati
ADMINS = [2110945697]  # O'zingizning Telegram ID ingizni qo'ying

# Log sozlash
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# Database ni yuklash
def load_db():
    if os.path.exists(DB_FILE):
        with open(DB_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    else:
        # Default database
        default_db = {
            "events": [
                {
                    "id": 1,
                    "title": "Xalqaro Diplomatiya Kuni",
                    "date": "15-Dekabr, 2024",
                    "time": "10:00 - 17:00",
                    "location": "Asosiy Bino",
                    "description": "Xalqaro diplomatlar bilan uchrashuv va diplomatik protokol treningi",
                    "registration_link": "https://forms.gle/J3BJbexrBm5Wgmht8"
                },
                {
                    "id": 2,
                    "title": "Startap Kuni",
                    "date": "22-Dekabr, 2024",
                    "time": "14:00 - 18:00",
                    "location": "Innovatsiya Markazi",
                    "description": "Yosh tadbirkorlar va investorlar uchun maxsus tadhirlar seriyasi",
                    "registration_link": "https://forms.gle/J3BJbexrBm5Wgmht8"
                },
                {
                    "id": 3,
                    "title": "Xalqaro Konferensiya",
                    "date": "05-Yanvar, 2025",
                    "time": "09:00 - 18:00",
                    "location": "Konferensiya Zali",
                    "description": "Kelajak Diplomatiyasi: Yangi Realidad mavzusidagi yillik konferensiya",
                    "registration_link": "https://forms.gle/J3BJbexrBm5Wgmht8"
                }
            ],
            "gallery": [
                {
                    "id": 1,
                    "title": "Xalqaro Konferensiya",
                    "date": "Noyabr 2025",
                    "image_url": "https://example.com/photo1.jpg",
                    "description": "Xalqaro konferensiyadan lavhalar"
                },
                {
                    "id": 2,
                    "title": "Diplomatik Trening",
                    "date": "Oktyabr 2025",
                    "image_url": "https://example.com/photo2.jpg",
                    "description": "Diplomatik protokol treningi"
                },
                {
                    "id": 3,
                    "title": "Hamkorlar Uchrashuvi",
                    "date": "Sentyabr 2025",
                    "image_url": "https://example.com/photo3.jpg",
                    "description": "Xalqaro hamkorlar bilan uchrashuv"
                }
            ],
            "members": [],
            "news": [
                {
                    "id": 1,
                    "title": "Yangi Hamkorlik",
                    "content": "Koreya universiteti bilan yangi hamkorlik shartnomasi imzolandi",
                    "date": "2024-12-01"
                },
                {
                    "id": 2,
                    "title": "Mukofot",
                    "content": "Klubimiz 'Eng yaxshi yoshlar klubi' nominatsiyasida g'olib bo'ldi",
                    "date": "2024-11-25"
                }
            ]
        }
        save_db(default_db)
        return default_db

# Database ni saqlash
def save_db(data):
    with open(DB_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

# Asosiy keyboard
def main_keyboard():
    keyboard = [
        [KeyboardButton("🌐 Web App Ochish"), KeyboardButton("🏛 Klub Haqida")],
        [KeyboardButton("📚 Bo'limlarimiz"), KeyboardButton("🎯 Maqsadlarimiz")],
        [KeyboardButton("📅 Tadbirlar"), KeyboardButton("👥 A'zolik")],
        [KeyboardButton("🖼 Galereya"), KeyboardButton("📞 Bog'lanish")],
        [KeyboardButton("ℹ️ Yangiliklar")]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True, input_field_placeholder="Bo'limni tanlang...")

# Orqaga tugmasi
def back_button(section="main"):
    return InlineKeyboardButton("🔙 Orqaga", callback_data=f"back_{section}")

# Admin paneli
def admin_keyboard():
    keyboard = [
        [InlineKeyboardButton("📅 Tadbir qo'shish", callback_data="admin_add_event"),
         InlineKeyboardButton("🖼 Rasm qo'shish", callback_data="admin_add_gallery")],
        [InlineKeyboardButton("📢 Yangilik qo'shish", callback_data="admin_add_news"),
         InlineKeyboardButton("🗑 Ma'lumot o'chirish", callback_data="admin_delete")],
        [InlineKeyboardButton("📊 Statistikani ko'rish", callback_data="admin_stats")],
        [back_button("main")]
    ]
    return InlineKeyboardMarkup(keyboard)

# Start komandasi - RASM URL ni tuzatamiz
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    
    # Admin tekshirish
    if user.id in ADMINS:
        keyboard = [
            [KeyboardButton("🌐 Web App Ochish"), KeyboardButton("🏛 Klub Haqida")],
            [KeyboardButton("📚 Bo'limlarimiz"), KeyboardButton("🎯 Maqsadlarimiz")],
            [KeyboardButton("📅 Tadbirlar"), KeyboardButton("👥 A'zolik")],
            [KeyboardButton("🖼 Galereya"), KeyboardButton("📞 Bog'lanish")],
            [KeyboardButton("⚙️ Admin Panel"), KeyboardButton("ℹ️ Yangiliklar")]
        ]
        reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    else:
        reply_markup = main_keyboard()
    
    # Haqiqiy ishlaydigan rasm URL
    photo_url = "https://api.uwed.uz/uploads/article/lISi4i8UAfnbmyIRmmIM7Gn82n1p0O3vn9V6AK37.jpg"
    
    caption = f"""
🎖 *NextGen Diplomats Club* ga xush kelibsiz, {user.first_name}!

🌍 *Kelajak Diplomatiyasining Yangi Avlodi*

Biz bilan birga xalqaro maydonda muvaffaqiyatli yetakchiga aylaning!

✨ *Klub imkoniyatlari:*
• 🎓 Professional treninglar
• 🌐 Global tarmoq
• 💼 Karyera imkoniyatlari
• 🤝 Xalqaro hamkorlik

Quyidagi bo'limlardan birini tanlang 👇
"""
    
    try:
        await update.message.reply_photo(
            photo=photo_url,
            caption=caption,
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )
    except Exception as e:
        # Agar rasm ishlamasa, faqat text yuboramiz
        await update.message.reply_text(
            caption,
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )

# Admin paneli
async def admin_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if user.id not in ADMINS:
        await update.message.reply_text("❌ Sizda admin huquqlari yo'q.")
        return
    
    db = load_db()
    events_count = len(db.get("events", []))
    gallery_count = len(db.get("gallery", []))
    news_count = len(db.get("news", []))
    
    text = f"""
⚙️ *Admin Panel*

📊 *Statistika:*
• 📅 Tadbirlar: {events_count} ta
• 🖼 Galereya: {gallery_count} ta rasm  
• 📢 Yangiliklar: {news_count} ta

Quyidagi amallardan birini tanlang:
"""
    await update.message.reply_text(
        text,
        reply_markup=admin_keyboard(),
        parse_mode='Markdown'
    )

# Klub Haqida - BATAFSIL
async def about(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Haqiqiy ishlaydigan rasm URL
    photo_url = "https://api.uwed.uz/uploads/article/psgnbCxaY3lYktp4jKRTyEfmyqheNQZrURmpRWAb.jpg"
    
    caption = """
🏛 *NextGen Diplomats Club*

🎯 *Xalqaro maydonda muvaffaqiyat qozonish uchun eng yaxshi platforma*

📊 *Klub Statistikasi:*
├ 👥 *38 faol a'zolar*
├ 📅 *12 o'tkazilgan tadbir*
├ 🤝 *3 hamkor tashkilotlar*
└ 🌍 *7 hamkor klublar*

🌟 *Afzalliklarimiz:*
┌ 🌐 *Global Tarmoq*
│ Dunyo bo'ylab diplomatlar, ekspertlar va mutaxassislar bilan aloqalar
├ 🎓 *Professional Trening*
│ Diplomatiya, muzokara va loyiha boshqaruvi bo'yicha maxsus kurslar
├ 💼 *Amaliy Tajriba*
│ Real loyihalarda ishtirok etish va ko'nikmalarni rivojlantirish
└ 🚀 *Karyera Imkoniyatlari*
  Xalqaro tashkilotlar va kompaniyalarda ishlash imkoniyati

🎯 *Bizning maqsadimiz* kelajak diplomatiyasini shakllantirish va 
xalqaro maydonda muvaffaqiyatli yetakchilarni tarbiyalash.
"""
    
    keyboard = [
        [InlineKeyboardButton("📊 Bo'limlarimiz", callback_data="dept_main"),
         InlineKeyboardButton("🎯 Maqsadlar", callback_data="goals_main")],
        [InlineKeyboardButton("👥 A'zolik", callback_data="membership_main"),
         InlineKeyboardButton("📞 Bog'lanish", callback_data="contact_main")],
        [back_button("main")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    try:
        await update.message.reply_photo(
            photo=photo_url,
            caption=caption,
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )
    except Exception as e:
        await update.message.reply_text(
            caption,
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )

# Bo'limlar - BATAFSIL
async def departments(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = """
📚 *Klub Bo'limlari*

*Har bir sohada mutaxassislar tayyorlash*

Quyidagi bo'limlardan birini tanlang batafsil ma'lumot olish uchun:
"""
    
    keyboard = [
        [InlineKeyboardButton("🌍 Xalqaro Aloqalar", callback_data="dept_international")],
        [InlineKeyboardButton("📊 Siyosiy Analitika", callback_data="dept_analytics")],
        [InlineKeyboardButton("🔬 Ilmiy Innovatsiyalar", callback_data="dept_innovation")],
        [InlineKeyboardButton("🚀 Loyiha Menejmenti", callback_data="dept_projects")],
        [InlineKeyboardButton("🤝 Ijtimoiy Faoliyat", callback_data="dept_social")],
        [InlineKeyboardButton("📢 Media va Targ'ibot", callback_data="dept_media")],
        [back_button("main")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(text, reply_markup=reply_markup, parse_mode='Markdown')

# Bo'limlar tafsilotlari - BATAFSIL
department_details = {
    'dept_international': {
        'title': "🌍 Xalqaro Aloqalar Bo'limi",
        'text': """
*Xalqaro tashkilotlar, elchixonalar va xorijiy universitetlar bilan hamkorlik*

📋 *Faoliyat Yo'nalishlari:*
├ 🏛 Forum va konferensiyalar
├ 🌏 Almashinuv dasturlari
├ 📝 Xalqaro loyihalar
└ 🎓 Diplomatik treninglar

🎯 *Maqsad:* Xalqaro aloqalar sohasida mutaxassislar tayyorlash

👥 *Bo'lim rahbari:* Xalqaro munosabatlar mutaxassisi
📞 *Aloqa:* +998 90 758 41 41
📧 *Email:* srrbkljnv@gmail.com

💡 *Imkoniyatlar:*
• Xalqaro tashkilotlar bilan hamkorlik
• Chet el universitetlariga almashinuv dasturlari
• Diplomatik protokol va etiket treninglari
"""
    },
    'dept_analytics': {
        'title': "📊 Siyosiy Analitika Bo'limi", 
        'text': """
*Geosiyosiy jarayonlar va xalqaro munosabatlarni chuqur tahlil qilish*

📋 *Faoliyat Yo'nalishlari:*
├ 📈 Ekspert sharhlari
├ 📝 Policy paper trening
├ 🔍 Tadqiqot loyihalari
└ 📋 Analitik hisobotlar

🎯 *Maqsad:* Analitik fikrlash qobiliyatini rivojlantirish

👥 *Bo'lim rahbari:* Siyosatshunos mutaxassisi
📞 *Aloqa:* +998 90 123 45 68
📧 *Email:* analytics@nextgendiplomats.uz

💡 *Imkoniyatlar:*
• Geosiyosiy tahlil qilish ko'nikmalari
• Ilmiy maqolalar yozish
• Ekspert sifatida tanilish
"""
    },
    'dept_innovation': {
        'title': "🔬 Ilmiy Innovatsiyalar Bo'limi",
        'text': """
*Talabalar ilmiy tadqiqotlari, startaplari va innovatsion loyihalari*

📋 *Faoliyat Yo'nalishlari:*
├ 📚 Ilmiy maqolalar
├ 💡 Startap inkubatsiya
├ 🏆 Grantlar va tanlovlar
└ 📜 Patent va trademark

🎯 *Maqsad:* Innovatsion g'oyalarni amalga oshirish

👥 *Bo'lim rahbari:* Innovatsion loyihalar mutaxassisi
📞 *Aloqa:* +998 90 758 41 41
📧 *Email:* nextgendiplomatsclub@gmail.com

💡 *Imkoniyatlar:*
• Startap loyihalarni amalga oshirish
• Grantlar va moliyaviy qo'llab-quvvatlash
• Ilmiy jurnallarda nashr etish
"""
    },
    'dept_projects': {
        'title': "🚀 Loyiha Menejmenti Bo'limi",
        'text': """
*Talabalar startaplarini shakllantirish va muvaffaqiyatli boshqarish*

📋 *Faoliyat Yo'nalishlari:*
├ 🎯 Startap shakllantirish
├ 📅 Loyiha boshqaruvi
├ 👨‍🏫 Mentorlik dasturi
└ 💼 Investorlar bilan uchrashuv

🎯 *Maqsad:* Loyihalarni muvaffaqiyatli amalga oshirish

👥 *Bo'lim rahbari:* Loyiha menejeri
📞 *Aloqa:* +998 91 689 13 17
📧 *Email:* baxatech2025@gmail.com

💡 *Imkoniyatlar:*
• Loyiha boshqaruvi ko'nikmalari
• Investorlar bilan aloqalar
• Biznes plan tuzish
"""
    },
    'dept_social': {
        'title': "🤝 Ijtimoiy Faoliyat Bo'limi",
        'text': """
*Yetakchilik va kommunikatsiya ko'nikmalarini rivojlantirish*

📋 *Faoliyat Yo'nalishlari:*
├ ❤️ Volontyorlik loyihalari
├ 👥 Jamoaviy treninglar
├ 🎉 Ijtimoiy tadbirlar
└ 🏘️ Hamjamiyat ishlari

🎯 *Maqsad:* Ijtimoiy mas'uliyatni rivojlantirish

👥 *Bo'lim rahbari:* Ijtimoiy faol
📞 *Aloqa:* +998 90 758 41 41
📧 *Email:* nextgendiplomatsclub@gmail.com

💡 *Imkoniyatlar:*
• Yetakchilik ko'nikmalari
• Jamoaviy ishlash qobiliyati
• Ijtimoiy loyihalarni boshqarish
"""
    },
    'dept_media': {
        'title': "📢 Media va Targ'ibot Bo'limi",
        'text': """
*Klub faoliyatini keng jamoatchilikka yetkazish va targ'ib qilish*

📋 *Faoliyat Yo'nalishlari:*
├ 📱 Kontent yaratish
├ 🌐 SMM strategiya
├ 🎬 Media loyihalar
└ 🏷️ Brending va PR

🎯 *Maqsad:* Klub imijini shakllantirish va targ'ib qilish

👥 *Bo'lim rahbari:* Media menejeri
📞 *Aloqa:* +998 90 123 45 72
📧 *Email:* nextgendiplomatsclub@gmail.com

💡 *Imkoniyatlar:*
• Kontent yaratish ko'nikmalari
• SMM strategiyalari
• Brend menejmenti
"""
    }
}

# Maqsadlar - BATAFSIL (RASM BILAN)
async def goals(update: Update, context: ContextTypes.DEFAULT_TYPE):
    photo_url = "https://drive.google.com/file/d/1YwEvDEy6EnKAKFrkz8pP6TM4KsDukN3H/view?usp=sharing"
    
    caption = """
🎯 *Klub Maqsadlari*

*Kelajak diplomatiyasini shakllantirish*

1️⃣ *Xalqaro Yetakchilarni Tarbiyalash*
   Xalqaro maydonda muvaffaqiyatli ishlay oladigan yangi avlod yetakchilarini shakllantirish 
   va ularning professional rivojlanishiga yordam berish. Har yili 50+ talabaga xalqaro 
   treninglar va amaliy tajriba taqdim etish.

2️⃣ *Professional Ko'nikmalarni Rivojlantirish*  
   Diplomatik, muzokara, analitik va boshqaruv ko'nikmalarini rivojlantirish orqali 
   a'zolarning raqobatbardoshligini oshirish. Oylik treninglar va workshoplar tashkil etish.

3️⃣ *Xalqaro Hamkorlikni Kengaytirish*
   Xalqaro tashkilotlar, elchixonalar va xorijiy universitetlar bilan aloqalarni 
   mustahkamlash va yangi hamkorlik yo'nalishlarini ochish. Yiliga 5+ xalqaro hamkorlik 
   shartnomasi imzolash.

4️⃣ *Yoshlar Tashabbuslarini Qo'llab-Quvvatlash*
   Yosh mutaxassislarning loyiha va tashabbuslarini amalga oshirishga yordam berish, 
   ularning g'oyalarini moliyaviy va metodik qo'llab-quvvatlash. Yiliga 10+ startap 
   loyihani qo'llab-quvvatlash.
"""
    
    keyboard = [
        [InlineKeyboardButton("📚 Bo'limlar", callback_data="dept_main"),
         InlineKeyboardButton("📅 Tadbirlar", callback_data="events_main")],
        [back_button("main")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    try:
        await update.message.reply_photo(
            photo=photo_url,
            caption=caption,
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )
    except Exception as e:
        # Agar rasm ishlamasa, faqat text yuboramiz
        await update.message.reply_text(
            caption,
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )

# Tadbirlar - BATAFSIL
async def events(update: Update, context: ContextTypes.DEFAULT_TYPE):
    db = load_db()
    events = db.get("events", [])
    
    text = """
📅 *Yaqinlashayotgan Tadbirlar*

*Klubimizning eng so'nggi va dolzarb tadbirlari*

Quyidagi tadbirlardan birini tanlang batafsil ma'lumot olish uchun:
"""
    
    keyboard = []
    for event in events:
        keyboard.append([InlineKeyboardButton(
            f"🎭 {event['title']}", 
            callback_data=f"event_{event['id']}"
        )])
    
    keyboard.append([InlineKeyboardButton("📝 Barcha Tadbirlar", callback_data="event_all")])
    keyboard.append([back_button("main")])
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(text, reply_markup=reply_markup, parse_mode='Markdown')

# A'zolik - BATAFSIL
async def membership(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = """
👥 *A'zolik Darajalari*

*Klubimiz a'zosi bo'ling va kelajak diplomatiyasining bir qismiga aylaning*

👁 *Kuzatuvchi* (Boshlang'ich)
├ ✅ Ochiq tadbirlarda ishtirok  
├ ✅ Onlayn resurslar bazasi
├ ✅ Asosiy treninglar
└ ✅ Ishtirok sertifikati

*💳 To'lov:* Bepul
*👥 Imkoniyatlar:* Asosiy klub faoliyati bilan tanishish

✅ *Faol A'zo* (Tavsiya etiladi)
├ ✅ Barcha trening va tadbirlar
├ ✅ Bo'limlarga qo'shilish  
├ ✅ Mentorlik dasturi
├ ✅ Loyihalarda ishtirok
└ ✅ Mukammallik sertifikati

*💳 To'lov:* Bepul
*👥 Imkoniyatlar:* To'liq klub imkoniyatlari

🤝 *Hamkor* (Tashkilotlar va klublar uchun)
├ ✅ Maxsus korporativ treninglar
├ ✅ Brending imkoniyatlari
├ ✅ Eksklyuziv kontent
├ ✅ VIP qo'llab-quvvatlash
└ ✅ Hamkorlik sertifikati

*💳 To'lov:* Yillik shartnoma asosida
*👥 Imkoniyatlar:* Maxsus korporativ imkoniyatlar
"""
    
    keyboard = [
        [InlineKeyboardButton("👁 Kuzatuvchi bo'lish", callback_data="member_observer"),
         InlineKeyboardButton("✅ Faol a'zo bo'lish", callback_data="member_active")],
        [InlineKeyboardButton("🤝 Hamkor bo'lish", callback_data="member_partner")],
        [InlineKeyboardButton("📝 Ariza topshirish", callback_data="apply_membership")],
        [back_button("main")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(text, reply_markup=reply_markup, parse_mode='Markdown')

# Galereya - BATAFSIL
async def gallery(update: Update, context: ContextTypes.DEFAULT_TYPE):
    db = load_db()
    gallery_items = db.get("gallery", [])
    
    text = """
🖼 *Faoliyat Galereyasi*

*So'nggi tadbirlardan lavhalar*

Quyidagi albomlardan birini tanlang batafsil ko'rish uchun:
"""
    
    keyboard = []
    for item in gallery_items:
        keyboard.append([InlineKeyboardButton(
            f"🖼 {item['title']}", 
            callback_data=f"gallery_{item['id']}"
        )])
    
    keyboard.append([InlineKeyboardButton("🌐 Barcha rasmlar (veb-saytda)", web_app=WebAppInfo(url="https://nextgen-diplomacy.vercel.app"))])
    keyboard.append([back_button("main")])
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(text, reply_markup=reply_markup, parse_mode='Markdown')

# Bog'lanish - BATAFSIL
async def contact(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = """
📞 *Bog'lanish*

*Savollaringiz bo'lsa, biz bilan bog'laning*

📍 *Manzil:*
Toshkent shahar, Mirzo ulugbek tumani
Jahon iqtisodiyoti va diplomatiya universiteti

📞 *Telefon:*
+998 94 070 08 31 (Ofis)
+998 90 758 41 41 (Qabulxona)

📧 *Email:*
nextgendiplomatsclub@gmail.com (Umumiy)
Srrbkljnv@gmail.com (Rahbar)

🕐 *Ish Vaqti:*
Dushanba - Juma: 9:00 - 18:00
Shanba - Yakshanba: Dam olish kuni

🌐 *Ijtimoiy Tarmoqlar:*
Telegram, Instagram, YouTube, LinkedIn
"""
    
    keyboard = [
        [InlineKeyboardButton("📢 Telegram Kanali", url="https://t.me/nextgendiplomatsuwed")],
        [InlineKeyboardButton("📷 Instagram", url="https://instagram.com/nextgendiplomats_official")],
        [InlineKeyboardButton("📍 Lokatsiya", callback_data="location")],
        [InlineKeyboardButton("📝 Murojaat qoldirish", callback_data="contact_form")],
        [InlineKeyboardButton("🔙 Orqaga", callback_data="back_main")]  # To'g'ri callback_data
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(text, reply_markup=reply_markup, parse_mode='Markdown')

# Yangiliklar - BATAFSIL
async def news(update: Update, context: ContextTypes.DEFAULT_TYPE):
    db = load_db()
    news_items = db.get("news", [])
    
    text = """
ℹ️ *So'nggi Yangiliklar*

*Klubimizning eng so'nggi voqealari*

Quyidagi yangiliklardan birini tanlang batafsil o'qish uchun:
""" 
    
    keyboard = []
    for news_item in news_items:
        keyboard.append([InlineKeyboardButton(
            f"📢 {news_item['title']}", 
            callback_data=f"news_{news_item['id']}"
        )])
    
    keyboard.append([back_button("main")])
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(text, reply_markup=reply_markup, parse_mode='Markdown')

# Callback Query Handler - TO'LIQ TUZATILGAN
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    data = query.data
    db = load_db()
    
    # Orqaga tugmasi - TO'G'RI ISHLAYDI
    if data.startswith('back_'):
        section = data.split('_')[1]
        
        if section == "main":
            try:
                await query.edit_message_text(
                    "🏠 *Asosiy Menyu*\n\nQuyidagi bo'limlardan birini tanlang:",
                    parse_mode='Markdown'
                )
            except Exception as e:
                await query.message.reply_text(
                    "🏠 *Asosiy Menyu*\n\nQuyidagi bo'limlardan birini tanlang:",
                    parse_mode='Markdown'
                )
        elif section == "contact":
            await contact_callback(query)
        elif section == "departments":
            await departments_callback(query)
        elif section == "events":
            await events_callback(query)
        elif section == "gallery":
            await gallery_callback(query)
        elif section == "membership":
            await membership_callback(query)
        elif section == "news":
            await news_callback(query)
        elif section == "admin":
            await admin_panel_callback(query)
        return
    
    # Bo'limlar
    elif data == 'dept_main':
        await departments_callback(query)
    
    elif data.startswith('dept_') and data in department_details:
        dept = department_details[data]
        keyboard = [
            [InlineKeyboardButton("📝 Bo'limga qo'shilish", url="https://forms.gle/J3BJbexrBm5Wgmht8")],
            [InlineKeyboardButton("📞 Bog'lanish", callback_data="contact_department")],
            [back_button("departments")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(
            f"{dept['title']}\n{dept['text']}",
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )
    
    # Tadbirlar
    elif data == 'events_main':
        await events_callback(query)
    
    elif data == 'event_all':
        events = db.get("events", [])
        text = "📅 *Barcha Tadbirlar*\n\n"
        for event in events:
            text += f"🎭 *{event['title']}*\n"
            text += f"📅 {event['date']} | 🕙 {event['time']}\n"
            text += f"📍 {event['location']}\n"
            if event.get('registration_link'):
                text += f"📝 [Ro'yxatdan o'tish]({event['registration_link']})\n"
            else:
                text += "📝 Ro'yxatdan o'tish linki tez orada qo'shiladi\n"
            text += f"_{event['description']}_\n\n"
        
        keyboard = [[back_button("events")]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(text, reply_markup=reply_markup, parse_mode='Markdown')
    
    elif data.startswith('event_'):
        event_id = data.split('_')[1]
        events = db.get("events", [])
        event = next((e for e in events if str(e['id']) == event_id), None)
        
        if event:
            text = f"🎭 *{event['title']}*\n\n"
            text += f"📅 *Sana:* {event['date']}\n"
            text += f"🕙 *Vaqt:* {event['time']}\n"
            text += f"📍 *Manzil:* {event['location']}\n\n"
            text += f"📝 *Tavsif:* {event['description']}\n\n"
            
            if event.get('registration_link'):
                text += f"📝 [Ro'yxatdan o'tish uchun shu yerni bosing]({event['registration_link']})"
                keyboard = [
                    [InlineKeyboardButton("📝 Ro'yxatdan o'tish", url=event['registration_link'])],
                    [back_button("events")]
                ]
            else:
                text += "❌ *Ro'yxatdan o'tish linki hozircha mavjud emas. Tez orada qo'shiladi.*"
                keyboard = [[back_button("events")]]
            
            reply_markup = InlineKeyboardMarkup(keyboard)
            await query.edit_message_text(text, reply_markup=reply_markup, parse_mode='Markdown')
    
    # Galereya
    elif data.startswith('gallery_'):
        gallery_id = data.split('_')[1]
        gallery_items = db.get("gallery", [])
        item = next((g for g in gallery_items if str(g['id']) == gallery_id), None)
        
        if item:
            text = f"🖼 *{item['title']}*\n\n"
            text += f"📅 {item['date']}\n"
            if item.get('description'):
                text += f"📝 {item['description']}\n\n"
            text += "ℹ️ *To'liq galereyani ko'rish uchun veb-saytga tashrif buyuring*"
            
            keyboard = [
                [InlineKeyboardButton("🌐 Veb-saytda ko'rish", web_app=WebAppInfo(url="https://nextgen-diplomacy.vercel.app"))],
                [back_button("gallery")]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            await query.edit_message_text(text, reply_markup=reply_markup, parse_mode='Markdown')
    
    # A'zolik
    elif data.startswith('member_'):
        membership_types = {
            'member_observer': "👁 Kuzatuvchi",
            'member_active': "✅ Faol A'zo", 
            'member_partner': "🤝 Hamkor"
        }
        await query.edit_message_text(
            f"👥 *{membership_types[data]} bo'lish*\n\n"
            f"A'zolik uchun ariza topshirish:\n"
            "https://forms.gle/J3BJbexrBm5Wgmht8\n\n"
            "Yoki quyidagi raqamga qo'ng'iroq qiling:\n"
            "📞 +998 90 758 41 41\n\n"
            "Ariza topshirgandan so'ng, 24 soat ichida siz bilan bog'lanamiz.",
            parse_mode='Markdown',
            reply_markup=InlineKeyboardMarkup([[back_button("membership")]])
        )
    
    elif data == 'apply_membership':
        await query.edit_message_text(
            "📝 *Ariza topshirish*\n\n"
            "A'zolik uchun quyidagi havola orqali ariza topshiring:\n"
            "https://forms.gle/J3BJbexrBm5Wgmht8\n\n"
            "Yoki quyidagi raqamga qo'ng'iroq qiling:\n"
            "📞 +998 90 758 41 41\n\n"
            "Ariza topshirgandan so'ng, 24 soat ichida siz bilan bog'lanamiz.",
            parse_mode='Markdown',
            reply_markup=InlineKeyboardMarkup([[back_button("membership")]])
        )
    
    # Maqsadlar
    elif data == 'goals_main':
        await goals_callback(query)
    
    # Bog'lanish
    elif data == 'contact_main':
        await contact_callback(query)
    
    elif data == 'location':
        keyboard = [
            [InlineKeyboardButton("🔙 Orqaga", callback_data="back_contact")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(
            "📍 *Lokatsiya*\n\n"
            "Toshkent shahar, Mirzo ulugbek tumani\n"
            "Jahon Iqtisodiyoti va Diplomatiya universiteti\n\n"
            "📍 [Google Maps da ko'rish](https://maps.app.goo.gl/MaGQsnBKo5tmfQpb8)\n\n"
            "🚗 *Transport:*\n"
            "• Metro: Buyuk Ipak yuli stansiyasi\n",
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )
    
    elif data == 'contact_form':
        keyboard = [
            [InlineKeyboardButton("🔙 Orqaga", callback_data="back_contact")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(
            "📝 *Murojaat qoldirish*\n\n"
            "Savol yoki takliflaringiz bo'lsa, quyidagi forma orqali yuboring:\n"
            "https://forms.gle/J3BJbexrBm5Wgmht8\n\n"
            "Yoki to'g'ridan-to'g'ri email orqali:\n"
            "📧 nextgendiplomatsclub@gmail.com",
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )
    
    elif data == 'contact_department':
        await query.edit_message_text(
            "📞 *Bo'lim bilan bog'lanish*\n\n"
            "Bo'limga qo'shilish yoki batafsil ma'lumot olish uchun:\n\n"
            "📞 Telefon: +998 90 758 41 41\n"
            "📧 Email: nextgendiplomatsclub@gmail.com\n\n"  #########################################
            "Manzilimiz:\n"
            "📍 Toshkent, Mirzo ulug`bek tumani, Jahon Iqtisodiyoti va Diplomatiya universiteti",
            parse_mode='Markdown',
            reply_markup=InlineKeyboardMarkup([[back_button("departments")]])
        )
    
    # Yangiliklar
    elif data.startswith('news_'):
        news_id = data.split('_')[1]
        news_items = db.get("news", [])
        news_item = next((n for n in news_items if str(n['id']) == news_id), None)
        
        if news_item:
            text = f"📢 *{news_item['title']}*\n\n"
            text += f"{news_item['content']}\n\n"
            text += f"📅 {news_item['date']}"
            
            keyboard = [[back_button("news")]]
            reply_markup = InlineKeyboardMarkup(keyboard)
            await query.edit_message_text(text, reply_markup=reply_markup, parse_mode='Markdown')
    
    # Admin funksiyalari
    elif data == 'admin_panel':
        await admin_panel_callback(query)
    
    elif data == 'admin_add_event':
        context.user_data['waiting_for'] = 'event_title'
        await query.edit_message_text(
            "📅 *Yangi tadbir qo'shish*\n\n"
            "Yangi tadbir qo'shish uchun quyidagi formatda ma'lumotlarni yuboring:\n\n"
            "*Format:*\n"
            "Sarlavha\n"
            "Sana\n" 
            "Vaqt\n"
            "Manzil\n"
            "Tavsif\n"
            "Ro'yxatdan o'tish linki\n\n"
            "Misol:\n"
            "Xalqaro Diplomatiya Kuni\n"
            "15-Dekabr, 2024\n"
            "10:00 - 17:00\n"
            "Asosiy Bino\n"
            "Xalqaro diplomatlar bilan uchrashuv\n"
            "https://forms.gle/example",
            parse_mode='Markdown',
            reply_markup=InlineKeyboardMarkup([[back_button("admin")]])
        )
    
    elif data == 'admin_add_gallery':
        context.user_data['waiting_for'] = 'gallery_title'
        await query.edit_message_text(
            "🖼 *Yangi rasm qo'shish*\n\n"
            "Yangi rasm qo'shish uchun quyidagi formatda ma'lumotlarni yuboring:\n\n"
            "*Format:*\n"
            "Sarlavha\n"
            "Sana\n"
            "Rasm URL\n"
            "Tavsif\n\n"
            "Misol:\n"
            "Xalqaro Konferensiya\n"
            "Noyabr 2025\n"
            "https://example.com/photo.jpg\n"
            "Xalqaro konferensiyadan lavhalar",
            parse_mode='Markdown',
            reply_markup=InlineKeyboardMarkup([[back_button("admin")]])
        )
    
    elif data == 'admin_add_news':
        context.user_data['waiting_for'] = 'news_title'
        await query.edit_message_text(
            "📢 *Yangi yangilik qo'shish*\n\n"
            "Yangi yangilik qo'shish uchun quyidagi formatda ma'lumotlarni yuboring:\n\n"
            "*Format:*\n"
            "Sarlavha\n"
            "Matn\n\n"
            "Misol:\n"
            "Yangi Hamkorlik\n"
            "Koreya universiteti bilan yangi hamkorlik shartnomasi imzolandi",
            parse_mode='Markdown',
            reply_markup=InlineKeyboardMarkup([[back_button("admin")]])
        )
    
    elif data == 'admin_stats':
        db = load_db()
        events_count = len(db.get("events", []))
        gallery_count = len(db.get("gallery", []))
        news_count = len(db.get("news", []))
        members_count = len(db.get("members", []))
        
        text = f"""
📊 *Admin Statistikasi*

• 📅 Tadbirlar: {events_count} ta
• 🖼 Galereya: {gallery_count} ta rasm  
• 📢 Yangiliklar: {news_count} ta
• 👥 A'zolar: {members_count} ta

📈 *Oxirgi o'zgarishlar:*
• Oxirgi tadbir: {db['events'][-1]['title'] if db['events'] else "Yo'q"}
• Oxirgi yangilik: {db['news'][-1]['title'] if db['news'] else "Yo'q"}
"""
        await query.edit_message_text(
            text,
            parse_mode='Markdown',
            reply_markup=InlineKeyboardMarkup([[back_button("admin")]])
        )

# Callback funksiyalari - TO'LIQ TUZATILGAN
async def departments_callback(query):
    text = """
📚 *Klub Bo'limlari*

*Har bir sohada mutaxassislar tayyorlash*

Quyidagi bo'limlardan birini tanlang batafsil ma'lumot olish uchun:
"""
    keyboard = [
        [InlineKeyboardButton("🌍 Xalqaro Aloqalar", callback_data="dept_international")],
        [InlineKeyboardButton("📊 Siyosiy Analitika", callback_data="dept_analytics")],
        [InlineKeyboardButton("🔬 Ilmiy Innovatsiyalar", callback_data="dept_innovation")],
        [InlineKeyboardButton("🚀 Loyiha Menejmenti", callback_data="dept_projects")],
        [InlineKeyboardButton("🤝 Ijtimoiy Faoliyat", callback_data="dept_social")],
        [InlineKeyboardButton("📢 Media va Targ'ibot", callback_data="dept_media")],
        [back_button("main")] ############################
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    try:
        await query.edit_message_text(text, reply_markup=reply_markup, parse_mode='Markdown')
    except Exception as e:
        # Agar xabarni o'zgartirib bo'lmasa, yangi xabar yuboramiz
        await query.message.reply_text(text, reply_markup=reply_markup, parse_mode='Markdown')

async def events_callback(query):
    db = load_db()
    events = db.get("events", [])
    
    text = """
📅 *Yaqinlashayotgan Tadbirlar*

*Klubimizning eng so'nggi va dolzarb tadbirlari*

Quyidagi tadbirlardan birini tanlang batafsil ma'lumot olish uchun:
"""
    
    keyboard = []
    for event in events:
        keyboard.append([InlineKeyboardButton(
            f"🎭 {event['title']}", 
            callback_data=f"event_{event['id']}"
        )])
    
    keyboard.append([InlineKeyboardButton("📝 Barcha Tadbirlar", callback_data="event_all")])
    keyboard.append([back_button("main")])
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    try:
        await query.edit_message_text(text, reply_markup=reply_markup, parse_mode='Markdown')
    except Exception as e:
        await query.message.reply_text(text, reply_markup=reply_markup, parse_mode='Markdown')

async def gallery_callback(query):
    db = load_db()
    gallery_items = db.get("gallery", [])
    
    text = """
🖼 *Faoliyat Galereyasi*

*So'nggi tadbirlardan lavhalar*

Quyidagi albomlardan birini tanlang batafsil ko'rish uchun:
"""
    
    keyboard = []
    for item in gallery_items:
        keyboard.append([InlineKeyboardButton(
            f"🖼 {item['title']}", 
            callback_data=f"gallery_{item['id']}"
        )])
    
    keyboard.append([InlineKeyboardButton("🌐 Barcha rasmlar (veb-saytda)", web_app=WebAppInfo(url="https://nextgen-diplomacy.vercel.app"))])
    keyboard.append([back_button("main")])
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    try:
        await query.edit_message_text(text, reply_markup=reply_markup, parse_mode='Markdown')
    except Exception as e:
        await query.message.reply_text(text, reply_markup=reply_markup, parse_mode='Markdown')

async def membership_callback(query):
    text = """
👥 *A'zolik Darajalari*

*Klubimiz a'zosi bo'ling va kelajak diplomatiyasining bir qismiga aylaning*

👁 *Kuzatuvchi* (Boshlang'ich)
├ ✅ Ochiq tadbirlarda ishtirok  
├ ✅ Onlayn resurslar bazasi
├ ✅ Asosiy treninglar
└ ✅ Ishtirok sertifikati

✅ *Faol A'zo* (Tavsiya etiladi)
├ ✅ Barcha trening va tadbirlar
├ ✅ Bo'limlarga qo'shilish  
├ ✅ Mentorlik dasturi
├ ✅ Loyihalarda ishtirok
└ ✅ Mukammallik sertifikati

🤝 *Hamkor* (Tashkilotlar uchun)
├ ✅ Maxsus korporativ treninglar
├ ✅ Brending imkoniyatlari
├ ✅ Eksklyuziv kontent
├ ✅ VIP qo'llab-quvvatlash
└ ✅ Hamkorlik sertifikati
"""
    
    keyboard = [
        [InlineKeyboardButton("👁 Kuzatuvchi bo'lish", callback_data="member_observer"),
         InlineKeyboardButton("✅ Faol a'zo bo'lish", callback_data="member_active")],
        [InlineKeyboardButton("🤝 Hamkor bo'lish", callback_data="member_partner")],
        [InlineKeyboardButton("📝 Ariza topshirish", callback_data="apply_membership")],
        [back_button("main")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    try:
        await query.edit_message_text(text, reply_markup=reply_markup, parse_mode='Markdown')
    except Exception as e:
        await query.message.reply_text(text, reply_markup=reply_markup, parse_mode='Markdown')

async def news_callback(query):
    db = load_db()
    news_items = db.get("news", [])
    
    text = """
ℹ️ *So'nggi Yangiliklar*

*Klubimizning eng so'nggi voqealari*

Quyidagi yangiliklardan birini tanlang batafsil o'qish uchun:
"""
    
    keyboard = []
    for news_item in news_items:
        keyboard.append([InlineKeyboardButton(
            f"📢 {news_item['title']}", 
            callback_data=f"news_{news_item['id']}"
        )])
    
    keyboard.append([back_button("main")])
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    try:
        await query.edit_message_text(text, reply_markup=reply_markup, parse_mode='Markdown')
    except Exception as e:
        await query.message.reply_text(text, reply_markup=reply_markup, parse_mode='Markdown')

async def goals_callback(query):
    text = """
🎯 *Klub Maqsadlari*

*Kelajak diplomatiyasini shakllantirish*

1️⃣ *Xalqaro Yetakchilarni Tarbiyalash*
   Xalqaro maydonda muvaffaqiyatli ishlay oladigan yangi avlod yetakchilarini shakllantirish 
   va ularning professional rivojlanishiga yordam berish.

2️⃣ *Professional Ko'nikmalarni Rivojlantirish*  
   Diplomatik, muzokara, analitik va boshqaruv ko'nikmalarini rivojlantirish orqali 
   a'zolarning raqobatbardoshligini oshirish.

3️⃣ *Xalqaro Hamkorlikni Kengaytirish*
   Xalqaro tashkilotlar, elchixonalar va xorijiy universitetlar bilan aloqalarni 
   mustahkamlash va yangi hamkorlik yo'nalishlarini ochish.

4️⃣ *Yoshlar Tashabbuslarini Qo'llab-Quvvatlash*
   Yosh mutaxassislarning loyiha va tashabbuslarini amalga oshirishga yordam berish, 
   ularning g'oyalarini moliyaviy va metodik qo'llab-quvvatlash.
"""
    keyboard = [
        [InlineKeyboardButton("📚 Bo'limlar", callback_data="dept_main"),
         InlineKeyboardButton("📅 Tadbirlar", callback_data="events_main")],
        [back_button("main")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    try:
        await query.edit_message_text(text, reply_markup=reply_markup, parse_mode='Markdown')
    except Exception as e:
        await query.message.reply_text(text, reply_markup=reply_markup, parse_mode='Markdown')

async def contact_callback(query):
    text = """
📞 *Bog'lanish*

*Savollaringiz bo'lsa, biz bilan bog'laning*

📍 *Manzil:*
Toshkent shahar, Mirzo ulugbek tumani
Jahon Iqtisodiyoti va Diplomatiya universiteti

📞 *Telefon:*
+998 94 070 08 31 (Ofis)
+998 90 758 41 41 (Qabulxona)

📧 *Email:*
nextgendiplomatsclub@gmail.com (Umumiy)
baxtiyor.baxodirov2006@gmail.com (Rahbar).

🕐 *Ish Vaqti:*
Dushanba - Juma: 9:00 - 18:00
Shanba - Yakshanba: Dam olish kuni

🌐 *Ijtimoiy Tarmoqlar:*
Telegram, Instagram, YouTube, LinkedIn
"""
    
    keyboard = [
        [InlineKeyboardButton("📢 Telegram Kanali", url="https://t.me/nextgendiplomatsuwed")],
        [InlineKeyboardButton("📷 Instagram", url="https://instagram.com/nextgendiplomats_official")],
        [InlineKeyboardButton("📍 Lokatsiya", callback_data="location")],
        [InlineKeyboardButton("📝 Murojaat qoldirish", callback_data="contact_form")],
        [back_button("main")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    try:
        await query.edit_message_text(text, reply_markup=reply_markup, parse_mode='Markdown')
    except Exception as e:
        await query.message.reply_text(text, reply_markup=reply_markup, parse_mode='Markdown')

async def admin_panel_callback(query):
    db = load_db()
    events_count = len(db.get("events", []))
    gallery_count = len(db.get("gallery", []))
    news_count = len(db.get("news", []))
    
    text = f"""
⚙️ *Admin Panel*

📊 *Statistika:*
• 📅 Tadbirlar: {events_count} ta
• 🖼 Galereya: {gallery_count} ta rasm  
• 📢 Yangiliklar: {news_count} ta

Quyidagi amallardan birini tanlang:
"""
    
    try:
        await query.edit_message_text(
            text,
            reply_markup=admin_keyboard(),
            parse_mode='Markdown'
        )
    except Exception as e:
        await query.message.reply_text(
            text,
            reply_markup=admin_keyboard(),
            parse_mode='Markdown'
        )

# Admin buyruqlari
async def handle_admin_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if user.id not in ADMINS:
        return
    
    waiting_for = context.user_data.get('waiting_for')
    text = update.message.text
    
    if waiting_for == 'event_title':
        context.user_data['new_event'] = {'title': text}
        context.user_data['waiting_for'] = 'event_date'
        await update.message.reply_text("📅 Endi tadbir sanasini yuboring:\nMisol: 15-Dekabr, 2024")
    
    elif waiting_for == 'event_date':
        context.user_data['new_event']['date'] = text
        context.user_data['waiting_for'] = 'event_time'
        await update.message.reply_text("🕙 Endi tadbir vaqtini yuboring:\nMisol: 10:00 - 17:00")
    
    elif waiting_for == 'event_time':
        context.user_data['new_event']['time'] = text
        context.user_data['waiting_for'] = 'event_location'
        await update.message.reply_text("📍 Endi tadbir manzilini yuboring:\nMisol: Asosiy Bino")
    
    elif waiting_for == 'event_location':
        context.user_data['new_event']['location'] = text
        context.user_data['waiting_for'] = 'event_description'
        await update.message.reply_text("📝 Endi tadbir tavsifini yuboring:")
    
    elif waiting_for == 'event_description':
        context.user_data['new_event']['description'] = text
        context.user_data['waiting_for'] = 'event_link'
        await update.message.reply_text("🔗 Endi ro'yxatdan o'tish linkini yuboring:\nMisol: https://forms.gle/example")
    
    elif waiting_for == 'event_link':
        context.user_data['new_event']['registration_link'] = text
        
        # Tadbirni saqlash
        db = load_db()
        new_id = max([e['id'] for e in db['events']]) + 1 if db['events'] else 1
        new_event = context.user_data['new_event']
        new_event['id'] = new_id
        db['events'].append(new_event)
        save_db(db)
        
        del context.user_data['waiting_for']
        del context.user_data['new_event']
        
        await update.message.reply_text(
            f"✅ *Yangi tadbir muvaffaqiyatli qo'shildi!*\n\n"
            f"🎭 *{new_event['title']}*\n"
            f"📅 {new_event['date']} | 🕙 {new_event['time']}\n"
            f"📍 {new_event['location']}\n\n"
            f"Tadbir endi botda ko'rinadi.",
            parse_mode='Markdown'
        )
    
    elif waiting_for == 'gallery_title':
        context.user_data['new_gallery'] = {'title': text}
        context.user_data['waiting_for'] = 'gallery_date'
        await update.message.reply_text("📅 Endi rasm sanasini yuboring:\nMisol: Noyabr 2025")
    
    elif waiting_for == 'gallery_date':
        context.user_data['new_gallery']['date'] = text
        context.user_data['waiting_for'] = 'gallery_url'
        await update.message.reply_text("🔗 Endi rasm URL manzilini yuboring:\nMisol: https://example.com/photo.jpg")
    
    elif waiting_for == 'gallery_url':
        context.user_data['new_gallery']['image_url'] = text
        context.user_data['waiting_for'] = 'gallery_description'
        await update.message.reply_text("📝 Endi rasm tavsifini yuboring:")
    
    elif waiting_for == 'gallery_description':
        context.user_data['new_gallery']['description'] = text
        
        # Rasmni saqlash
        db = load_db()
        new_id = max([g['id'] for g in db['gallery']]) + 1 if db['gallery'] else 1
        new_gallery = context.user_data['new_gallery']
        new_gallery['id'] = new_id
        db['gallery'].append(new_gallery)
        save_db(db)
        
        del context.user_data['waiting_for']
        del context.user_data['new_gallery']
        
        await update.message.reply_text(
            f"✅ *Yangi rasm muvaffaqiyatli qo'shildi!*\n\n"
            f"🖼 *{new_gallery['title']}*\n"
            f"📅 {new_gallery['date']}\n\n"
            f"Rasm endi galereyada ko'rinadi.",
            parse_mode='Markdown'
        )
    
    elif waiting_for == 'news_title':
        context.user_data['new_news'] = {'title': text}
        context.user_data['waiting_for'] = 'news_content'
        await update.message.reply_text("📝 Endi yangilik matnini yuboring:")
    
    elif waiting_for == 'news_content':
        context.user_data['new_news']['content'] = text
        context.user_data['new_news']['date'] = datetime.now().strftime("%Y-%m-%d")
        
        # Yangilikni saqlash
        db = load_db()
        new_id = max([n['id'] for n in db['news']]) + 1 if db['news'] else 1
        new_news = context.user_data['new_news']
        new_news['id'] = new_id
        db['news'].append(new_news)
        save_db(db)
        
        del context.user_data['waiting_for']
        del context.user_data['new_news']
        
        await update.message.reply_text(
            f"✅ *Yangi yangilik muvaffaqiyatli qo'shildi!*\n\n"
            f"📢 *{new_news['title']}*\n\n"
            f"Yangilik endi botda ko'rinadi.",
            parse_mode='Markdown'
        )

# Message handler
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    user = update.effective_user
    
    # Admin input ni tekshirish
    if context.user_data.get('waiting_for'):
        await handle_admin_input(update, context)
        return
    
    if text == "🌐 Web App Ochish":
        # Faqat Web App uchun alohida keyboard
        keyboard = [
            [KeyboardButton("🌐 Veb-saytga kirish", web_app=WebAppInfo(url="https://nextgen-diplomacy.vercel.app"))],
            [KeyboardButton("⬅️ Orqaga")]  # Orqaga tugmasi
        ]
        reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
        
        await update.message.reply_text(
            "🌐 *Veb-saytga kirish*\n\nQuyidagi tugma orqali to'liq veb-saytga o'ting:",
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )
    
    elif text == "⬅️ Orqaga":  # Orqaga tugmasi bosilganda
        if user.id in ADMINS:
            keyboard = [
                [KeyboardButton("🌐 Web App Ochish"), KeyboardButton("🏛 Klub Haqida")],
                [KeyboardButton("📚 Bo'limlarimiz"), KeyboardButton("🎯 Maqsadlarimiz")],
                [KeyboardButton("📅 Tadbirlar"), KeyboardButton("👥 A'zolik")],
                [KeyboardButton("🖼 Galereya"), KeyboardButton("📞 Bog'lanish")],
                [KeyboardButton("⚙️ Admin Panel"), KeyboardButton("ℹ️ Yangiliklar")]
            ]
            reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
        else:
            reply_markup = main_keyboard()
        
        await update.message.reply_text(
            "🏠 *Asosiy Menyu*\n\nQuyidagi bo'limlardan birini tanlang:",
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )
    
    elif text == "🏛 Klub Haqida":
        await about(update, context)
    elif text == "📚 Bo'limlarimiz":
        await departments(update, context)
    elif text == "🎯 Maqsadlarimiz":
        await goals(update, context)
    elif text == "📅 Tadbirlar":
        await events(update, context)
    elif text == "👥 A'zolik":
        await membership(update, context)
    elif text == "🖼 Galereya":
        await gallery(update, context)
    elif text == "📞 Bog'lanish":
        await contact(update, context)
    elif text == "ℹ️ Yangiliklar":
        await news(update, context)
    elif text == "⚙️ Admin Panel" and user.id in ADMINS:
        await admin_panel(update, context)
    else:
        await update.message.reply_text(
            "Iltimos, quyidagi tugmalardan birini tanlang:",
            reply_markup=main_keyboard()
        )

# Asosiy funksiya
def main():
    # Database ni yaratish
    load_db()
    
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("admin", admin_panel))
    application.add_handler(CallbackQueryHandler(button_handler))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    # Botni ishga tushirish
    print("🤖 Bot ishga tushdi...")
    print("📁 Database fayli yaratildi: nextgen_db.json")
    print("⚙️ Admin paneli faol")
    application.run_polling()

if __name__ == '__main__':
    main()



    ###1. Internetga rasm yuklash (Eng yaxshi usul)

###Rasmni imgbb.com, imgur.com, telegraph.yandex.com kabi servislarga yuklang