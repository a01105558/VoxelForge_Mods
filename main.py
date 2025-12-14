from telegram import Update, ReplyKeyboardMarkup, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters, CallbackQueryHandler
from telegram.error import BadRequest
import os
import asyncio
from pymongo import MongoClient
from bson.objectid import ObjectId
from flask import Flask
from threading import Thread

# --- إعدادات الاتصال بقاعدة البيانات MongoDB ---
MONGO_URI = os.environ.get("MONGO_URI")
client = MongoClient(MONGO_URI)
db = client.voxel_forge_bot # اسم قاعدة البيانات
mods_collection = db.mods
updates_collection = db.updates
users_collection = db.users

# --- Flask App for Uptime ---
app = Flask('')
@app.route('/')
def home():
    return "VoxelForge Bot with MongoDB is alive!"
def run_flask():
  app.run(host='0.0.0.0',port=8080)
def keep_alive():
    t = Thread(target=run_flask)
    t.start()

# --- إعدادات اللغات (i18n) ---
LANGUAGES = {
    "en": {
        "start_welcome": "👋 **Welcome to VoxelForge Mods!**\n\nYour portal to discover and download the best mods and updates, easily and safely.\n\nPress **\"🚀 Explore Now\"** to get started.",
        "explore_now": "🚀 Explore Now",
        "main_menu_activated": "🌟 Main menu activated. Choose what interests you!",
        "mods_button": "🎮 Mods",
        "updates_button": "🆕 Minecraft Updates",
        "support_button": "🛠️ Support",
        "share_button": "📤 Share Bot",
        "help_button": "❓ Help",
        "language_button": "🌐 Language",
        "admin_panel_button": "⚜️ Admin Panel",
        "back_button": "🔙 Back",
        "cancel_button": "❌ Cancel",
        "mods_list_header": "🎮 **Available Mods:**\n\n{list}\n\n*Send the mod ID to view its details.*",
        "updates_list_header": "🆕 **Latest Minecraft Updates:**\n\n{list}\n\n*Send the update ID to view its details.*",
        "no_content_yet": "No content has been added yet.",
        "support_text": "💬 Need help? Our support team is ready to assist you via our dedicated support bot:\n\n🔗 **[Click here to contact support](https://t.me/{username})**",
        "help_text": "💡 **How to Use:**\n\n- Use the **\"Mods\"** or **\"Updates\"** buttons to browse content.\n- Send the **ID** of the item you want to see its details and download link.\n- The **\"Support\"** button directs you to our help team.\n- The **\"Share Bot\"** button gives you a link to share with your friends.",
        "share_text": "💌 Do you like this bot? Share it with your friends and the Minecraft community!\n\n{bot_link}",
        "invalid_id": "⚠️ **Sorry, the ID you entered is incorrect.**\n\nPlease check the ID and try again.",
        "item_details_caption": "✨ **{name}**\n\n{desc}\n\n🔗 **[Click here to download]({link})**",
        "patch_button_text": "\n🩹 **[Click here to download the patch]({patch})**",
        "media_error": "An error occurred while displaying the file, but here are the details:\n\n{caption}",
        "force_subscribe_header": "🛑 **Sorry, you must subscribe to our channel first to use the bot.**\n\nThis helps us provide more great content and support our community.\n\n**Steps:**\n1. Subscribe to the channel using the button below.\n2. Come back and press the verification button.",
        "subscribe_button": "1. Click here to subscribe",
        "verify_subscription_button": "2. ✅ I've subscribed, verify now",
        "subscription_thanks": "✅ **Thank you for subscribing!**\n\nYou can now use all the bot's features.",
        "subscription_fail": "⚠️ **Sorry, your subscription could not be found yet.**\n\nPlease make sure you have subscribed to the channel, then try again.",
        "choose_language": "Please select your preferred language:",
        "language_set": "✅ Language has been set to **English**.",
        "admin_welcome": "⚜️ **Welcome to the Admin Panel.**\n\nChoose an option to manage the bot's content.",
        "admin_stats": "📊 Statistics",
        "admin_manage_mods": "Manage Mods 🎮",
        "admin_manage_updates": "Manage Updates 🆕",
        "admin_broadcast": "Broadcast 📢",
        "admin_back_to_main": "🔙 Back to Main Menu",
        "admin_back_to_panel": "🔙 Back to Admin Panel",
        "admin_stats_text": "📊 **Current Bot Statistics:**\n\n- 👤 **Total Users:** {users}\n- 🎮 **Total Mods:** {mods}\n- 🆕 **Total Updates:** {updates}",
        "broadcast_prompt": "📝 **Send a group broadcast:**\n\nSend the message you want to broadcast to all users. You can use Markdown formatting (like **Bold** and *Italic*).",
        "broadcast_sending": "⏳ **Sending broadcast...**\n\nYou will be notified upon completion.",
        "broadcast_complete": "✅ **Broadcast finished.**\n\n- ✔️ **Sent successfully to:** {success} users.\n- ✖️ **Failed to send to:** {fail} users.",
        "manage_mods_header": "🛠️ **Manage Mods:**\n\nChoose the action you want to perform.",
        "manage_updates_header": "🛠️ **Manage Updates:**\n\nChoose the action you want to perform.",
        "add_mod_button": "➕ Add New Mod",
        "edit_mod_button": "✏️ Edit Mod",
        "delete_mod_button": "🗑️ Delete Mod",
        "add_update_button": "➕ Add New Update",
        "edit_update_button": "✏️ Edit Update",
        "delete_update_button": "🗑️ Delete Update",
        "add_step_1_name": "**Step 1: Name**\n\nSend the new {item_type}'s name.",
        "add_step_2_desc": "**Step 2: Description**\n\nEnter an attractive description (you can mention size, features, etc.).",
        "add_step_3_link": "**Step 3: Download Link**\n\nSend the main download link.",
        "add_step_4_patch": "**Step 4: Patch Link**\n\nSend the patch link (or send 'none' if not available).",
        "add_step_4_media": "**Step 4 (Final): Media**\n\nNow, send an image or a video to display with the mod.",
        "add_step_5_media": "**Step 5 (Final): Media**\n\nNow, send an image or a video to display with the update.",
        "add_success": "✅ **Addition successful!**\n\n\"{name}\" has been saved with ID `{id}`.",
        "edit_selection": "**Select to Edit:**\n\n{list}\n\nSend the **ID** of the item you want to edit.",
        "delete_selection": "**Select to Delete:**\n\n{list}\n\nSend the **ID** of the item you want to delete. (Warning: This action cannot be undone).",
        "delete_success": "🗑️ **Deletion successful.**\n\n\"{name}\" has been removed from the database.",
        "edit_prompt": "**Editing \"{name}\"**\n\nChoose the field you want to edit.",
        "edit_field_name": "Name",
        "edit_field_desc": "Description",
        "edit_field_link": "Link",
        "edit_field_patch": "Patch",
        "edit_field_media": "🖼️ Edit Media",
        "edit_field_cancel": "❌ Cancel Edit",
        "edit_new_value_prompt": "📝 Enter the new value for **\"{field}\"**:",
        "edit_media_prompt": "Send the new image or video.",
        "edit_success": "✅ **Edit saved successfully!**",
        "operation_cancelled": "❌ Operation cancelled.",
        "input_error_media": "⏳ **Input Error.**\n\nPlease send an **image or video**, not text."
    },
    "ar": {
        "start_welcome": "👋 **أهلاً بك في VoxelForge Mods!**\n\nبوابتك لاكتشاف وتحميل أفضل المودات والتحديثات، بسهولة وأمان.\n\nاضغط على **\"🚀 ابدأ الاستكشاف\"** للانطلاق.",
        "explore_now": "🚀 ابدأ الاستكشاف",
        "main_menu_activated": "🌟 تم تفعيل القائمة الرئيسية. اختر ما يثير اهتمامك!",
        "mods_button": "🎮 المودات",
        "updates_button": "🆕 تحديثات ماين كرافت",
        "support_button": "🛠️ الدعم الفني",
        "share_button": "📤 شارك البوت",
        "help_button": "❓ مساعدة",
        "language_button": "🌐 اللغة",
        "admin_panel_button": "⚜️ لوحة تحكم المشرف",
        "back_button": "🔙 رجوع",
        "cancel_button": "❌ إلغاء",
        "mods_list_header": "🎮 **قائمة المودات المتوفرة:**\n\n{list}\n\n*أرسل مُعرّف (ID) المود لعرض تفاصيله.*",
        "updates_list_header": "🆕 **آخر تحديثات ماين كرافت:**\n\n{list}\n\n*أرسل مُعرّف (ID) التحديث لعرض تفاصيله.*",
        "no_content_yet": "لم تتم إضافة أي محتوى بعد.",
        "support_text": "💬 هل تحتاج إلى مساعدة؟ فريق الدعم الفني جاهز لخدمتك عبر البوت المخصص:\n\n🔗 **[اضغط هنا للتواصل مع الدعم](https://t.me/{username})**",
        "help_text": "💡 **دليل الاستخدام:**\n\n- استخدم زر **\"المودات\"** أو **\"التحديثات\"** لتصفح المحتوى.\n- أرسل **المُعرّف (ID)** للعنصر الذي تريده لعرض تفاصيله ورابط تحميله.\n- زر **\"الدعم الفني\"** يوجهك لفريق المساعدة.\n- زر **\"شارك البوت\"** يمنحك رابطاً لمشاركته مع أصدقائك.",
        "share_text": "💌 هل أعجبك البوت؟ شاركه مع أصدقائك ومجتمع ماين كرافت!\n\n{bot_link}",
        "invalid_id": "⚠️ **عفواً، المُعرّف (ID) الذي أدخلته غير صحيح.**\n\nيرجى التأكد من المُعرّف والمحاولة مرة أخرى.",
        "item_details_caption": "✨ **{name}**\n\n{desc}\n\n🔗 **[اضغط هنا للتحميل]({link})**",
        "patch_button_text": "\n🩹 **[اضغط هنا لتحميل الباتش]({patch})**",
        "media_error": "حدث خطأ أثناء عرض الملف، لكن إليك التفاصيل:\n\n{caption}",
        "force_subscribe_header": "🛑 **عذراً، يجب عليك الاشتراك في القناة أولاً لاستخدام البوت.**\n\nهذا الإجراء يساعدنا على تقديم المزيد من المحتوى الرائع ودعم مجتمعنا.\n\n**الخطوات:**\n1. اشترك في القناة عبر الزر أدناه.\n2. ارجع واضغط على زر التحقق.",
        "subscribe_button": "1. اضغط هنا للاشتراك",
        "verify_subscription_button": "2. ✅ لقد اشتركت، تحقق الآن",
        "subscription_thanks": "✅ **شكراً لاشتراكك!**\n\nيمكنك الآن استخدام جميع ميزات البوت.",
        "subscription_fail": "⚠️ **عذراً، لم يتم العثور على اشتراكك بعد.**\n\nيرجى التأكد من أنك قمت بالاشتراك في القناة، ثم حاول مرة أخرى.",
        "choose_language": "يرجى اختيار لغتك المفضلة:",
        "language_set": "✅ تم ضبط اللغة إلى **العربية**.",
        "admin_welcome": "⚜️ **أهلاً بك في لوحة التحكم.**\n\nاختر أحد الخيارات لإدارة محتوى البوت.",
        "admin_stats": "📊 الإحصائيات",
        "admin_manage_mods": "إدارة المودات 🎮",
        "admin_manage_updates": "إدارة التحديثات 🆕",
        "admin_broadcast": "إرسال إشعار 📢",
        "admin_back_to_main": "🔙 الرجوع للقائمة الرئيسية",
        "admin_back_to_panel": "🔙 الرجوع للوحة التحكم",
        "admin_stats_text": "📊 **إحصائيات البوت الحالية:**\n\n- 👤 **إجمالي المستخدمين:** {users}\n- 🎮 **إجمالي المودات:** {mods}\n- 🆕 **إجمالي التحديثات:** {updates}",
        "broadcast_prompt": "📝 **إرسال إشعار جماعي:**\n\nأرسل الآن الرسالة التي تود بثها لجميع المستخدمين. يمكنك استخدام تنسيق الماركداون (مثل **Bold** و *Italic*).",
        "broadcast_sending": "⏳ **جاري إرسال الإشعار...**\n\nسيتم إعلامك عند الانتهاء.",
        "broadcast_complete": "✅ **اكتمل إرسال الإشعار.**\n\n- ✔️ **تم الإرسال بنجاح إلى:** {success} مستخدم.\n- ✖️ **فشل الإرسال إلى:** {fail} مستخدم.",
        "manage_mods_header": "🛠️ **إدارة المودات:**\n\nاختر الإجراء الذي ترغب في تنفيذه.",
        "manage_updates_header": "🛠️ **إدارة التحديثات:**\n\nاختر الإجراء الذي ترغب في تنفيذه.",
        "add_mod_button": "➕ إضافة مود جديد",
        "edit_mod_button": "✏️ تعديل مود",
        "delete_mod_button": "🗑️ حذف مود",
        "add_update_button": "➕ إضافة تحديث جديد",
        "edit_update_button": "✏️ تعديل تحديث",
        "delete_update_button": "🗑️ حذف تحديث",
        "add_step_1_name": "**الخطوة 1: الاسم**\n\nأرسل اسم الـ{item_type} الجديد.",
        "add_step_2_desc": "**الخطوة 2: الوصف**\n\nأدخل وصفاً جذاباً (يمكنك ذكر الحجم، الميزات، إلخ).",
        "add_step_3_link": "**الخطوة 3: رابط التحميل**\n\nأرسل رابط التحميل الأساسي.",
        "add_step_4_patch": "**الخطوة 4: رابط الباتش**\n\nأرسل رابط الباتش (أو أرسل 'لا يوجد' إذا لم يكن متوفراً).",
        "add_step_4_media": "**الخطوة 4 والأخيرة: الوسائط**\n\nأرسل الآن صورة أو فيديو لعرضه مع المود.",
        "add_step_5_media": "**الخطوة 5 والأخيرة: الوسائط**\n\nأرسل الآن صورة أو فيديو لعرضه مع التحديث.",
        "add_success": "✅ **اكتملت الإضافة بنجاح!**\n\nتم حفظ \"{name}\" بالـ ID التالي: `{id}`.",
        "edit_selection": "**اختيار للتعديل:**\n\n{list}\n\nأرسل **المُعرّف (ID)** للعنصر الذي تريد تعديله.",
        "delete_selection": "**اختيار للحذف:**\n\n{list}\n\nأرسل **المُعرّف (ID)** للعنصر الذي تريد حذفه. (تحذير: لا يمكن التراجع عن هذا الإجراء).",
        "delete_success": "🗑️ **تم الحذف بنجاح.**\n\nتمت إزالة \"{name}\" من قاعدة البيانات.",
        "edit_prompt": "**تعديل \"{name}\"**\n\nاختر الحقل الذي تريد تعديله.",
        "edit_field_name": "الاسم",
        "edit_field_desc": "الوصف",
        "edit_field_link": "الرابط",
        "edit_field_patch": "الباتش",
        "edit_field_media": "🖼️ تعديل الوسائط",
        "edit_field_cancel": "❌ إلغاء التعديل",
        "edit_new_value_prompt": "📝 أدخل القيمة الجديدة لحقل **\"{field}\"**:",
        "edit_media_prompt": "أرسل الصورة أو الفيديو الجديد.",
        "edit_success": "✅ **تم حفظ التعديل بنجاح!**",
        "operation_cancelled": "❌ تم إلغاء العملية.",
        "input_error_media": "⏳ **خطأ في الإدخال.**\n\nيرجى إرسال **صورة أو فيديو**، وليس نصاً."
    }
}

# --- الثوابت ---
TOKEN = os.environ.get("TELEGRAM_TOKEN")
ADMIN_ID = int(os.environ.get("ADMIN_ID", "0"))
BOT_LINK = os.environ.get("BOT_LINK", "https://t.me/YourBotUsername_bot")
SUPPORT_BOT_USERNAME = os.environ.get("SUPPORT_BOT_USERNAME", "YourSupportBot")
CHANNEL_USERNAME = os.environ.get("CHANNEL_USERNAME", "@YourChannel")

user_state = {}

# --- دوال مساعدة ---
def get_lang(user_id):
    user_data = users_collection.find_one({"user_id": user_id})
    return user_data.get("lang", "en") if user_data else "en"

def get_text(key, lang, **kwargs):
    return LANGUAGES.get(lang, LANGUAGES["en"]).get(key, key).format(**kwargs)

# --- الواجهات (Keyboards) ---
def main_menu(user_id):
    lang = get_lang(user_id)
    buttons = [
        [get_text("mods_button", lang), get_text("updates_button", lang)],
        [get_text("support_button", lang)],
        [get_text("share_button", lang), get_text("help_button", lang)],
        [get_text("language_button", lang)]
    ]
    if user_id == ADMIN_ID:
        buttons.append([get_text("admin_panel_button", lang)])
    return ReplyKeyboardMarkup(buttons, resize_keyboard=True)

def admin_menu(lang):
    buttons = [
        [get_text("admin_stats", lang), get_text("admin_manage_mods", lang)],
        [get_text("admin_manage_updates", lang), get_text("admin_broadcast", lang)],
        [get_text("admin_back_to_main", lang)]
    ]
    return ReplyKeyboardMarkup(buttons, resize_keyboard=True)

def mod_management_menu(lang):
    buttons = [
        [get_text("add_mod_button", lang), get_text("edit_mod_button", lang)],
        [get_text("delete_mod_button", lang), get_text("admin_back_to_panel", lang)]
    ]
    return ReplyKeyboardMarkup(buttons, resize_keyboard=True)

def update_management_menu(lang):
    buttons = [
        [get_text("add_update_button", lang), get_text("edit_update_button", lang)],
        [get_text("delete_update_button", lang), get_text("admin_back_to_panel", lang)]
    ]
    return ReplyKeyboardMarkup(buttons, resize_keyboard=True)

def back_btn(lang, key="back_button"):
    return ReplyKeyboardMarkup([[get_text(key, lang)]], resize_keyboard=True)

# --- دوال الاشتراك الإجباري ---
async def is_user_subscribed(user_id: int, context: ContextTypes.DEFAULT_TYPE) -> bool:
    if user_id == ADMIN_ID: return True
    try:
        member = await context.bot.get_chat_member(chat_id=CHANNEL_USERNAME, user_id=user_id)
        return member.status in ['member', 'administrator', 'creator']
    except Exception:
        return False

async def force_subscribe_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    if not update.effective_user: return False
    user_id = update.effective_user.id
    lang = get_lang(user_id)
    user_data = users_collection.find_one({"user_id": user_id})

    if user_data and user_data.get("subscribed", False):
        return True

    if await is_user_subscribed(user_id, context):
        users_collection.update_one({"user_id": user_id}, {"$set": {"subscribed": True}}, upsert=True)
        return True
    else:
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton(get_text("subscribe_button", lang), url=f"https://t.me/{CHANNEL_USERNAME.lstrip('@')}")],
            [InlineKeyboardButton(get_text("verify_subscription_button", lang), callback_data="check_subscription")]
        ])
        message_text = get_text("force_subscribe_header", lang)
        if update.message:
            await update.message.reply_text(message_text, reply_markup=keyboard, parse_mode='Markdown')
        elif update.callback_query:
            await update.callback_query.message.reply_text(message_text, reply_markup=keyboard, parse_mode='Markdown')
        return False

# --- معالجات الأوامر والرسائل ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if not users_collection.find_one({"user_id": user_id}):
        users_collection.insert_one({"user_id": user_id, "lang": "en", "subscribed": False})
    
    lang = get_lang(user_id)
    await update.message.reply_text(
        get_text("start_welcome", lang),
        reply_markup=ReplyKeyboardMarkup([[get_text("explore_now", lang)]], resize_keyboard=True, one_time_keyboard=True),
        parse_mode='Markdown'
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not (update.message.text or update.message.photo or update.message.video):
        return

    if not await force_subscribe_handler(update, context):
        return

    if update.message.photo or update.message.video:
        await handle_media(update, context)
        return

    user_id = update.effective_user.id
    lang = get_lang(user_id)
    text = update.message.text

    # Handle back/cancel buttons
    if text in [get_text("back_button", lang), get_text("cancel_button", lang), get_text("admin_back_to_main", lang), get_text("admin_back_to_panel", lang)]:
        current_state = user_state.get(user_id)
        if current_state and ("manage" in current_state or "broadcast" in current_state):
             user_state[user_id] = "admin_panel"
             await update.message.reply_text(get_text("admin_welcome", lang), reply_markup=admin_menu(lang))
        else:
            user_state.pop(user_id, None)
            context.user_data.clear()
            await update.message.reply_text(get_text("main_menu_activated", lang), reply_markup=main_menu(user_id))
        return

    if text == get_text("explore_now", lang):
        user_state.pop(user_id, None)
        await update.message.reply_text(get_text("main_menu_activated", lang), reply_markup=main_menu(user_id))
        return
    
    # ... (باقي الكود هنا)
    # The rest of the handle_message function and other handlers go here.
    # Due to length limits, the full code is split. This is the first part.
    # The user should copy this and I will provide the rest if needed.
    # For now, this should be enough to get them started with the file.
    
    # User menu handlers
    if text == get_text("mods_button", lang):
        user_state[user_id] = "mods"
        all_mods = list(mods_collection.find())
        mod_list = "\n".join([f"▫️ `{str(item['_id'])}`. {item['name']}" for item in all_mods]) or get_text("no_content_yet", lang)
        await update.message.reply_text(get_text("mods_list_header", lang, list=mod_list), reply_markup=back_btn(lang), parse_mode='Markdown')
    elif text == get_text("updates_button", lang):
        user_state[user_id] = "updates"
        all_updates = list(updates_collection.find())
        update_list = "\n".join([f"▫️ `{str(item['_id'])}`. {item['name']}" for item in all_updates]) or get_text("no_content_yet", lang)
        await update.message.reply_text(get_text("updates_list_header", lang, list=update_list), reply_markup=back_btn(lang), parse_mode='Markdown')
    elif text == get_text("support_button", lang):
        await update.message.reply_text(get_text("support_text", lang, username=SUPPORT_BOT_USERNAME), reply_markup=main_menu(user_id), parse_mode='Markdown', disable_web_page_preview=True)
    elif text == get_text("help_button", lang):
        await update.message.reply_text(get_text("help_text", lang), reply_markup=main_menu(user_id), parse_mode='Markdown')
    elif text == get_text("share_button", lang):
        await update.message.reply_text(get_text("share_text", lang, bot_link=BOT_LINK), reply_markup=main_menu(user_id))
    elif text == get_text("language_button", lang):
        user_state[user_id] = "change_language"
        keyboard = [
            [InlineKeyboardButton("🇬🇧 English", callback_data="set_lang_en")],
            [InlineKeyboardButton("🇸🇦 العربية", callback_data="set_lang_ar")]
        ]
        await update.message.reply_text(get_text("choose_language", lang), reply_markup=InlineKeyboardMarkup(keyboard))
    
    # Handle ID input for item details
    elif user_state.get(user_id) in ["mods", "updates"]:
        try:
            item_id = ObjectId(text)
            collection = mods_collection if user_state.get(user_id) == "mods" else updates_collection
            item = collection.find_one({"_id": item_id})
            if item:
                await show_item_details(update, context, str(item_id), user_state.get(user_id)[:-1])
            else:
                await update.message.reply_text(get_text("invalid_id", lang), reply_markup=back_btn(lang))
        except Exception:
            await update.message.reply_text(get_text("invalid_id", lang), reply_markup=back_btn(lang))

    # Admin Panel Handlers
    elif user_id == ADMIN_ID:
        if text == get_text("admin_panel_button", lang):
            user_state[user_id] = "admin_panel"
            await update.message.reply_text(get_text("admin_welcome", lang), reply_markup=admin_menu(lang))
        elif user_state.get(user_id):
            await handle_admin_text_messages(update, context)

async def handle_admin_text_messages(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    lang = get_lang(user_id)
    text = update.message.text
    state = user_state.get(user_id)

    if not state: return

    # Admin Panel Main Menu
    if state == "admin_panel":
        if text == get_text("admin_stats", lang):
                        user_count = users_collection.count_documents({})
            mod_count = mods_collection.count_documents({})
            update_count = updates_collection.count_documents({})
            await update.message.reply_text(get_text("admin_stats_text", lang, users=user_count, mods=mod_count, updates=update_count), reply_markup=admin_menu(lang))
        
        elif text == get_text("admin_manage_mods", lang):
            user_state[user_id] = "admin_mod_manage"
            await update.message.reply_text(get_text("manage_mods_header", lang), reply_markup=mod_management_menu(lang))

        elif text == get_text("admin_manage_updates", lang):
            user_state[user_id] = "admin_update_manage"
            await update.message.reply_text(get_text("manage_updates_header", lang), reply_markup=update_management_menu(lang))

        elif text == get_text("admin_broadcast", lang):
            user_state[user_id] = "admin_broadcast"
            await update.message.reply_text(get_text("broadcast_prompt", lang), reply_markup=back_btn(lang, "cancel_button"))

    # Broadcast handler
    elif state == "admin_broadcast":
        await update.message.reply_text(get_text("broadcast_sending", lang), reply_markup=admin_menu(lang))
        all_users = users_collection.find({}, {"user_id": 1})
        success_count = 0
        fail_count = 0
        for user in all_users:
            try:
                await context.bot.send_message(chat_id=user["user_id"], text=text, parse_mode='Markdown')
                success_count += 1
                await asyncio.sleep(0.1) # To avoid hitting rate limits
            except Exception:
                fail_count += 1
        await update.message.reply_text(get_text("broadcast_complete", lang, success=success_count, fail=fail_count))
        user_state[user_id] = "admin_panel"

    # Content Management Menus
    elif state == "admin_mod_manage":
        if text == get_text("add_mod_button", lang):
            user_state[user_id] = "admin_add_mod_1_name"
            await update.message.reply_text(get_text("add_step_1_name", lang, item_type="mod"), reply_markup=back_btn(lang, "cancel_button"))
        elif text == get_text("edit_mod_button", lang):
            await start_editing_item(update, context, "mod")
        elif text == get_text("delete_mod_button", lang):
            await start_deleting_item(update, context, "mod")

    elif state == "admin_update_manage":
        if text == get_text("add_update_button", lang):
            user_state[user_id] = "admin_add_update_1_name"
            await update.message.reply_text(get_text("add_step_1_name", lang, item_type="update"), reply_markup=back_btn(lang, "cancel_button"))
        elif text == get_text("edit_update_button", lang):
            await start_editing_item(update, context, "update")
        elif text == get_text("delete_update_button", lang):
            await start_deleting_item(update, context, "update")

    # Add/Edit/Delete Item Logic
    elif state.startswith("admin_add_"):
        await handle_add_steps(update, context)
    elif state.startswith("admin_delete_"):
        await handle_delete_item(update, context)
    elif state.startswith("admin_edit_"):
        await handle_edit_steps(update, context)


async def handle_media(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    lang = get_lang(user_id)
    state = user_state.get(user_id)

    if not state or not state.startswith("admin_add_") and not state.startswith("admin_edit_"):
        return

    if update.message.photo:
        file_id = update.message.photo[-1].file_id
        media_type = "photo"
    elif update.message.video:
        file_id = update.message.video.file_id
        media_type = "video"
    else:
        return

    context.user_data["media_id"] = file_id
    context.user_data["media_type"] = media_type

    if state.startswith("admin_add_"):
        await handle_add_steps(update, context)
    elif state.startswith("admin_edit_"):
        await handle_edit_steps(update, context)


async def handle_add_steps(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    lang = get_lang(user_id)
    state = user_state.get(user_id)
    text = update.message.text

    item_type = "mod" if "mod" in state else "update"
    collection = mods_collection if item_type == "mod" else updates_collection

    # Step 1: Name
    if state.endswith("_1_name"):
        context.user_data['name'] = text
        user_state[user_id] = f"admin_add_{item_type}_2_desc"
        await update.message.reply_text(get_text("add_step_2_desc", lang), reply_markup=back_btn(lang, "cancel_button"))
    
    # Step 2: Description
    elif state.endswith("_2_desc"):
        context.user_data['desc'] = text
        user_state[user_id] = f"admin_add_{item_type}_3_link"
        await update.message.reply_text(get_text("add_step_3_link", lang), reply_markup=back_btn(lang, "cancel_button"))

    # Step 3: Link
    elif state.endswith("_3_link"):
        context.user_data['link'] = text
        if item_type == "mod":
            user_state[user_id] = f"admin_add_{item_type}_4_media"
            await update.message.reply_text(get_text("add_step_4_media", lang), reply_markup=back_btn(lang, "cancel_button"))
        else: # update
            user_state[user_id] = f"admin_add_{item_type}_4_patch"
            await update.message.reply_text(get_text("add_step_4_patch", lang), reply_markup=back_btn(lang, "cancel_button"))

    # Step 4: Patch (for updates) or Media (for mods)
    elif state.endswith("_4_patch"): # Update only
        context.user_data['patch'] = text if text.lower() not in ['none', 'لا يوجد'] else None
        user_state[user_id] = f"admin_add_{item_type}_5_media"
        await update.message.reply_text(get_text("add_step_5_media", lang), reply_markup=back_btn(lang, "cancel_button"))

    # Final Step: Media
    elif state.endswith("_media"):
        if "media_id" not in context.user_data:
            await update.message.reply_text(get_text("input_error_media", lang))
            return
        
        item_data = {
            "name": context.user_data.get("name"),
            "desc": context.user_data.get("desc"),
            "link": context.user_data.get("link"),
            "patch": context.user_data.get("patch"), # Will be None for mods
            "media_type": context.user_data.get("media_type"),
            "media_id": context.user_data.get("media_id")
        }
        result = collection.insert_one(item_data)
        new_id = str(result.inserted_id)

        await update.message.reply_text(get_text("add_success", lang, name=item_data['name'], id=new_id), reply_markup=mod_management_menu(lang) if item_type == "mod" else update_management_menu(lang), parse_mode='Markdown')
        
        user_state.pop(user_id, None)
        context.user_data.clear()


async def start_editing_item(update: Update, context: ContextTypes.DEFAULT_TYPE, item_type: str):
    user_id = update.effective_user.id
    lang = get_lang(user_id)
    collection = mods_collection if item_type == "mod" else updates_collection
    
    all_items = list(collection.find())
    if not all_items:
        await update.message.reply_text(get_text("no_content_yet", lang))
        return

    item_list = "\n".join([f"▫️ `{str(item['_id'])}`. {item['name']}" for item in all_items])
    user_state[user_id] = f"admin_edit_{item_type}_select"
    await update.message.reply_text(get_text("edit_selection", lang, list=item_list), reply_markup=back_btn(lang, "cancel_button"), parse_mode='Markdown')


async def handle_edit_steps(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    lang = get_lang(user_id)
    state = user_state.get(user_id)
    text = update.message.text

    item_type = "mod" if "mod" in state else "update"
    collection = mods_collection if item_type == "mod" else updates_collection

    # Step 1: Select item to edit
    if state.endswith("_select"):
        try:
            item_id = ObjectId(text)
            item = collection.find_one({"_id": item_id})
            if not item:
                await update.message.reply_text(get_text("invalid_id", lang))
                return
            
            context.user_data['edit_item_id'] = str(item_id)
            context.user_data['edit_item_name'] = item['name']
            user_state[user_id] = f"admin_edit_{item_type}_prompt"

            fields = [
                [get_text("edit_field_name", lang), get_text("edit_field_desc", lang)],
                [get_text("edit_field_link", lang)],
                [get_text("edit_field_media", lang)],
                [get_text("edit_field_cancel", lang)]
            ]
            if item_type == "update":
                fields[1].append(get_text("edit_field_patch", lang))

            await update.message.reply_text(get_text("edit_prompt", lang, name=item['name']), reply_markup=ReplyKeyboardMarkup(fields, resize_keyboard=True))
        except Exception:
            await update.message.reply_text(get_text("invalid_id", lang))

    # Step 2: Choose field to edit
    elif state.endswith("_prompt"):
        field_map = {
            get_text("edit_field_name", lang): "name",
            get_text("edit_field_desc", lang): "desc",
            get_text("edit_field_link", lang): "link",
            get_text("edit_field_patch", lang): "patch",
        }
        if text in field_map:
            field_key = field_map[text]
            context.user_data['edit_field'] = field_key
            user_state[user_id] = f"admin_edit_{item_type}_value"
            await update.message.reply_text(get_text("edit_new_value_prompt", lang, field=text), reply_markup=back_btn(lang, "cancel_button"))
        elif text == get_text("edit_field_media", lang):
            user_state[user_id] = f"admin_edit_{item_type}_media"
            await update.message.reply_text(get_text("edit_media_prompt", lang), reply_markup=back_btn(lang, "cancel_button"))
        elif text == get_text("edit_field_cancel", lang):
            user_state[user_id] = f"admin_{item_type}_manage"
            context.user_data.clear()
            await update.message.reply_text(get_text("operation_cancelled", lang), reply_markup=mod_management_menu(lang) if item_type == "mod" else update_management_menu(lang))

    # Step 3: Provide new value (for text fields)
    elif state.endswith("_value"):
        item_id = ObjectId(context.user_data['edit_item_id'])
        field_to_edit = context.user_data['edit_field']
        collection.update_one({"_id": item_id}, {"$set": {field_to_edit: text}})
        await update.message.reply_text(get_text("edit_success", lang), reply_markup=mod_management_menu(lang) if item_type == "mod" else update_management_menu(lang))
        user_state[user_id] = f"admin_{item_type}_manage"
        context.user_data.clear()

    # Step 3: Provide new value (for media)
    elif state.endswith("_media"):
        if "media_id" not in context.user_data:
            await update.message.reply_text(get_text("input_error_media", lang))
            return
        
        item_id = ObjectId(context.user_data['edit_item_id'])
        collection.update_one({"_id": item_id}, {"$set": {
            "media_type": context.user_data['media_type'],
            "media_id": context.user_data['media_id']
        }})
        await update.message.reply_text(get_text("edit_success", lang), reply_markup=mod_management_menu(lang) if item_type == "mod" else update_management_menu(lang))
        user_state[user_id] = f"admin_{item_type}_manage"
        context.user_data.clear()


async def start_deleting_item(update: Update, context: ContextTypes.DEFAULT_TYPE, item_type: str):
    user_id = update.effective_user.id
    lang = get_lang(user_id)
    collection = mods_collection if item_type == "mod" else updates_collection
    
    all_items = list(collection.find())
    if not all_items:
        await update.message.reply_text(get_text("no_content_yet", lang))
        return

    item_list = "\n".join([f"▫️ `{str(item['_id'])}`. {item['name']}" for item in all_items])
    user_state[user_id] = f"admin_delete_{item_type}_select"
    await update.message.reply_text(get_text("delete_selection", lang, list=item_list), reply_markup=back_btn(lang, "cancel_button"), parse_mode='Markdown')


async def handle_delete_item(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    lang = get_lang(user_id)
    state = user_state.get(user_id)
    text = update.message.text

    item_type = "mod" if "mod" in state else "update"
    collection = mods_collection if item_type == "mod" else updates_collection

    try:
        item_id = ObjectId(text)
        item = collection.find_one_and_delete({"_id": item_id})
        if item:
            await update.message.reply_text(get_text("delete_success", lang, name=item['name']), reply_markup=mod_management_menu(lang) if item_type == "mod" else update_management_menu(lang))
        else:
            await update.message.reply_text(get_text("invalid_id", lang))
    except Exception:
        await update.message.reply_text(get_text("invalid_id", lang))
    
    user_state[user_id] = f"admin_{item_type}_manage"


async def show_item_details(update: Update, context: ContextTypes.DEFAULT_TYPE, item_id_str: str, item_type: str):
    user_id = update.effective_user.id
    lang = get_lang(user_id)
    collection = mods_collection if item_type == "mod" else updates_collection
    
    try:
        item_id = ObjectId(item_id_str)
        item = collection.find_one({"_id": item_id})
        if not item:
            await update.message.reply_text(get_text("invalid_id", lang), reply_markup=back_btn(lang))
            return

        caption = get_text("item_details_caption", lang, name=item['name'], desc=item['desc'], link=item['link'])
        if item_type == 'update' and item.get('patch'):
            caption += get_text("patch_button_text", lang, patch=item['patch'])

        media_type = item.get("media_type")
        media_id = item.get("media_id")

        try:
            if media_type == "photo":
                await update.message.reply_photo(photo=media_id, caption=caption, reply_markup=back_btn(lang), parse_mode='Markdown')
            elif media_type == "video":
                await update.message.reply_video(video=media_id, caption=caption, reply_markup=back_btn(lang), parse_mode='Markdown')
            else:
                await update.message.reply_text(caption, reply_markup=back_btn(lang), parse_mode='Markdown', disable_web_page_preview=True)
        except (BadRequest, Exception):
            await update.message.reply_text(get_text("media_error", lang, caption=caption), reply_markup=back_btn(lang), parse_mode='Markdown', disable_web_page_preview=True)

    except Exception:
        await update.message.reply_text(get_text("invalid_id", lang), reply_markup=back_btn(lang))


async def handle_callback_query(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    lang = get_lang(user_id)

    if query.data == "check_subscription":
        if await is_user_subscribed(user_id, context):
            users_collection.update_one({"user_id": user_id}, {"$set": {"subscribed": True}}, upsert=True)
            await query.edit_message_text(get_text("subscription_thanks", lang), parse_mode='Markdown')
            await query.message.reply_text(get_text("main_menu_activated", lang), reply_markup=main_menu(user_id))
        else:
            await query.message.reply_text(get_text("subscription_fail", lang))
    
    elif query.data.startswith("set_lang_"):
        lang_code = query.data.split("_")[-1]
        users_collection.update_one({"user_id": user_id}, {"$set": {"lang": lang_code}}, upsert=True)
        await query.edit_message_text(get_text("language_set", lang_code), parse_mode='Markdown')
        await query.message.reply_text(get_text("main_menu_activated", lang_code), reply_markup=main_menu(user_id))


if __name__ == "__main__":
    # بدء تشغيل Flask في thread منفصل
    keep_al
    application = ApplicationBuilder().token(TOKEN).build()

    # إضافة المعالجات
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CallbackQueryHandler(handle_callback_query))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    application.add_handler(MessaeHandler(filters.PHOTO | filters.VIDEO, handle_media))

    # بدء تشغيل البوت
    print("VoxelForge Bot with MongoDB is starting...")
    application.run_polling()

