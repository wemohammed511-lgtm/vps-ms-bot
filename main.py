import requests
import secrets
import string
import time
import threading
import json
import os
import html
import logging
import random
import re
from datetime import datetime, timedelta
from functools import wraps

# ==================== الإعدادات ====================
BOT_TOKEN = "8602526657:AAHermpSDr4WD_VVn8r11OOebKL_1rlW6IU"
OWNER_ID = 8122328795
OWNER_USERNAME = "M_s_261285"
PANEL_URL = "https://ms--t10383596.replit.app/"
ADMIN_USERNAME = "wemohammed1"
ADMIN_PASSWORD = "bakkar12"

DEFAULT_POINTS_PER_REFERRAL = 2
DEFAULT_POINTS_REQUIRED = 30  # سعر السيرفر 30 نقطة ثابت
POINTS_PER_REFERRAL = DEFAULT_POINTS_PER_REFERRAL
POINTS_REQUIRED = DEFAULT_POINTS_REQUIRED
DATA_FILE = "bot_data.json"

# ==================== إعدادات الميزات الجديدة ====================
WELCOME_BONUS = 3                        # نــقــاط ترحيب للمستخدمين الجدد
DAILY_CHECKIN_POINTS = 2                 # نــقــاط الحضور اليــومي
MAX_SERVERS_PER_USER = 5                 # حد أقصى لعدد الســيــرفــرات
NOTIFICATION_CHANNEL = ""                # قناة الإشعارات (اتركها فارغة لإيقافها)
AUTO_RENEW_ENABLED = True                # تجديد تلقائي للســيــرفــرات قبل انتهائها
REFERRAL_MILESTONES = {                  # مكافآت عند الوصول لعدد إحالات
    5: 10, 10: 25, 20: 60, 50: 150
}
AUTO_REPLIES = {}                        # ردود تلقائية: {كلمة: رد}

PROMO_LOCKED_RATES = False  # مفتوح دائماً
MAX_SERVER_DAYS = 365
DAY_SELECTION_PAGE_SIZE = 15

WELCOME_PHOTO = "https://f.top4top.io/m_3787sr52v1.mp4"  # فيديو الترحيب
SERVER_CREATED_VIDEO = "https://f.top4top.io/m_3787sr52v1.mp4"

CAPTCHA_EMOJIS = ["🇦🇪", "🇮🇶", "🇯🇴", "🇸🇦", "🇶🇦", "🇸🇩", "🇸🇾", "🇹🇳", "🇲🇦", "🇪🇬", "🇧🇭"]

TELEGRAM_STARS_PROVIDER_TOKEN = ""
STAR_PACKAGES = [
    {"stars": 50, "points": 10},
    {"stars": 100, "points": 22},
    {"stars": 250, "points": 55},
    {"stars": 500, "points": 115},
    {"stars": 1000, "points": 240},
]
STAR_INVOICE_PREFIX = "venom_stars"

PROMO_VIDEOS = [
    "https://files.manuscdn.com/user_upload_by_module/session_file/310519663335892754/GfyAbOEojZXntNzY.mp4",
    "https://files.manuscdn.com/user_upload_by_module/session_file/310519663164155365/xDgUpDjOaxevfcCn.mp4",
    "https://files.manuscdn.com/user_upload_by_module/session_file/310519663335892754/soBMHvEgqEiTlvLo.mp4",
    "https://files.manuscdn.com/user_upload_by_module/session_file/310519663335892754/RJASbgsIouLYfpVs.mp4",
    "https://files.manuscdn.com/user_upload_by_module/session_file/310519663335892754/KFjcpUZTvYTTAoUk.mp4"
]

TEAM_LOGO = "# 𝚅𝙿𝚂 Ms"

# ==================== ترجمة ====================
LANGS = ("ar",)

T = {
    "choose_language": {
        "ar": "🌍 اختر اللغة التي تريد استخدامها\nChoose your language",
        "en": "🌍 Choose the language you want to use"
    },
    "language_saved": {
        "ar": "✅ تم حفظ اللغة بنجاح",
        "en": "✅ Language saved successfully"
    },
    "maintenance": {
        "ar": "🔧 البوت في وضع الصيانة حالياً، يرجى الانتظار...",
        "en": "🔧 The bot is currently under maintenance. Please wait..."
    },
    "banned": {
        "ar": "🚫 تم حظر حسابك. تواصل مع الدعم.",
        "en": "🚫 Your account has been banned. Please contact support."
    },
    "no_servers": {
        "ar": "❌ لا تملك أي ســيــرفــرات حالياً.",
        "en": "❌ You don't have any servers right now."
    },
    "support_intro": {
        "ar": "🛎️ خدمة العملاء\n\nأرسل رسالتك الآن وسيتم تحويلها للإدارة.\nيمكنك إرسال نص أو صورة أو فيديو أو ملف.\n\nلإلغاء العملية أرسل /cancel",
        "en": "🛎️ Customer Support\n\nSend your message now and it will be forwarded to the admin.\nYou can send text, photo, video, or file.\n\nSend /cancel to cancel."
    },
    "support_sent": {
        "ar": "✅ تم إرسال رسالتك إلى خدمة العملاء بنجاح.\nسيتم الرد عليك في أقرب وقت.",
        "en": "✅ Your message has been sent to support successfully.\nYou will be replied to as soon as possible."
    },
    "support_cancel": {
        "ar": "❌ تم إلغاء عملية الدعم.",
        "en": "❌ Support session canceled."
    },
    "enter_point_code": {
        "ar": "🎟️ أرسل كود النــقــاط الآن لاسترداده:",
        "en": "🎟️ Send the point code now to redeem it:"
    },
    "code_not_found": {
        "ar": "❌ الكود غير صحيح أو غير موجود.",
        "en": "❌ Invalid or non-existent code."
    },
    "code_expired": {
        "ar": "⚠️ هذا الكود انتهت صلاحيته (وصل للحد الأقصى من الاستخدامات).",
        "en": "⚠️ This code has expired (reached maximum usage)."
    },
    "code_already_used": {
        "ar": "🚫 لقد قمت باستخدام هذا الكود مسبقاً.",
        "en": "🚫 You have already used this code."
    },
    "code_success": {
        "ar": "✅ تم استرداد الكود بنجاح! تمت إضافة {points} نقطة لرصــيــدك.",
        "en": "✅ Code redeemed successfully! {points} points added to your balance."
    },
    "support_reply_prompt": {
        "ar": "💬 أرسل ردك على المستخدم الآن (نص فقط).",
        "en": "💬 Send your reply to the user now (text only)."
    },
    "support_reply_received": {
        "ar": "📩 رد من خدمة العملاء:\n\n{message}",
        "en": "📩 Customer support reply:\n\n{message}"
    },
    "main_menu_title": {
        "ar": "اختر من القائمة ⬇️",
        "en": "Choose from the menu ⬇️"
    },
    "need_subscription": {
        "ar": "🔒 الاشتراك الإجباري مفعل\n\nيجب الاشتراك في القنوات التالية أولاً حتى يعمل البوت.\nبعد الاشتراك اضغط تحقق من الاشتراك.",
        "en": "🔒 Forced subscription is enabled\n\nYou must join the channels below first.\nThen press Check Subscription."
    },
    "captcha_msg": {
        "ar": "🔐 التحقق من الهوية\n\nاضغط على هذا الإيموجي: {emoji}\n\n🔻 اختر من الأزرار أدناه:",
        "en": "🔐 Identity Verification\n\nPress this emoji: {emoji}\n\n🔻 Choose from the buttons below:"
    },
    "captcha_wrong": {
        "ar": "❌ خطأ! حاول مرة أخرى.\n\nاضغط على: {emoji}",
        "en": "❌ Wrong! Try again.\n\nPress: {emoji}"
    },
    "captcha_passed": {
        "ar": "✅ تم التحقق بنجاح!",
        "en": "✅ Verification successful!"
    },
}

BTN = {
    "create_server": {"ar": "🚀 إنــشــاء ســيــرفــر 🚀", "en": "🚀 Create Server"},
    "my_servers": {"ar": "🖥️ ســيــرفــراتــي 🖥️", "en": "🖥️ My Servers"},
    "referral_section": {"ar": "🔗 إحــالــة 🔗", "en": "🔗 Referral"},
    "use_code": {"ar": "🎟️ اســتــخــدام كــود 🎟️", "en": "🎟️ Use Code"},
    "points_ref": {"ar": "⭐ نــقــاطي والإحــالــة", "en": "⭐ My Points & Referral"},
    "buy_stars": {"ar": "💫 شراء نــقــاط بالنجوم", "en": "💫 Buy Points with Stars"},
    "remaining": {"ar": "⏳ المدة المتبقية", "en": "⏳ Remaining Time"},
    "credentials": {"ar": "🔗 بيانات الدخول", "en": "🔗 Login Details"},
    "delete_server": {"ar": "🗑️ حذف ســيــرفــر", "en": "🗑️ Delete Server"},
    "profile": {"ar": "👤 مــلــفــي الــشــخــصــي 👤", "en": "👤 My Profile"},
    "leaderboard": {"ar": "🏆 المتصدرون", "en": "🏆 Leaderboard"},
    "contact_owner": {"ar": "👨‍💻 تواصل مع المالك", "en": "👨‍💻 Contact Owner"},
    "help": {"ar": "❓ مــســاعــدة ❓", "en": "❓ Help"},
    "support": {"ar": "🛎️ خدمة العملاء", "en": "🛎️ Customer Support"},
    "language": {"ar": "اللـغة 🌐", "en": "🌐 Language"},
    "redeem_code": {"ar": "🎟️ استرداد كود", "en": "🎟️ Redeem Code"},
    "buy_points": {"ar": "💫 شراء نــقــاط", "en": "💫 Buy Points"},
    "admin_panel": {"ar": "👑 لوحة الادمن", "en": "👑 Admin Panel"},
    "tutorial": {"ar": "🎬 كيفية استخدام البوت والموقع", "en": "🎬 How to use the Bot & Site"},
    "daily_checkin": {"ar": "📅 الــهــديــة الــيــومــيــة 📅", "en": "📅 Daily Check-in"},
    "extend_server": {"ar": "🔄 تمديد ســيــرفــر", "en": "🔄 Extend Server"},
}

ADMIN_BTNS = [
    "📊 الإحصائيات", "👥 المستخدمين",
    "🖥️ الســيــرفــرات", "🏆 المتصدرون",
    "📢 إذاعة", "🔍 بحث مستخدم",
    "🔧 الصيانة", "📢 اشتراك إجباري",
    "❌ حذف مستخدم", "🗑️ حذف ســيــرفــر",
    "🚫 حظر مستخدم", "✅ فك حظر مستخدم",
    "➕ زيادة نــقــاط", "➖ تخفيض نــقــاط",
    "🎯 نــقــاط الإحــالــة", "💰 سعر السيرفر",
    "🎟️ إنشاء كود", "🎫 إدارة الأكواد",
    "💳 تعديل باقات النجوم", "🔒 قفل/فتح البوت",
    "📎 روابط مخصصة",
    "📈 إحصائيات متقدمة", "📤 تصدير البيانات",
    "⚠️ إنذار مستخدم", "🔔 قناة الإشعارات",
    "🤖 ردود تلقائية", "🔢 حد الســيــرفــرات",
    "🗑️ حذف رسالة",
    "🔙 رجوع للقائمة",
]

DEFAULT_TUTORIAL_VIDEO_URL = "https://files.manuscdn.com/user_upload_by_module/session_file/310519663164155365/rAEUTpkvStjLXhNU.mp4"
TUTORIAL_VIDEO_URL = DEFAULT_TUTORIAL_VIDEO_URL
TUTORIAL_VIDEO_FILE_ID = ""

BOT_DESCRIPTION_AR = (
    "╔══════════════════════════════════╗\n"
    f"║  🔥 {TEAM_LOGO}  ║\n"
    "╚══════════════════════════════════╝\n\n"
    "👋 أهلاً بك في VPS Ms\n\n"
    "🚀 بوت إنشاء ســيــرفــرات VPS مــجــانــية عبر نظام النــقــاط والإحــالــة والنجوم.\n\n"
    "✨ المميزات:\n"
    "• 🖥️ إنشاء ســيــرفــرات VPS بسرعة\n"
    "• 🎁 نــقــاط مــجــانــية عبر الإحــالــة\n"
    "• ⏳ تختار مدة الســيــرفــر بنفسك من 3 إلى 365 يــوم حسب رصــيــدك\n"
    "• 🔐 بيانات دخول آمنة ومشفرة\n"
    "• 🏆 نظام متصدرين تنافسي\n\n"
    "💡 النظام الحالي:\n"
    f"• كل إحــالــة = {DEFAULT_POINTS_PER_REFERRAL} نــقــاط\n"
    f"• كل {DEFAULT_POINTS_REQUIRED} نقطة = شهر  \n"
)

BOT_DESCRIPTION_EN = (
    "╔══════════════════════════════════╗\n"
    f"║  🔥 {TEAM_LOGO}  ║\n"
    "╚══════════════════════════════════╝\n\n"
    "👋 Welcome to VPS Ms\n\n"
    "🚀 Free VPS server bot via points, referrals, and Telegram Stars.\n\n"
    "✨ Features:\n"
    "• 🖥️ Fast VPS creation\n"
    "• 🎁 Free points via referral\n"
    "• ⏳ Choose duration from 3 to 365 days based on your balance\n"
    "• 🔐 Secure login credentials\n"
    "• 🏆 Competitive leaderboard\n\n"
    "💡 Current system:\n"
    f"• Each referral = {DEFAULT_POINTS_PER_REFERRAL} points\n"
    f"• Every {DEFAULT_POINTS_REQUIRED} points = 1 server day\n"
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("bot.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

try:
    import telebot
    from telebot import types
    from telebot.apihelper import ApiTelegramException
except ImportError:
    import subprocess, sys
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pyTelegramBotAPI"])
    import telebot
    from telebot import types
    from telebot.apihelper import ApiTelegramException

bot = telebot.TeleBot(BOT_TOKEN, threaded=True, parse_mode="HTML")

# ==================== متغيرات عامة ====================
registered_users = {}
referral_codes = {}
point_codes = {}
maintenance_mode = False
bot_locked = False
force_subscription_enabled = False
force_sub_channels = []
processed_star_charge_ids = []
support_tickets = []
next_support_ticket_id = 1
custom_link_buttons = []
pending_owner_add_pts = {}
pending_owner_reduce_pts = {}
data_lock = threading.Lock()

# حالة الكابتشا
captcha_passed_users = set()
captcha_pending = {}  # user_id -> correct_emoji

# المستخدمون الذين تم إشعار المالك بدخولهم مرةً واحدة
notified_new_users = set()

# المستخدمون الذين حظروا البوت
blocked_users = set()
total_blocked = 0

# الإحالات التي تم إشعار المالك بها (لمنع التكرار)
notified_referrals = set()

# ==================== أدوات الأمان ====================
def admin_cancel_markup():
    m = types.InlineKeyboardMarkup()
    m.add(types.InlineKeyboardButton("❌ إلغاء", callback_data="admin_cancel"))
    return m

def esc(text):
    if text is None:
        return ""
    return html.escape(str(text), quote=False)

def safe_send(chat_id, text, reply_markup=None, parse_mode="HTML"):
    try:
        return bot.send_message(chat_id, text, reply_markup=reply_markup,
                                parse_mode=parse_mode, disable_web_page_preview=True)
    except ApiTelegramException as e:
        err = str(e).lower()
        if "forbidden" in err or "bots can't" in err or "blocked" in err or "deactivated" in err:
            logger.warning(f"[SKIP] {chat_id}: {e}")
            return None
        if "parse" in err or "entity" in err or "entities" in err:
            try:
                clean = re.sub(r"</?[^>]+>", "", text or "")
                return bot.send_message(chat_id, clean, reply_markup=reply_markup,
                                        parse_mode=None, disable_web_page_preview=True)
            except Exception as e2:
                logger.error(f"[SAFE_SEND fallback] {chat_id}: {e2}")
                return None
        logger.error(f"[SAFE_SEND] {chat_id}: {e}")
        return None
    except Exception as e:
        logger.error(f"[SAFE_SEND ex] {chat_id}: {e}")
        return None

def safe_edit(chat_id, message_id, text, reply_markup=None, parse_mode="HTML"):
    try:
        return bot.edit_message_text(text, chat_id, message_id,
                                     reply_markup=reply_markup,
                                     parse_mode=parse_mode,
                                     disable_web_page_preview=True)
    except Exception as e:
        logger.warning(f"[SAFE_EDIT] {e}")
        try:
            return bot.edit_message_text(text, chat_id, message_id, parse_mode=None)
        except:
            return None

def safe_answer_callback(call_id, text=None, show_alert=False):
    try:
        bot.answer_callback_query(call_id, text=text, show_alert=show_alert)
    except Exception as e:
        logger.debug(f"[ANSWER CB] {e}")

def _download_video_to_memory(video_url, max_size_mb=49):
    try:
        headers = {
            "User-Agent""Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                          "(KHTML, like Gecko) Chrome/120.0 Safari/537.36",
            "Accept""*/*",
        }
        r = requests.get(video_url, headers=headers, stream=True, timeout=60)
        r.raise_for_status()
        max_bytes = max_size_mb * 1024 * 1024
        chunks = bytearray()
        for chunk in r.iter_content(chunk_size=64 * 1024):
            if chunk:
                chunks.extend(chunk)
                if len(chunks) > max_bytes:
                    return None
        return bytes(chunks)
    except Exception as e:
        logger.warning(f"[VIDEO DOWNLOAD] {e}")
        return None

def safe_send_video_with_caption(chat_id, video_url, caption=None, reply_markup=None, parse_mode="HTML"):
    global TUTORIAL_VIDEO_FILE_ID
    is_tutorial = (video_url == TUTORIAL_VIDEO_URL)

    if is_tutorial and TUTORIAL_VIDEO_FILE_ID:
        try:
            return bot.send_video(
                chat_id, TUTORIAL_VIDEO_FILE_ID,
                caption=caption, reply_markup=reply_markup,
                parse_mode=parse_mode, supports_streaming=True
            )
        except Exception as e:
            logger.warning(f"[SAFE_SEND_VIDEO file_id] {chat_id}: {e}")
            TUTORIAL_VIDEO_FILE_ID = ""

    def _try_url(cap, pm):
        return bot.send_video(
            chat_id, video_url,
            caption=cap, reply_markup=reply_markup,
            parse_mode=pm, supports_streaming=True
        )
    try:
        sent = _try_url(caption, parse_mode)
        if is_tutorial and sent and getattr(sent, "video", None):
            try:
                TUTORIAL_VIDEO_FILE_ID = sent.video.file_id
            except Exception:
                pass
        return sent
    except ApiTelegramException as e:
        err = str(e).lower()
        if "parse" in err or "entity" in err or "entities" in err:
            try:
                clean = re.sub(r"</?[^>]+>", "", caption or "")
                sent = bot.send_video(chat_id, video_url, caption=clean,
                                      reply_markup=reply_markup, parse_mode=None,
                                      supports_streaming=True)
                return sent
            except Exception as e2:
                logger.warning(f"[VIDEO fallback parse] {chat_id}: {e2}")
        logger.warning(f"[SAFE_SEND_VIDEO] {chat_id}: {e}")
    except Exception as e:
        logger.warning(f"[SAFE_SEND_VIDEO ex] {chat_id}: {e}")

    data = _download_video_to_memory(video_url)
    if data:
        try:
            sent = bot.send_video(
                chat_id, data,
                caption=caption, reply_markup=reply_markup,
                parse_mode=parse_mode, supports_streaming=True,
                timeout=120
            )
            return sent
        except Exception as e:
            logger.error(f"[SAFE_SEND_VIDEO upload ex] {chat_id}: {e}")

    if caption:
        return safe_send(chat_id, caption, reply_markup=reply_markup, parse_mode=parse_mode)
    return None

def send_random_video_with_text(chat_id, caption=None, reply_markup=None):
    try:
        url = random.choice(PROMO_VIDEOS)
        return safe_send_video_with_caption(chat_id, url, caption=caption, reply_markup=reply_markup)
    except Exception as e:
        logger.warning(f"send_random_video error: {e}")
        if caption:
            return safe_send(chat_id, caption, reply_markup=reply_markup)
        return None

# ==================== لغة المستخدم ====================
def get_user_lang(user_id):
    return "ar"

def set_user_lang(user_id, lang):
    if lang not in LANGS:
        return
    uid = str(user_id)
    if uid in registered_users:
        registered_users[uid]["lang"] = lang

def tr(user_id, key, **kwargs):
    lang = get_user_lang(user_id) or "ar"
    val = T.get(key, {}).get(lang) or T.get(key, {}).get("ar") or key
    try:
        return val.format(**kwargs)
    except Exception:
        return val

def btn(user_id, key):
    lang = get_user_lang(user_id) or "ar"
    return BTN[key][lang]

def btn_all(key):
    return {BTN[key]["ar"], BTN[key]["en"]}

# ==================== البيانات - لا حفظ دائم ====================
def load_data():
    """تحميل البيانات من ملف JSON - بيانات دائمة لا تُحذف أبداً"""
    global registered_users, referral_codes, point_codes, maintenance_mode, bot_locked
    global force_subscription_enabled, force_sub_channels, processed_star_charge_ids
    global POINTS_PER_REFERRAL, POINTS_REQUIRED
    global support_tickets, next_support_ticket_id
    global TUTORIAL_VIDEO_URL, TUTORIAL_VIDEO_FILE_ID
    global notified_new_users, notified_referrals, blocked_users, total_blocked
    global STAR_PACKAGES

    # تعيين قيم افتراضية أولاً
    registered_users = {}
    referral_codes = {}
    point_codes = {}
    maintenance_mode = False
    bot_locked = False
    force_subscription_enabled = False
    force_sub_channels = []
    processed_star_charge_ids = []
    support_tickets = []
    next_support_ticket_id = 1
    custom_link_buttons.clear()
    POINTS_PER_REFERRAL = DEFAULT_POINTS_PER_REFERRAL
    POINTS_REQUIRED = DEFAULT_POINTS_REQUIRED
    TUTORIAL_VIDEO_URL = DEFAULT_TUTORIAL_VIDEO_URL
    TUTORIAL_VIDEO_FILE_ID = ""

    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            registered_users = data.get("registered_users", {})
            referral_codes = data.get("referral_codes", {})
            point_codes = data.get("point_codes", {})
            maintenance_mode = data.get("maintenance_mode", False)
            bot_locked = data.get("bot_locked", False)
            force_subscription_enabled = data.get("force_subscription_enabled", False)
            force_sub_channels = data.get("force_sub_channels", [])
            processed_star_charge_ids = data.get("processed_star_charge_ids", [])
            support_tickets = data.get("support_tickets", [])
            next_support_ticket_id = data.get("next_support_ticket_id", 1)
            POINTS_PER_REFERRAL = data.get("POINTS_PER_REFERRAL", DEFAULT_POINTS_PER_REFERRAL)
            POINTS_REQUIRED = data.get("POINTS_REQUIRED", DEFAULT_POINTS_REQUIRED)
            TUTORIAL_VIDEO_URL = data.get("TUTORIAL_VIDEO_URL", DEFAULT_TUTORIAL_VIDEO_URL)
            TUTORIAL_VIDEO_FILE_ID = data.get("TUTORIAL_VIDEO_FILE_ID", "")
            notified_new_users = set(data.get("notified_new_users", []))
            notified_referrals = set(data.get("notified_referrals", []))
            blocked_users = set(data.get("blocked_users", []))
            total_blocked = data.get("total_blocked", 0)
            saved_pkgs = data.get("STAR_PACKAGES", None)
            if saved_pkgs:
                STAR_PACKAGES = saved_pkgs
            lbs = data.get("custom_link_buttons", [])
            custom_link_buttons.clear()
            custom_link_buttons.extend(lbs)
            logger.info(f"✅ تم تحميل البيانات من {DATA_FILE} ({len(registered_users)} مستخدم)")
        except Exception as e:
            logger.error(f"[LOAD_DATA] خطأ في تحميل البيانات: {e}")
    else:
        logger.info("✅ لا يوجد ملف بيانات - بدء جديد")

def save_data():
    """حفظ البيانات في ملف JSON - بيانات دائمة"""
    global next_support_ticket_id
    try:
        data = {
            "registered_users": registered_users,
            "referral_codes": referral_codes,
            "point_codes": point_codes,
            "maintenance_mode": maintenance_mode,
            "bot_locked": bot_locked,
            "force_subscription_enabled": force_subscription_enabled,
            "force_sub_channels": force_sub_channels,
            "processed_star_charge_ids": processed_star_charge_ids[-500:],
            "support_tickets": support_tickets[-200:],
            "next_support_ticket_id": next_support_ticket_id,
            "POINTS_PER_REFERRAL": POINTS_PER_REFERRAL,
            "POINTS_REQUIRED": POINTS_REQUIRED,
            "TUTORIAL_VIDEO_URL": TUTORIAL_VIDEO_URL,
            "TUTORIAL_VIDEO_FILE_ID": TUTORIAL_VIDEO_FILE_ID,
            "notified_new_users": list(notified_new_users),
            "notified_referrals": list(notified_referrals),
            "blocked_users": list(blocked_users),
            "total_blocked": total_blocked,
            "STAR_PACKAGES": STAR_PACKAGES,
            "custom_link_buttons": custom_link_buttons,
        }
        tmp_file = DATA_FILE + ".tmp"
        with open(tmp_file, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        os.replace(tmp_file, DATA_FILE)
    except Exception as e:
        logger.error(f"[SAVE_DATA] خطأ في حفظ البيانات: {e}")

def auto_save_loop():
    """حفظ تلقائي كل 5 دقائق"""
    while True:
        time.sleep(300)
        with data_lock:
            save_data()

# ==================== أدوات المستخدم ====================
def ensure_user_exists(user_id, username=None, is_bot=False):
    uid = str(user_id)
    if uid not in registered_users:
        code = f"REF{user_id}{secrets.token_hex(3)}"
        registered_users[uid] = {
            "username": username or "",
            "panel_username": "",
            "panel_password": "",
            "expiry": None,
            "created": datetime.now().isoformat(),
            "points": WELCOME_BONUS,
            "referral_code": code,
            "referred_by": None,
            "pending_referral_code": None,
            "total_referrals": 0,
            "servers_created": 0,
            "banned": False,
            "is_bot": bool(is_bot),
            "stars_spent": 0,
            "paid_points": 0,
            "successful_payments": 0,
            "servers": [],
            "lang": None,
            "last_checkin": None,
            "warnings": 0,
            "expiry_notified_1d": [],
            "expiry_notified_3d": [],
        }
        referral_codes[code] = uid
        logger.info(f"مستخدم جديد: {uid} | {username} | بونص ترحيب: {WELCOME_BONUS} نــقــاط")
    else:
        if username and registered_users[uid].get("username") != username:
            registered_users[uid]["username"] = username
        code = registered_users[uid].get("referral_code")
        if code and code not in referral_codes:
            referral_codes[code] = uid
    return registered_users[uid]

def get_user(user_id):
    return registered_users.get(str(user_id))

def generate_profile_token(user_id):
    """توليد توكن مؤقت آمن للملف الشخصي (صلاحيته 24 ساعة)"""
    token = secrets.token_urlsafe(32)
    uid = str(user_id)
    
    if uid not in registered_users:
        return None
    
    registered_users[uid]['profile_token'] = token
    registered_users[uid]['profile_token_expires'] = (datetime.now() + timedelta(hours=24)).isoformat()
    
    with data_lock:
        save_data()
    
    return token

def get_profile_link(user_id, website_url="https://8000-iadzg09xyw4giwm7ggu2v-eb10f283.sg1.manus.computer/MS_unlimited_vps.html"):
    """الحصول على رابط الملف الشخصي مع التوكن"""
    token = generate_profile_token(user_id)
    if not token:
        return None
    
    return f"{website_url}?token={token}&user_id={user_id}"

def get_points(user_id):
    u = get_user(user_id)
    return u.get("points", 0) if u else 0

def add_points(user_id, pts):
    uid = str(user_id)
    if uid in registered_users:
        registered_users[uid]["points"] = registered_users[uid].get("points", 0) + pts
        return True
    return False

def set_points(user_id, pts):
    uid = str(user_id)
    if uid in registered_users:
        registered_users[uid]["points"] = max(0, int(pts))
        return True
    return False

def adjust_points(user_id, delta):
    uid = str(user_id)
    if uid in registered_users:
        current = registered_users[uid].get("points", 0)
        new_val = max(0, current + int(delta))
        registered_users[uid]["points"] = new_val
        return True, new_val
    return False, 0

def get_referral_link(user_id):
    uid = str(user_id)
    user = registered_users.get(uid)
    if not user:
        return None, None
    code = user.get("referral_code")
    if not code:
        code = f"REF{user_id}{secrets.token_hex(3)}"
        user["referral_code"] = code
        referral_codes[code] = uid
    try:
        bot_username = bot.get_me().username
    except Exception:
        bot_username = "your_bot"
    link = f"https://t.me/{bot_username}?start={code}"
    return code, link

def generate_password(length=12, prefix="xct"):
    chars = string.ascii_letters + string.digits
    rand = ''.join(secrets.choice(chars) for _ in range(max(1, length - len(prefix))))
    return prefix + rand

def format_remaining_time(expiry_str):
    if not expiry_str:
        return None, None
    try:
        expiry = datetime.fromisoformat(expiry_str)
        now = datetime.now()
        if now > expiry:
            return None, expiry
        remaining = expiry - now
        total = int(remaining.total_seconds())
        days = total // 86400
        rem = total % 86400
        hours = rem // 3600
        minutes = (rem % 3600) // 60
        return (days, hours, minutes), expiry
    except:
        return None, None

def get_max_days_for_points(points):
    """إذا كان لديك 30 نقطة أو أكثر، يمكنك الحصول على سيرفر 30 يوم"""
    try:
        points = int(points)
    except Exception:
        points = 0
    if POINTS_REQUIRED <= 0:
        return 0
    if points >= POINTS_REQUIRED:
        return 30  # السيرفر دائماً 30 يوم
    return 0

def calculate_points_for_days(days):
    """تكلفة ثابتة: 30 نقطة للسيرفر بغض النظر عن المدة"""
    return int(POINTS_REQUIRED)

def calculate_server_days_and_cost(points):
    """يُرجع أقصى أيام متاحة والتكلفة"""
    days = get_max_days_for_points(points)
    return days, int(POINTS_REQUIRED)

def format_days_label(days):
    return f"{int(days)} يــوم"

def get_star_packages():
    out = []
    for p in STAR_PACKAGES:
        s = int(p["stars"]); pts = int(p["points"])
        d = pts // POINTS_REQUIRED if POINTS_REQUIRED > 0 else 0
        out.append((s, pts, format_days_label(d)))
    return out

def build_stars_shop_markup():
    m = types.InlineKeyboardMarkup(row_width=2)
    for p in STAR_PACKAGES:
        s = int(p["stars"]); pts = int(p["points"])
        m.add(types.InlineKeyboardButton(f"{s}⭐ = {pts} نقطة", callback_data=f"buy_stars_{s}"))
    return m

def get_user_servers(user_id):
    user = get_user(user_id)
    if not user:
        return []
    return user.get("servers", [])

def count_active_servers(user_id):
    count = 0
    for s in get_user_servers(user_id):
        rem, _ = format_remaining_time(s.get("expiry"))
        if rem is not None:
            count += 1
    return count

def get_active_servers(user_id):
    result = []
    for idx, s in enumerate(get_user_servers(user_id)):
        rem, expiry = format_remaining_time(s.get("expiry"))
        if rem is not None:
            result.append((idx, s, rem, expiry))
    return result

def add_server_to_user(user_id, panel_username, panel_password, expiry_dt, days):
    uid = str(user_id)
    if uid not in registered_users:
        return False
    registered_users[uid]["servers"].append({
        "panel_username": panel_username,
        "panel_password": panel_password,
        "expiry": expiry_dt.isoformat(),
        "created_at": datetime.now().isoformat(),
        "days": days
    })
    registered_users[uid]["panel_username"] = panel_username
    registered_users[uid]["panel_password"] = panel_password
    registered_users[uid]["expiry"] = expiry_dt.isoformat()
    registered_users[uid]["servers_created"] = registered_users[uid].get("servers_created", 0) + 1
    return True

def delete_server_by_index(user_id, index):
    uid = str(user_id)
    if uid not in registered_users:
        return False, "المستخدم غير موجود"
    servers = registered_users[uid].get("servers", [])
    if index < 0 or index >= len(servers):
        return False, "الســيــرفــر غير موجود"
    server = servers[index]
    panel_username = server.get("panel_username", "")
    try:
        if panel_username:
            delete_user_on_panel(panel_username)
    except Exception as _e:
        logger.warning(f"[DEL PANEL] {panel_username}: {_e}")
    removed = servers.pop(index)
    if servers:
        last = servers[-1]
        registered_users[uid]["panel_username"] = last.get("panel_username", "")
        registered_users[uid]["panel_password"] = last.get("panel_password", "")
        registered_users[uid]["expiry"] = last.get("expiry")
    else:
        registered_users[uid]["panel_username"] = ""
        registered_users[uid]["panel_password"] = ""
        registered_users[uid]["expiry"] = None
    with data_lock:
        save_data()
    return True, f"تم حذف: {removed.get('panel_username', '—')}"

# ==================== الكابتشا ====================
def send_captcha(chat_id, user_id):
    correct = random.choice(CAPTCHA_EMOJIS)
    captcha_pending[user_id] = correct
    wrong_choices = [e for e in CAPTCHA_EMOJIS if e != correct]
    choices = random.sample(wrong_choices, min(4, len(wrong_choices)))
    choices.append(correct)
    random.shuffle(choices)

    markup = types.InlineKeyboardMarkup(row_width=3)
    buttons = []
    for emoji in choices:
        cb = f"captcha_{user_id}_{emoji}"
        btn_obj = types.InlineKeyboardButton(emoji, callback_data=cb)
        buttons.append(btn_obj)
    markup.add(*buttons)

    safe_send(
        chat_id,
        f"🔐 <b>التحقق من الهوية</b>\n\n"
        f"اضغط على هذا الإيموجي: <b>{correct}</b>\n\n"
        "🔻 اختر من الأزرار أدناه",
        reply_markup=markup
    )

# ==================== الاشتراك الإجباري ====================
def normalize_channel_ref(text):
    text = text.strip()
    # يقبل فقط صيغة @username
    if not text.startswith("@"):
        if text.startswith("https://t.me/") or text.startswith("http://t.me/") or text.startswith("t.me/"):
            text = "@" + text.split("/")[-1]
        else:
            text = f"@{text}"
    return text

def is_user_subscribed(user_id):
    if user_id == OWNER_ID:
        return True
    if not force_subscription_enabled or not force_sub_channels:
        return True
    for channel in force_sub_channels:
        try:
            member = bot.get_chat_member(channel, user_id)
            if member.status not in ("creator", "administrator", "member"):
                return False
        except Exception as e:
            logger.warning(f"sub check {channel}: {e}")
            return False
    return True

def build_force_sub_markup():
    markup = types.InlineKeyboardMarkup(row_width=1)
    for ch in force_sub_channels:
        if ch.startswith("@"):
            url = f"https://t.me/{ch[1:]}"
            markup.add(types.InlineKeyboardButton(f"📢 الاشتراك في {ch}", url=url))
        else:
            markup.add(types.InlineKeyboardButton(f"📢 القناة {ch}", callback_data="noop_sub"))
    markup.add(types.InlineKeyboardButton("✅ تحقق من الاشتراك", callback_data="check_subscription"))
    return markup

def require_subscription_message(chat_id, user_id=None):
    if not force_subscription_enabled or not force_sub_channels:
        return
    text = tr(user_id or 0, "need_subscription") if user_id else T["need_subscription"]["ar"]
    safe_send(chat_id, text, reply_markup=build_force_sub_markup())

def build_login_button():
    markup = types.InlineKeyboardMarkup(row_width=1)
    markup.add(types.InlineKeyboardButton("🌐 فتح لوحة التحكم", url=f"{PANEL_URL}/login"))
    return markup

# ==================== لوحة التحكم الخارجية ====================
def login_to_panel():
    session = requests.Session()
    try:
        r = session.post(f"{PANEL_URL}/login",
                         data={"username": ADMIN_USERNAME, "password": ADMIN_PASSWORD},
                         allow_redirects=True, timeout=15)
        if r.status_code == 200:
            return session
    except Exception as e:
        logger.error(f"[PANEL LOGIN] {e}")
    return None

def create_user_on_panel(username, password, days=1):
    session = login_to_panel()
    if not session:
        return False, "فشل الاتصال بالخادم"
    try:
        days = int(days)
    except Exception:
        return False, "عدد الأيام غير صالح"
    if days < 1 or days > MAX_SERVER_DAYS:
        return False, f"عدد الأيام يتجاوز الحد المسموح ({MAX_SERVER_DAYS})"
    try:
        expiry_date = (datetime.utcnow() + timedelta(days=days)).date().strftime("%Y-%m-%d")
        r = session.post(
            f"{PANEL_URL}/api/users/add",
            json={
                "username": username,
                "password": password,
                "max_sessions": 999,
                "expiry": expiry_date
            },
            timeout=20
        )
        resp_text = (r.text or "").strip()
        if r.status_code == 200:
            try:
                data = r.json()
            except Exception:
                data = {}
            if data.get("success"):
                return True, "تم"
            err_msg = data.get("error") or data.get("message") or resp_text or "خطأ غير معروف"
            # اكتشاف خطأ الاسم المكرر
            if "already exists" in err_msg.lower() or "username" in err_msg.lower():
                return False, "USERNAME_EXISTS"
            return False, err_msg
        try:
            data = r.json()
            msg = data.get("error") or data.get("message") or f"HTTP {r.status_code}"
        except Exception:
            msg = resp_text or f"HTTP {r.status_code}"
        return False, msg
    except Exception as e:
        logger.error(f"[PANEL ADD] {e}")
        return False, str(e)

def delete_user_on_panel(username):
    session = login_to_panel()
    if not session:
        return False
    try:
        r = session.post(f"{PANEL_URL}/api/users/delete",
                         json={"username": username}, timeout=15)
        if r.status_code == 200:
            try:
                return r.json().get("success", False)
            except:
                return False
        return False
    except Exception as e:
        logger.error(f"[PANEL DELETE] {e}")
        return False

# ==================== ديكورات ====================
def owner_only(func):
    @wraps(func)
    def wrapper(message, *args, **kwargs):
        if message.from_user.id != OWNER_ID:
            safe_send(message.chat.id, "❌ هذا الأمر للمالك فقط.")
            return
        return func(message, *args, **kwargs)
    return wrapper

def maintenance_check(func):
    @wraps(func)
    def wrapper(message, *args, **kwargs):
        if message.from_user.id != OWNER_ID:
            if bot_locked:
                safe_send(message.chat.id, "🔒 البوت مغلق حالياً من قِبل المالك. حاول لاحقاً.")
                return
            if maintenance_mode:
                safe_send(message.chat.id, tr(message.from_user.id, "maintenance"))
                return
        return func(message, *args, **kwargs)
    return wrapper

def banned_check(func):
    @wraps(func)
    def wrapper(message, *args, **kwargs):
        uid = str(message.from_user.id)
        if uid in registered_users and registered_users[uid].get("banned"):
            safe_send(message.chat.id, tr(message.from_user.id, "banned"))
            return
        return func(message, *args, **kwargs)
    return wrapper

def subscription_check(func):
    @wraps(func)
    def wrapper(message, *args, **kwargs):
        if message.from_user.id != OWNER_ID and not is_user_subscribed(message.from_user.id):
            require_subscription_message(message.chat.id, message.from_user.id)
            return
        return func(message, *args, **kwargs)
    return wrapper

def language_check(func):
    @wraps(func)
    def wrapper(message, *args, **kwargs):
        ensure_user_exists(message.from_user.id, message.from_user.username or message.from_user.first_name or str(message.from_user.id))
        return func(message, *args, **kwargs)
    return wrapper

# ==================== اختيار اللغة ====================
def build_language_selector():
    markup = types.InlineKeyboardMarkup(row_width=1)
    markup.add(
        types.InlineKeyboardButton("🇸🇦 العربية", callback_data="setlang_ar")
    )
    return markup

def send_language_selector(chat_id):
    safe_send(chat_id, T["choose_language"]["ar"], reply_markup=build_language_selector())

# ==================== /cancel ====================
@bot.message_handler(commands=["cancel"])
def cancel_command(message):
    bot.clear_step_handler_by_chat_id(message.chat.id)
    safe_send(message.chat.id, "❌ تم إلغاء العملية الحالية.")

# ==================== /start ====================
@bot.message_handler(commands=["start"])
@maintenance_check
@banned_check
def start_command(message):
    chat_id = message.chat.id
    user_id = message.from_user.id
    username = message.from_user.username or message.from_user.first_name or str(user_id)
    is_bot_flag = bool(getattr(message.from_user, "is_bot", False))
    if is_bot_flag:
        return

    if user_id == OWNER_ID:
        ensure_user_exists(user_id, username)
        _show_welcome_and_menu(message)
        return

    args = message.text.split()
    ensure_user_exists(user_id, username, is_bot=is_bot_flag)
    if len(args) > 1:
        store_pending_referral(user_id, args[1])

    # الكابتشا أولاً: الإحــالــة تُحفظ مؤقتاً ولا تُحتسب إلا بعد الكابتشا والاشتراك الإجباري
    if user_id not in captcha_passed_users:
        send_captcha(chat_id, user_id)
        return

    finalize_pending_referral(user_id, message.from_user)
    user_data = registered_users.get(str(user_id), {})
    if user_data.get("banned"):
        safe_send(chat_id, tr(user_id, "banned"))
        return

    if not is_user_subscribed(user_id):
        require_subscription_message(chat_id, user_id)
        return

    finalize_pending_referral(user_id, message.from_user)

    if not get_user_lang(user_id):
        send_language_selector(chat_id)
        return

    _show_welcome_and_menu(message)

def _show_welcome_and_menu(message):
    chat_id = message.chat.id
    user_id = message.from_user.id
    first_name = esc(message.from_user.first_name or message.from_user.username or str(user_id))
    lang = get_user_lang(user_id) or "ar"

    _pw = get_points(user_id)
    _cost30 = calculate_points_for_days(30)
    _aw = count_active_servers(user_id)
    _sw = ("✅ يمكنك إنشاء ســيــرفــر 30 يــوم" if _pw >= _cost30 else f"❌ تحتاج {max(0, _cost30 - _pw)} نقطة إضافية")

    if lang == "ar":
        caption = (
            # تشويش على اسم البوت
            f"<tg-spoiler>🔥 أهلاً بك في VPS MS 🔥</tg-spoiler>\n\n"
            # اقتباس الترحيب
            f"<blockquote>👋 مرحباً {first_name}!\n"
            f"⭐ نــقــاطك: {_pw} | 🖥️ ســيــرفــراتك: {_aw}\n"
            f"{_sw}</blockquote>\n\n"
            # اقتباس المميزات
            "<blockquote>✨ المميزات:\n"
            "• 🖥️ إنشاء ســيــرفــرات VPS بسرعة\n"
            "• 🎁 نــقــاط مــجــانــية عبر الإحــالــة\n"
            "• ⏳ تختار مدة الســيــرفــر بنفسك\n"
            "• 🔐 بيانات دخول آمنة ومشفرة\n"
            "• 🏆 نظام متصدرين تنافسي</blockquote>\n\n"
            # اقتباس النظام
            "<blockquote>💡 النظام الحالي:\n"
            f"• كل إحــالــة = {POINTS_PER_REFERRAL} نــقــاط\n"
            f"• كل {POINTS_REQUIRED} نقطة = شهر كامل</blockquote>"
        )
    else:
        caption = (
            f"<tg-spoiler>🔥 Welcome to VPS MS 🔥</tg-spoiler>\n\n"
            f"<blockquote>👋 Hello {first_name}!\n"
            f"⭐ Points: {_pw} | 🖥️ Servers: {_aw}\n"
            f"{_sw}</blockquote>\n\n"
            "<blockquote>✨ Features:\n"
            "• 🖥️ Fast VPS creation\n"
            "• 🎁 Free points via referral\n"
            "• ⏳ Choose your server duration\n"
            "• 🔐 Secure credentials\n"
            "• 🏆 Leaderboard</blockquote>\n\n"
            "<blockquote>💡 System:\n"
            f"• Per referral = {POINTS_PER_REFERRAL} pts\n"
            f"• {POINTS_REQUIRED} pts = 1 month</blockquote>"
        )

    _mk = types.ReplyKeyboardMarkup(resize_keyboard=True)
    _mk.row(types.KeyboardButton(BTN["create_server"]["ar"]))
    _mk.row(types.KeyboardButton(BTN["referral_section"]["ar"]), types.KeyboardButton(BTN["use_code"]["ar"]))
    _mk.row(types.KeyboardButton(BTN["my_servers"]["ar"]))
    _mk.row(types.KeyboardButton(BTN["profile"]["ar"]), types.KeyboardButton(BTN["buy_points"]["ar"]))
    _mk.row(types.KeyboardButton(BTN["help"]["ar"]))
    if user_id == OWNER_ID:
        _mk.row(types.KeyboardButton(BTN["admin_panel"]["ar"]))

    # إرسال فيديو بدلاً من صورة
    try:
        bot.send_video(chat_id, WELCOME_PHOTO, caption=caption, parse_mode="HTML",
                       reply_markup=_mk, supports_streaming=True)
    except Exception as e:
        logger.warning(f"[WELCOME VIDEO] {e}")
        try:
            # محاولة إرسال كرابط مباشر
            safe_send_video_with_caption(chat_id, WELCOME_PHOTO, caption=caption, reply_markup=_mk)
        except Exception as e2:
            logger.warning(f"[WELCOME VIDEO fallback] {e2}")
            safe_send(chat_id, caption, reply_markup=_mk)

def store_pending_referral(user_id, referral_code):
    """حفظ كود الإحــالــة مؤقتاً إلى أن يجتاز المستخدم الكابتشا والاشتراك الإجباري."""
    uid = str(user_id)
    user_data = registered_users.get(uid)
    if not user_data or user_data.get("referred_by") or not referral_code:
        return False
    if referral_code not in referral_codes:
        return False
    referrer_id = referral_codes.get(referral_code)
    if referrer_id == uid or user_data.get("is_bot"):
        return False
    user_data["pending_referral_code"] = referral_code
    with data_lock:
        save_data()
    return True

def finalize_pending_referral(user_id, from_user):
    """احتساب الإحــالــة بعد نجاح الكابتشا والاشتراك الإجباري فقط."""
    uid = str(user_id)
    user_data = registered_users.get(uid)
    if not user_data or user_data.get("referred_by"):
        return False
    if user_id != OWNER_ID and not is_user_subscribed(user_id):
        return False
    referral_code = user_data.get("pending_referral_code")
    if not referral_code:
        return False
    processed = process_referral(user_id, referral_code, from_user)
    if uid in registered_users:
        registered_users[uid]["pending_referral_code"] = None
        with data_lock:
            save_data()
    return processed

def process_referral(new_user_id, referral_code, from_user):
    uid = str(new_user_id)
    user_data = registered_users.get(uid, {})
    if user_data.get("referred_by"):
        return False
    if referral_code not in referral_codes:
        return False
    referrer_id = referral_codes[referral_code]
    if referrer_id == uid:
        return False
    if user_data.get("is_bot"):
        return False

    add_points(referrer_id, POINTS_PER_REFERRAL)
    if referrer_id in registered_users:
        registered_users[referrer_id]["total_referrals"] = registered_users[referrer_id].get("total_referrals", 0) + 1
    registered_users[uid]["referred_by"] = referrer_id
    registered_users[uid]["pending_referral_code"] = None
    logger.info(f"إحــالــة ناجحة: {referrer_id} ← {uid}")

    # مكافآت الإحالات المتتالية (Milestones)
    try:
        ref_count = registered_users.get(referrer_id, {}).get("total_referrals", 0)
        if ref_count in REFERRAL_MILESTONES:
            bonus = REFERRAL_MILESTONES[ref_count]
            add_points(referrer_id, bonus)
            safe_send(int(referrer_id),
                f"🏆 مبروك! وصلت لـ {ref_count} إحــالــة!\n\n"
                f"🎁 مكافأة إضافية: +{bonus} نقطة\n"
                f"💰 رصــيــدك الآن: {get_points(referrer_id)} نقطة")
    except Exception as e:
        logger.warning(f"فشل إرسال مكافأة الإحــالــة: {e}")

    # إشعار المُحيل
    try:
        ref_data = registered_users.get(referrer_id, {})
        if ref_data.get("is_bot"):
            return True
        new_pts = get_points(referrer_id)
        days, cost = calculate_server_days_and_cost(new_pts)
        if days > 0:
            ready_line = f"✅ يمكنك الآن إنشاء ســيــرفــر لمدة {days} يــوم!"
        else:
            ready_line = f"🎯 تحتاج {POINTS_REQUIRED - new_pts} نقطة إضافية"
        new_user_name = esc(from_user.first_name or from_user.username or str(new_user_id))
        text = (
            "🎉 إحــالــة ناجحة!\n\n"
            f"👤 المستخدم: {new_user_name}\n"
            f"⭐ تمت إضافة {POINTS_PER_REFERRAL} نقطة\n"
            f"💰 رصــيــدك الآن: {new_pts} نقطة\n"
            f"{ready_line}"
        )
        safe_send(int(referrer_id), text)
    except Exception as e:
        logger.warning(f"فشل إشعار المُحيل {referrer_id}: {e}")

    # إشعار المالك (مرة واحدة فقط لكل مستخدم مُحال)
    referral_key = f"{referrer_id}_{uid}"
    if referral_key not in notified_referrals:
        notified_referrals.add(referral_key)
        try:
            new_user_name = esc(from_user.first_name or "—")
            new_user_username = f"@{esc(from_user.username)}" if from_user.username else "—"
            ref_data = registered_users.get(referrer_id, {})
            referrer_name = esc(ref_data.get("username") or "—")
            referrer_username_raw = ref_data.get("username", "")
            referrer_youser = f"@{esc(referrer_username_raw)}" if referrer_username_raw and not referrer_username_raw.startswith("@") else esc(referrer_username_raw) or "—"
            referrer_total = ref_data.get("total_referrals", 0)
            safe_send(OWNER_ID,
                "🔗 دخول عبر دعوة!\n\n"
                "👤 المستخدم الجديد:\n"
                f"• الاسم: {new_user_name}\n"
                f"• اليوزر: {new_user_username}\n"
                f"• الآيدي: <code>{new_user_id}</code>\n\n"
                "📨 دُعي بواسطة:\n"
                f"• الاسم: {referrer_name}\n"
                f"• اليوزر: {referrer_youser}\n"
                f"• الآيدي: <code>{referrer_id}</code>\n"
                f"• إجمالي دعواته: {referrer_total}"
            )
            with data_lock:
                save_data()
        except Exception as e:
            logger.warning(f"فشل إشعار المالك بالإحــالــة: {e}")

    with data_lock:
        save_data()
    return True

def notify_new_user_to_owner(from_user):
    """إشعار المالك بمستخدم جديد — يُستدعى مرةً واحدة فقط عند دخوله الفعلي"""
    uid = str(from_user.id)
    if from_user.id in notified_new_users or from_user.id == OWNER_ID:
        return
    notified_new_users.add(from_user.id)
    try:
        first_name = esc(from_user.first_name or "—")
        username_raw = from_user.username
        youser = f"@{esc(username_raw)}" if username_raw else "—"
        total_users = len(registered_users)
        lang_val = get_user_lang(from_user.id) or "ar"
        safe_send(OWNER_ID,
            "👾 شخص جديد دخل البوت\n\n"
            "👤 معلومات العضو الجديد:\n"
            f"• اسم المستخدم: {first_name}\n"
            f"• اليوزر: {youser}\n"
            f"• الآيدي: <code>{uid}</code>\n"
            f"• 🌐 اللغة: {lang_val}\n\n"
            f"📊 إجمالي المستخدمين: {total_users}"
        )
        with data_lock:
            save_data()
    except Exception as _e:
        logger.warning(f"فشل إشعار المالك بمستخدم جديد: {_e}")

def show_main_menu(message):
    user_id = message.from_user.id
    lang = get_user_lang(user_id) or "ar"
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)

    if lang == "ar":
        markup.row(types.KeyboardButton(BTN["create_server"]["ar"]))
        markup.row(
            types.KeyboardButton(BTN["referral_section"]["ar"]),
            types.KeyboardButton(BTN["use_code"]["ar"])
        )
        markup.row(types.KeyboardButton(BTN["my_servers"]["ar"]))
        markup.row(
            types.KeyboardButton(BTN["profile"]["ar"]),
            types.KeyboardButton(BTN["buy_points"]["ar"])
        )
        markup.row(
            types.KeyboardButton(BTN["language"]["ar"]),
            types.KeyboardButton(BTN["help"]["ar"])
        )
        if user_id == OWNER_ID:
            markup.row(types.KeyboardButton(BTN["admin_panel"]["ar"]))
    else:
        markup.row(types.KeyboardButton(BTN["create_server"]["en"]))
        markup.row(
            types.KeyboardButton(BTN["referral_section"]["en"]),
            types.KeyboardButton(BTN["use_code"]["en"])
        )
        markup.row(types.KeyboardButton(BTN["my_servers"]["en"]))
        markup.row(
            types.KeyboardButton(BTN["profile"]["en"]),
            types.KeyboardButton(BTN["buy_points"]["en"])
        )
        markup.row(
            types.KeyboardButton(BTN["language"]["en"]),
            types.KeyboardButton(BTN["help"]["en"])
        )
        if user_id == OWNER_ID:
            markup.row(types.KeyboardButton(BTN["admin_panel"]["en"]))

    points = get_points(user_id)
    max_days = get_max_days_for_points(points)
    if lang == "en":
        status = (f"✅ You can create 1-{max_days} day server"
                  if max_days > 0 else
                  f"❌ Need {max(0, POINTS_REQUIRED - points)} more points")
        text = (
            "╔══════════════════════════╗\n"
            f"║   🔥 {TEAM_LOGO}   ║\n"
            "╚══════════════════════════╝\n\n"
            f"⭐ Points: {points}\n"
            f"📈 Per referral: {POINTS_PER_REFERRAL}\n"
            f"🎯 {POINTS_REQUIRED} points = 1 day\n"
            f"🖥️ Active servers: {count_active_servers(user_id)}\n"
            f"{status}\n\n"
            f"{T['main_menu_title']['en']}"
        )
    else:
        status = (f"✅ يمكنك اختيار مدة من 3 إلى {max_days} يــوم"
                  if max_days > 0 else
                  f"❌ تحتاج {max(0, POINTS_REQUIRED - points)} نقطة إضافية")
        text = (
            "╔══════════════════════════╗\n"
            f"║   🔥 {TEAM_LOGO}   ║\n"
            "╚══════════════════════════╝\n\n"
            f"⭐ نــقــاطك: {points}\n"
            f"📈 كل إحــالــة = {POINTS_PER_REFERRAL} نقطة\n"
            f"🎯 كل {POINTS_REQUIRED} نقطة = يــوم واحد\n"
            f"🖥️ ســيــرفــراتك النشطة: {count_active_servers(user_id)}\n"
            f"{status}\n\n"
            f"{T['main_menu_title']['ar']}"
        )
    safe_send(message.chat.id, text, reply_markup=markup)

    if custom_link_buttons:
        link_markup = types.InlineKeyboardMarkup(row_width=1)
        for btn_item in custom_link_buttons:
            try:
                link_markup.add(types.InlineKeyboardButton(btn_item["text"], url=btn_item["url"]))
            except Exception:
                pass
        safe_send(message.chat.id, "🔗 روابط مفيدة", reply_markup=link_markup)

# ==================== زر اللغة ====================
@bot.message_handler(func=lambda m: m.text in btn_all("language"))
def language_button(message):
    safe_send(message.chat.id, T["choose_language"]["ar"], reply_markup=build_language_selector())

# ==================== زر الإحــالــة / النــقــاط ====================
@bot.message_handler(func=lambda m: m.text in btn_all("referral_section"))
@maintenance_check
@banned_check
@subscription_check
@language_check
def show_referral_section(message):
    chat_id = message.chat.id
    user_id = message.from_user.id
    uid = str(user_id)
    ensure_user_exists(user_id, message.from_user.username or str(user_id))
    user_data = registered_users[uid]

    points = user_data.get("points", 0)
    total_ref = user_data.get("total_referrals", 0)
    remaining = max(0, POINTS_REQUIRED - points)
    needed_ref = -(-remaining // POINTS_PER_REFERRAL) if remaining > 0 and POINTS_PER_REFERRAL > 0 else 0
    max_days = get_max_days_for_points(points)

    code, referral_link = get_referral_link(user_id)

    markup = types.InlineKeyboardMarkup(row_width=1)
    markup.add(
        types.InlineKeyboardButton("⭐ نــقــاطي والإحــالــة", callback_data="show_my_points"),
        types.InlineKeyboardButton("💫 شراء نــقــاط بالنجوم", callback_data="open_stars_shop"),
        types.InlineKeyboardButton("📤 مشاركة رابط الإحــالــة",
            url=f"https://t.me/share/url?url={referral_link}&text=🔥 احصل على VPS مــجــانــي!")
    )

    if max_days > 0:
        status_line = f"✅ يمكنك إنشاء ســيــرفــر من 3 إلى {max_days} يــوم"
    else:
        status_line = f"❌ تحتاج {remaining} نقطة (~{needed_ref} إحــالــة)"

    text_msg = (
        "⭐ قسم النــقــاط والإحــالــة\n\n"
        f"💰 رصــيــدك: {points} نقطة\n"
        f"👥 إجمالي إحالاتك: {total_ref}\n"
        f"🎯 كل {POINTS_REQUIRED} نقطة = يــوم واحد\n"
        f"🗓️ أقصى مدة متاحة لك: {max_days} يــوم\n"
        f"{status_line}\n\n"
        "🔗 رابط إحالتك:\n"
        f"<code>{esc(referral_link)}</code>\n\n"
        f"📋 كود الإحــالــة: <code>{esc(code)}</code>\n\n"
        f"💡 كل شخص = {POINTS_PER_REFERRAL} نــقــاط لك!\n\n"
        "⬇️ اختر من الأزرار"
    )
    safe_send(chat_id, text_msg, reply_markup=markup)

# ==================== زر ســيــرفــراتي (قسم) ====================
@bot.message_handler(func=lambda m: m.text in btn_all("my_servers"))
@maintenance_check
@banned_check
@subscription_check
@language_check
def show_servers_section(message):
    user_id = message.from_user.id
    ensure_user_exists(user_id)
    markup = types.InlineKeyboardMarkup(row_width=1)
    markup.add(
        types.InlineKeyboardButton("🖥️ عرض ســيــرفــراتي", callback_data="show_my_servers_cb"),
        types.InlineKeyboardButton("🔄 تمديد ســيــرفــر", callback_data="extend_server_cb"),
        types.InlineKeyboardButton("⏳ المدة المتبقية", callback_data="show_remaining_cb"),
        types.InlineKeyboardButton("🗑️ حذف ســيــرفــر", callback_data="show_delete_cb")
    )
    active = count_active_servers(user_id)
    total = len(get_user_servers(user_id))
    safe_send(message.chat.id,
        f"🖥️ قسم الســيــرفــرات\n\n"
        f"🟢 الســيــرفــرات النشطة: {active}\n"
        f"📦 إجمالي الســيــرفــرات: {total}\n\n"
        "اختر من الأزرار أدناه",
        reply_markup=markup)

# ==================== استخدام كود ====================
@bot.message_handler(func=lambda m: m.text in btn_all("use_code"))
@maintenance_check
@banned_check
@subscription_check
@language_check
def use_code_button(message):
    lang = get_user_lang(message.from_user.id) or "ar"
    text = T["enter_point_code"][lang] + "\n❌ للإلغاء أرسل /cancel"
    msg = safe_send(message.chat.id, text, reply_markup=types.ForceReply(selective=True))
    if msg:
        bot.register_next_step_handler(msg, process_redeem_code)

# ==================== إنشاء ســيــرفــر ====================
@bot.message_handler(func=lambda m: m.text in btn_all("create_server"))
@maintenance_check
@banned_check
@subscription_check
@language_check
def request_server_days(message):
    chat_id = message.chat.id
    user_id = message.from_user.id
    ensure_user_exists(user_id, message.from_user.username or str(user_id))

    points = get_points(user_id)
    max_days = get_max_days_for_points(points)

    # التحقق من الحد الأقصى للســيــرفــرات
    active_count = count_active_servers(user_id)
    if active_count >= MAX_SERVERS_PER_USER:
        markup_max = types.InlineKeyboardMarkup()
        markup_max.add(types.InlineKeyboardButton("🖥️ عرض ســيــرفــراتي", callback_data="show_my_servers_cb"))
        safe_send(chat_id,
            f"⚠️ وصلت للحد الأقصى للســيــرفــرات!\n\n"
            f"🔢 الحد الأقصى: {MAX_SERVERS_PER_USER} ســيــرفــرات\n"
            f"🟢 ســيــرفــراتك النشطة: {active_count}\n\n"
            "احذف ســيــرفــراً قديماً لإنشاء ســيــرفــر جديد.",
            reply_markup=markup_max)
        return

    if max_days <= 0:
        remaining = max(0, POINTS_REQUIRED - points)
        needed_ref = -(-remaining // POINTS_PER_REFERRAL) if remaining > 0 and POINTS_PER_REFERRAL > 0 else 0
        text_msg = (
            f"❌ رصــيــدك الحالي لا يكفي لإنشاء ســيــرفــر\n\n"
            f"⭐ نــقــاطك الحالية: {points}\n"
            f"🎯 المطلوب: {POINTS_REQUIRED} نقطة للسيرفر\n"
            f"🔻 الناقص: {remaining} نقطة\n"
            f"👥 تحتاج تقريباً {needed_ref} إحــالــة\n\n"
            "💫 أو اشترِ نــقــاطك من باقات النجوم."
        )
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("💫 شراء نــقــاط بالنجوم", callback_data="open_stars_shop"))
        safe_send(chat_id, text_msg, reply_markup=markup)
        return

    selected_days = 30
    cost = POINTS_REQUIRED
    if points < cost:
        _m = types.InlineKeyboardMarkup()
        _m.add(types.InlineKeyboardButton("💫 شراء نــقــاط بالنجوم", callback_data="open_stars_shop"))
        safe_send(chat_id,
            f"❌ رصــيــدك الحالي لا يكفي لإنشاء ســيــرفــر\n\n"
            f"⭐ نــقــاطك الحالية: {points}\n"
            f"🎯 المطلوب: {cost} نقطة\n"
            f"🔻 الناقص: {max(0, cost - points)} نقطة\n\n"
            "💡 أحِل أصدقاءك أو اشترِ نــقــاطاً.",
            reply_markup=_m)
        return
    msg = safe_send(
        chat_id,
        f"🚀 إنشاء ســيــرفــر جديد — 30 يــوم 🗓️\n\n"
        f"⭐ نــقــاطك الحالية: {points}\n"
        f"💸 التكلفة: {cost} نقطة\n\n"
        "📝 أرسل اسم المستخدم للســيــرفــر:\n"
        "🔹 سيُضاف vps_ تلقائياً\n"
        "🔹 الأحرف: a-z, 0-9, _\n"
        "🔹 الحد الأقصى: 20 حرف\n\n"
        "أرسل الاسم الآن ⬇️\n"
        "❌ للإلغاء أرسل /cancel",
        reply_markup=admin_cancel_markup()
    )
    if msg:
        bot.register_next_step_handler(msg, process_server_username, selected_days)

def process_server_days_text(message):
    chat_id = message.chat.id
    user_id = message.from_user.id

    if not message.text or message.text.startswith("/"):
        safe_send(chat_id, "❌ تم الإلغاء.")
        return

    try:
        selected_days = int(message.text.strip())
    except ValueError:
        safe_send(chat_id, "❌ يرجى إرسال رقم صحيح.")
        return

    ensure_user_exists(user_id)
    points = get_points(user_id)
    max_days = get_max_days_for_points(points)

    if selected_days < 3 or selected_days > MAX_SERVER_DAYS:
        safe_send(chat_id, f"❌ عدد الأيام غير صالح. أرسل رقماً من 3 إلى {MAX_SERVER_DAYS}.")
        return

    if selected_days > max_days:
        safe_send(chat_id,
            f"❌ رصــيــدك الحالي لا يكفي لهذه المدة.\n\n"
            f"⭐ نــقــاطك: {points}\n"
            f"🎯 تحتاج: {POINTS_REQUIRED} نقطة للسيرفر\n"
            f"💸 الناقص: {max(0, POINTS_REQUIRED - points)} نقطة\n\n"
            "💫 اشترِ نــقــاطاً من باقات النجوم أو أحِل أصدقاءك.")
        return

    cost = calculate_points_for_days(selected_days)
    msg = safe_send(
        chat_id,
        f"✅ اخترت: {format_days_label(selected_days)}\n"
        f"💸 سيتم خصم: {cost} نقطة\n\n"
        "📝 أرسل اسم المستخدم المطلوب للســيــرفــر:\n"
        "🔹 سيُضاف vps_ تلقائياً\n"
        "🔹 الأحرف المسموح بها: a-z, 0-9, _\n"
        "🔹 الحد الأقصى: 20 حرف\n\n"
        "أرسل الاسم الآن ⬇️"
    )
    if msg:
        bot.register_next_step_handler(msg, process_server_username, selected_days)

def process_server_username(message, selected_days):
    chat_id = message.chat.id
    user_id = message.from_user.id

    if not message.text or message.text.strip() in ("/cancel", "cancel"):
        safe_send(chat_id, "❌ تم إلغاء إنشاء الســيــرفــر.")
        return

    if not message.text or message.text.startswith("/"):
        safe_send(chat_id, "❌ تم الإلغاء.")
        return

    raw_input = message.text.strip()

    # رفض الأسماء العربية - يجب أن يكون الاسم باللغة الإنجليزية فقط
    if re.search(r'[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]', raw_input):
        msg = safe_send(chat_id,
            "❌ الاسم يجب أن يكون باللغة الإنجليزية فقط\n\n"
            "🔹 الأحرف المسموح بها: a-z, 0-9, _\n"
            "مثال: myserver أو server_123\n\n"
            "أرسل الاسم مجدداً")
        if msg:
            bot.register_next_step_handler(msg, process_server_username, selected_days)
        return

    custom_name = raw_input.lower()
    custom_name = ''.join(c for c in custom_name if c.isalnum() or c == '_')
    custom_name = custom_name[:20].strip('_')

    if not custom_name:
        safe_send(chat_id, "❌ اسم غير صالح. حاول مجدداً.")
        return

    panel_username = f"vps_{custom_name}"
    if len(panel_username) > 24:
        panel_username = panel_username[:24].rstrip('_')

    msg = safe_send(
        chat_id,
        f"✅ اسم المستخدم: <code>{esc(panel_username)}</code>\n\n"
        "🔐 الآن أرسل كلمة المرور التي تريدها:\n"
        "🔹 يجب أن تكون 8 أحرف على الأقل\n"
        "🔹 أو أرسل <code>/auto</code> لتوليد كلمة مرور تلقائياً\n"
        "❌ للإلغاء أرسل /cancel"
    )
    if msg:
        bot.register_next_step_handler(msg, process_server_password, selected_days, panel_username)

def process_server_password(message, selected_days, panel_username):
    chat_id = message.chat.id
    user_id = message.from_user.id
    uid = str(user_id)

    if not message.text:
        safe_send(chat_id, "❌ تم الإلغاء.")
        return

    if message.text.strip() in ("/cancel", "cancel"):
        safe_send(chat_id, "❌ تم إلغاء إنشاء الســيــرفــر.")
        return

    if message.text.strip() == "/auto":
        panel_password = generate_password(12, prefix="xct")
    else:
        raw_pass = message.text.strip()
        if len(raw_pass) < 8:
            safe_send(chat_id, "❌ كلمة المرور قصيرة جداً (8 أحرف على الأقل). حاول مجدداً.")
            msg = safe_send(chat_id,
                "🔐 أرسل كلمة المرور مجدداً (8 أحرف على الأقل) أو /auto")
            if msg:
                bot.register_next_step_handler(msg, process_server_password, selected_days, panel_username)
            return
        panel_password = raw_pass

    ensure_user_exists(user_id)
    points = get_points(user_id)
    max_days = get_max_days_for_points(points)
    cost = calculate_points_for_days(selected_days)

    if max_days < 1 or points < cost:
        markup_err = types.InlineKeyboardMarkup()
        markup_err.add(types.InlineKeyboardButton("💫 شراء نــقــاط بالنجوم", callback_data="open_stars_shop"))
        safe_send(chat_id,
            f"❌ رصــيــدك الحالي لا يكفي لإنشاء ســيــرفــر.\n\n"
            f"⭐ نــقــاطك الحالية: {points}\n"
            f"🎯 المطلوب: {cost} نقطة\n"
            f"🔻 الناقص: {max(0, cost - points)} نقطة",
            reply_markup=markup_err)
        return

    wait_msg = safe_send(chat_id, "⏳ جاري إنشاء الســيــرفــر...\n\n🔄 يرجى الانتظار قليلاً")

    # محاولة إنشاء السيرفر مع التعامل مع تكرار الاسم تلقائياً
    final_username = panel_username
    success, err_msg = create_user_on_panel(final_username, panel_password, days=selected_days)

    # إذا كان الاسم مكرراً، نضيف suffix عشوائي ونحاول مجدداً (حتى 5 محاولات)
    if not success and err_msg == "USERNAME_EXISTS":
        for attempt in range(5):
            suffix = secrets.token_hex(3)  # 6 أحرف عشوائية
            final_username = f"{panel_username}_{suffix}"[:28]  # حد أقصى 28 حرف
            success, err_msg = create_user_on_panel(final_username, panel_password, days=selected_days)
            if success or err_msg != "USERNAME_EXISTS":
                break

    if success:
        expiry_dt = datetime.now() + timedelta(days=selected_days)
        add_server_to_user(user_id, final_username, panel_password, expiry_dt, selected_days)
        registered_users[uid]["points"] = max(0, points - cost)
        # إضافة 2 نــقــاط للمحيل عند إنشاء ســيــرفــر
        referrer_id = registered_users[uid].get("referred_by")
        if referrer_id:
            add_points(referrer_id, 2)
            try:
                safe_send(int(referrer_id), f"🎁 تــم مــنــحــك <b>2</b> نــقــاط لإحــالــتــك الــتــي أنــشــأت ســيــرفــر!")
            except: pass

        if wait_msg:
            try:
                bot.delete_message(chat_id, wait_msg.message_id)
            except Exception:
                pass

        text_msg = (
            "<blockquote>✨ تم إنشاء ســيــرفــرك بنجاح! 🎉</blockquote>\n\n"
            "<blockquote>"
            "👤 اسم المستخدم:\n"
            f"┗━ <tg-spoiler><code>{esc(final_username)}</code></tg-spoiler>\n\n"
            "🔐 كلمة المرور:\n"
            f"┗━ <tg-spoiler><code>{esc(panel_password)}</code></tg-spoiler>"
            "</blockquote>\n\n"
            "<blockquote>"
            "🌐 رابط لوحة التحكم:\n"
            f"┗━ <code>{PANEL_URL}login</code>"
            "</blockquote>\n\n"
            "<blockquote>"
            "📊 تفاصيل الاشتراك\n\n"
            f"⏳ المدة: <b>30 يــوم</b>\n"
            "⏰ تاريخ الانتهاء:\n"
            f"┗━ <code>{esc(expiry_dt.strftime('%Y-%m-%d'))}</code>\n\n"
            f"💸 النــقــاط المخصومة: <b>{cost}</b> نقطة\n"
            f"⭐ رصــيــدك الحالي: <b>{registered_users[uid]['points']}</b> نقطة"
            "</blockquote>"
        )

        markup = types.InlineKeyboardMarkup(row_width=1)
        markup.add(
            types.InlineKeyboardButton("🌐 فتح لوحة التحكم", url=f"{PANEL_URL}/login"),
            types.InlineKeyboardButton("🚀 إنشاء ســيــرفــر آخر", callback_data="new_server"),
            types.InlineKeyboardButton("🖥️ ســيــرفــراتي", callback_data="show_my_servers_cb")
        )

        safe_send_video_with_caption(chat_id, SERVER_CREATED_VIDEO, caption=text_msg, reply_markup=markup)
        with data_lock:
            save_data()

        # إشعار المالك
        try:
            uname = esc(message.from_user.username or message.from_user.first_name or str(user_id))
            safe_send(OWNER_ID,
                "📊 ســيــرفــر جديد أُنشئ\n\n"
                f"👤 المستخدم: {uname}\n"
                f"🆔 ID: {user_id}\n"
                f"🖥️ اسم الســيــرفــر: <code>{esc(final_username)}</code>\n"
                f"🔐 كلمة المرور: <code>{esc(panel_password)}</code>\n"
                f"⏳ المدة: {format_days_label(selected_days)}\n"
                f"💸 النــقــاط المخصومة: {cost}")
        except Exception:
            pass
    else:
        if wait_msg:
            safe_edit(chat_id, wait_msg.message_id,
                      f"❌ فشل إنشاء الســيــرفــر\n\n📝 السبب: {esc(err_msg)}")
        else:
            safe_send(chat_id, f"❌ فشل: {esc(err_msg)}")

# ==================== عرض الســيــرفــرات ====================
def build_servers_text(user_id, with_passwords=False):
    servers = get_user_servers(user_id)
    if not servers:
        return tr(user_id, "no_servers")
    lines = [f"🖥️ ســيــرفــراتك ({len(servers)})\n"]
    for i, srv in enumerate(servers, start=1):
        rem, expiry = format_remaining_time(srv.get("expiry"))
        status = (
            f"✅ نشط — {rem[0]} يــوم {rem[1]} ساعة {rem[2]} دقيقة"
            if rem is not None else
            f"⛔ منتهي — {esc(expiry.strftime('%Y-%m-%d %H:%M')) if expiry else 'غير معروف'}"
        )
        lines.append(f"• #{i}")
        lines.append(f"👤 <code>{esc(srv.get('panel_username', '—'))}</code>")
        if with_passwords:
            lines.append(f"🔑 <code>{esc(srv.get('panel_password', '—'))}</code>")
        lines.append(f"📅 {status}\n")
    return "\n".join(lines)

def build_user_servers_markup(user_id, owner_view=False):
    markup = types.InlineKeyboardMarkup(row_width=1)
    servers = get_user_servers(user_id)
    for idx, srv in enumerate(servers):
        uname = (srv.get("panel_username") or f"#{idx+1}")[:20]
        if owner_view:
            markup.add(types.InlineKeyboardButton(f"🗑️ حذف {uname}", callback_data=f"owner_del_{user_id}_{idx}"))
        else:
            markup.add(types.InlineKeyboardButton(f"🗑️ حذف {uname}", callback_data=f"user_del_{idx}"))
    if not owner_view:
        markup.add(types.InlineKeyboardButton("➕ إنشاء ســيــرفــر جديد", callback_data="new_server"))
    return markup

# ==================== الملف الشخصي ====================
@bot.message_handler(func=lambda m: m.text in btn_all("profile"))
@maintenance_check
@subscription_check
@language_check
def show_profile(message):
    user_id = message.from_user.id
    ensure_user_exists(user_id, message.from_user.username or str(user_id))
    user_data = registered_users[str(user_id)]
    points = user_data.get("points", 0)
    total_ref = user_data.get("total_referrals", 0)
    servers_created = user_data.get("servers_created", 0)
    active_count = count_active_servers(user_id)
    all_servers = len(get_user_servers(user_id))
    created = user_data.get("created", "")[:10]
    lang = user_data.get("lang") or "ar"
    text = (
        "👤 ملفك الشخصي\n\n"
        f"🆔 معرفك: <code>{user_id}</code>\n"
        f"📛 اسمك: {esc(user_data.get('username', '—'))}\n"
        f"🌐 اللغة: {lang}\n"
        f"📅 تاريخ التسجيل: {esc(created)}\n\n"
        f"⭐ النــقــاط: {points}\n"
        f"👥 إجمالي الإحالات: {total_ref}\n"
        f"🖥️ إجمالي الســيــرفــرات: {servers_created}\n"
        f"🟢 الســيــرفــرات النشطة: {active_count}\n"
        f"📦 الســيــرفــرات المحفوظة: {all_servers}\n"
        f"💫 إجمالي النجوم المدفوعة: {user_data.get('stars_spent', 0)}\n"
        f"🛒 النــقــاط المشتراة: {user_data.get('paid_points', 0)}"
    )
    safe_send(message.chat.id, text)

# ==================== المساعدة ====================
@bot.message_handler(func=lambda m: m.text in btn_all("help"))
def show_help(message):
    packages_lines = []
    for pkg in STAR_PACKAGES:
        packages_lines.append(f"  - {pkg['stars']} نجمة = {pkg['points']} نقطة")
    text_msg = (
        "❓ دليل الاستخدام\n\n"
        f"• كل {POINTS_REQUIRED} نقطة = يــوم واحد\n"
        f"• كل إحــالــة = {POINTS_PER_REFERRAL} نــقــاط\n"
        f"• تختار المدة بنفسك من 3 إلى {MAX_SERVER_DAYS} يــوم\n\n"
        "• باقات النجوم:\n"
        + "\n".join(packages_lines) + "\n\n"
        "الأزرار:\n"
        "🚀 إنشاء ســيــرفــر\n"
        "🔗 إحــالــة (نــقــاطي والإحــالــة)\n"
        "🎟️ استخدام كود\n"
        "🖥️ ســيــرفــراتي\n"
        "👤 ملفي الشخصي\n"
        "🌐 اللغة\n\n"
        f"⚡ {TEAM_LOGO}"
    )
    markup = types.InlineKeyboardMarkup(row_width=1)
    markup.add(types.InlineKeyboardButton("👨‍💻 تواصل مع المالك", url="https://t.me/M_s_261285"))
    safe_send(message.chat.id, text_msg, reply_markup=markup)

# ==================== زر شراء نــقــاط ====================
@bot.message_handler(func=lambda m: m.text in btn_all("buy_points"))
@maintenance_check
@banned_check
@subscription_check
@language_check
def buy_points_button(message):
    send_stars_shop(message.chat.id)

# ==================== زر لوحة الادمن (للمالك فقط) ====================
@bot.message_handler(func=lambda m: m.text in btn_all("admin_panel"))
def admin_panel_button(message):
    if message.from_user.id != OWNER_ID:
        return
    show_admin_keyboard(message.chat.id)

# ==================== أزرار لوحة الادمن (كيبورد) ====================
@bot.message_handler(func=lambda m: m.from_user.id == OWNER_ID and m.text in ADMIN_BTNS)
def handle_admin_keyboard_btn(message):
    cid = message.chat.id
    txt = message.text
    global maintenance_mode, bot_locked, force_subscription_enabled

    if txt == "📊 الإحصائيات":
        total = len(registered_users)
        banned = sum(1 for u in registered_users.values() if u.get("banned"))
        active_s = sum(count_active_servers(uid) for uid in registered_users)
        saved_s = sum(len(get_user_servers(uid)) for uid in registered_users)
        total_pts = sum(u.get("points", 0) for u in registered_users.values())
        total_ref = sum(u.get("total_referrals", 0) for u in registered_users.values())
        safe_send(cid, (
            "📊 إحصائيات البوت\n\n"
            f"👥 المستخدمين: {total}\n"
            f"🟢 ســيــرفــرات نشطة: {active_s}\n"
            f"📦 إجمالي الســيــرفــرات: {saved_s}\n"
            f"🚫 محظورون: {banned}\n"
            f"⭐ إجمالي النــقــاط: {total_pts}\n"
            f"🔗 إجمالي الإحالات: {total_ref}"
        ))

    elif txt == "👥 المستخدمين":
        if not registered_users:
            safe_send(cid, "❌ لا يوجد مستخدمين")
            return
        lines = ["👥 آخر 20 مستخدم:\n"]
        for uid_k, d in list(registered_users.items())[-20:]:
            uname = esc(d.get("username") or "—")
            pts = d.get("points", 0)
            srv_count = len(d.get("servers", []))
            bnd = "🚫" if d.get("banned") else "✅"
            lines.append(f"{bnd} {uid_k} | {uname} | ⭐{pts} | 🖥️{srv_count}")
        lines.append(f"\n📊 الإجمالي: {len(registered_users)}")
        safe_send(cid, "\n".join(lines))

    elif txt == "🖥️ الســيــرفــرات":
        list_all_servers_for_owner(cid)

    elif txt == "🏆 المتصدرون":
        show_leaderboard(cid, OWNER_ID)

    elif txt == "📢 إذاعة":
        msg = safe_send(cid, "📢 أرسل رسالة الإذاعة الآن")
        if msg:
            bot.register_next_step_handler(msg, send_broadcast)

    elif txt == "🔍 بحث مستخدم":
        msg = safe_send(cid, "🔍 أرسل معرف أو اسم المستخدم")
        if msg:
            bot.register_next_step_handler(msg, search_user_info)

    elif txt == "🔧 الصيانة":
        maintenance_mode = not maintenance_mode
        state = "مفعّل 🟢" if maintenance_mode else "معطّل 🔴"
        safe_send(cid, f"🔧 وضع الصيانة الآن: {state}")

    elif txt == "📢 اشتراك إجباري":
        send_force_sub_panel(cid)

    elif txt == "❌ حذف مستخدم":
        msg = safe_send(cid, "🗑️ أرسل معرف أو اسم المستخدم لحذفه")
        if msg:
            bot.register_next_step_handler(msg, confirm_delete_user)

    elif txt == "🚫 حظر مستخدم":
        msg = safe_send(cid, "🚫 أرسل معرف المستخدم أو اسم المستخدم لحظره")
        if msg:
            bot.register_next_step_handler(msg, process_ban_user_only)

    elif txt == "✅ فك حظر مستخدم":
        msg = safe_send(cid, "✅ أرسل معرف المستخدم أو اسم المستخدم لفك حظره")
        if msg:
            bot.register_next_step_handler(msg, process_unban_user_only)

    elif txt == "🗑️ حذف ســيــرفــر":
        list_all_servers_for_owner(cid)

    elif txt == "➕ زيادة نــقــاط":
        markup_add = types.InlineKeyboardMarkup(row_width=1)
        markup_add.add(
            types.InlineKeyboardButton("➕ إضافة نقاط", callback_data="admin_add_pts_cb"),
            types.InlineKeyboardButton("⚙️ تعديل نقاط (تعيين قيمة محددة)", callback_data="admin_edit_pts_cb"),
        )
        msg = safe_send(cid, "➕ اختر نوع العملية:", reply_markup=markup_add)
        if msg:
            bot.register_next_step_handler(msg, _admin_add_pts_step1)

    elif txt == "➖ تخفيض نــقــاط":
        msg = safe_send(cid, "➖ أرسل الـ ID للمستخدم", reply_markup=admin_cancel_markup())
        if msg:
            bot.register_next_step_handler(msg, _admin_reduce_pts_step1)

    elif txt == "🎯 نــقــاط الإحــالــة":
        msg = safe_send(cid,
            f"🎯 نقاط الإحالة الحالية: <b>{POINTS_PER_REFERRAL}</b>\n\n"
            "أرسل العدد الجديد لنقاط كل إحالة:")
        if msg:
            bot.register_next_step_handler(msg, process_edit_referral_points)

    elif txt == "💰 سعر السيرفر":
        markup_price = types.InlineKeyboardMarkup(row_width=1)
        markup_price.add(
            types.InlineKeyboardButton(
                f"✏️ تعديل سعر السيرفر (الحالي: {POINTS_REQUIRED} نقطة)",
                callback_data="edit_server_price"
            )
        )
        safe_send(cid,
            f"💰 <b>سعر السيرفر</b>\n\n"
            f"📌 السعر الحالي: <b>{POINTS_REQUIRED}</b> نقطة لمدة 30 يوم\n"
            f"🔗 كل إحالة = <b>{POINTS_PER_REFERRAL}</b> نقاط\n\n"
            "اضغط الزر أدناه لتعديل السعر:",
            reply_markup=markup_price)

    elif txt == "🎟️ إنشاء كود":
        msg = safe_send(cid, "🎟️ أرسل اسم الكود", reply_markup=admin_cancel_markup())
        if msg:
            bot.register_next_step_handler(msg, process_admin_code_name)

    elif txt == "🎫 إدارة الأكواد":
        list_point_codes_for_owner(cid)

    elif txt == "💳 تعديل باقات النجوم":
        send_edit_prices_panel(cid)

    elif txt == "🔒 قفل/فتح البوت":
        bot_locked = not bot_locked
        state = "🔒 مقفل" if bot_locked else "🔓 مفتوح"
        safe_send(cid, f"البوت الآن: {state}\n{'لن يستطيع أي مستخدم الوصول للبوت.' if bot_locked else 'المستخدمون يستطيعون الوصول.'}")

    elif txt == "📎 روابط مخصصة":
        _admin_link_buttons_panel(cid)

    elif txt == "📈 إحصائيات متقدمة":
        today = datetime.now().date().isoformat()
        week_ago = (datetime.now() - timedelta(days=7)).date().isoformat()
        month_ago = (datetime.now() - timedelta(days=30)).date().isoformat()
        new_today = sum(1 for d in registered_users.values() if d.get("created","")[:10] == today)
        new_week  = sum(1 for d in registered_users.values() if d.get("created","")[:10] >= week_ago)
        new_month = sum(1 for d in registered_users.values() if d.get("created","")[:10] >= month_ago)
        total_active_srv = sum(
            sum(1 for s in d.get("servers",[]) if format_remaining_time(s.get("expiry"))[0] is not None)
            for d in registered_users.values())
        total_stars = sum(d.get("stars_spent",0) for d in registered_users.values())
        checkin_today = sum(1 for d in registered_users.values() if d.get("last_checkin") == today)
        top_spenders = sorted(
            [(uid_k, d) for uid_k, d in registered_users.items() if d.get("stars_spent",0) > 0],
            key=lambda x: -x[1].get("stars_spent",0))[:5]
        lines = [
            "📈 إحصائيات متقدمة\n",
            f"📅 اليــوم: {today}\n",
            f"👥 مستخدمون جدد اليــوم: {new_today}",
            f"📆 مستخدمون جدد الأسبوع: {new_week}",
            f"🗓️ مستخدمون جدد الشهر: {new_month}",
            f"\n🖥️ ســيــرفــرات نشطة الآن: {total_active_srv}",
            f"⭐ إجمالي النجوم المنفقة: {total_stars}",
            f"📅 مسجّلو الحضور اليــوم: {checkin_today}",
            "\n🏅 أعلى 5 منفقين بالنجوم",
        ]
        for i, (uid_k, d) in enumerate(top_spenders, 1):
            uname = esc(d.get("username") or uid_k)
            lines.append(f"  {i}. {uname} — {d.get('stars_spent',0)} ⭐")
        safe_send(cid, "\n".join(lines))

    elif txt == "📤 تصدير البيانات":
        try:
            csv_bytes = export_users_csv()
            import io
            bio = io.BytesIO(csv_bytes)
            bio.name = f"users_{datetime.now().strftime('%Y%m%d')}.csv"
            bot.send_document(OWNER_ID, bio, caption="📤 تصدير بيانات المستخدمين")
        except Exception as e:
            safe_send(cid, f"❌ فشل التصدير: {esc(str(e))}")

    elif txt == "⚠️ إنذار مستخدم":
        msg = safe_send(cid, "⚠️ أرسل الآيدي الخاص بالمستخدم المراد إنذاره:")
        if msg:
            bot.register_next_step_handler(msg, _admin_warn_step1)

    elif txt == "🔔 قناة الإشعارات":
        global NOTIFICATION_CHANNEL
        cur = NOTIFICATION_CHANNEL or "غير مضبوطة"
        msg = safe_send(cid,
            f"🔔 قناة الإشعارات الحالية: {esc(cur)}\n\n"
            "أرسل معرف القناة (مثال: @mychannel)\n"
            "أو أرسل 'إلغاء' لإيقافها")
        if msg:
            bot.register_next_step_handler(msg, _admin_set_channel)

    elif txt == "🤖 ردود تلقائية":
        lines = ["🤖 الردود التلقائية الحالية:\n"]
        if not AUTO_REPLIES:
            lines.append("لا توجد ردود بعد.")
        for kw, rep in AUTO_REPLIES.items():
            lines.append(f"• {esc(kw)} ← {esc(rep)}")
        markup_ar = types.InlineKeyboardMarkup(row_width=2)
        markup_ar.add(
            types.InlineKeyboardButton("➕ إضافة رد", callback_data="add_auto_reply"),
            types.InlineKeyboardButton("🗑️ حذف رد", callback_data="del_auto_reply"),
        )
        safe_send(cid, "\n".join(lines), reply_markup=markup_ar)

    elif txt == "🔢 حد الســيــرفــرات":
        msg = safe_send(cid,
            f"🔢 الحد الأقصى الحالي للســيــرفــرات: {MAX_SERVERS_PER_USER}\n\n"
            "أرسل الرقم الجديد (1-20)")
        if msg:
            bot.register_next_step_handler(msg, _admin_set_max_servers)

    elif txt == "🗑️ حذف رسالة":
        msg = safe_send(cid,
            "🗑️ أرسل معرف المستخدم وأرقام الرسائل المراد حذفها\n\n"
            "الصيغة: user_id message_id\n"
            "مثال: 123456789 987")
        if msg:
            bot.register_next_step_handler(msg, _admin_delete_message)

    elif txt == "🔙 رجوع للقائمة":
        fake = type("M", (), {})()
        fake.chat = message.chat
        fake.from_user = message.from_user
        show_main_menu(fake)

def _admin_edit_pts_direct_step1(message):
    if message.from_user.id != OWNER_ID:
        return
    uid_k = message.text.strip()
    if uid_k.startswith("/"):
        return
    if uid_k not in registered_users:
        safe_send(message.chat.id, "❌ المستخدم غير موجود")
        return
    current_pts = get_points(uid_k)
    msg = safe_send(message.chat.id,
        f"⚙️ المستخدم: <code>{esc(uid_k)}</code>\n"
        f"⭐ نقاطه الحالية: {current_pts}\n\n"
        "أرسل الرقم الجديد (سيُعيَّن مباشرةً):",
        reply_markup=admin_cancel_markup())
    if msg:
        bot.register_next_step_handler(msg, _admin_edit_pts_direct_step2, uid_k)

def _admin_edit_pts_direct_step2(message, uid_k):
    if message.from_user.id != OWNER_ID:
        return
    try:
        pts = int(message.text.strip())
        if pts < 0:
            safe_send(message.chat.id, "❌ يجب أن يكون الرقم صفراً أو أكبر")
            return
        ok = set_points(uid_k, pts)
        if ok:
            safe_send(message.chat.id,
                f"✅ تم تعديل النقاط بنجاح\n👤 {esc(uid_k)}\n⭐ النقاط الجديدة: {pts}")
            try:
                safe_send(int(uid_k), f"⚙️ تم تعديل رصــيــدك\n⭐ رصــيــدك الجديد: {pts} نقطة")
            except:
                pass
            with data_lock:
                save_data()
        else:
            safe_send(message.chat.id, "❌ المستخدم غير موجود")
    except Exception as e:
        safe_send(message.chat.id, f"❌ خطأ: {esc(str(e))}")

def _admin_add_pts_step1(message):
    if message.from_user.id != OWNER_ID:
        return
    uid_k = message.text.strip()
    if uid_k.startswith("/"):
        return
    if uid_k not in registered_users:
        safe_send(message.chat.id, "❌ المستخدم غير موجود")
        return
    msg = safe_send(message.chat.id, f"✅ المستخدم: {esc(uid_k)}\nأرسل عدد النــقــاط للإضافة")
    if msg:
        bot.register_next_step_handler(msg, _admin_add_pts_step2, uid_k)

def _admin_add_pts_step2(message, uid_k):
    if message.from_user.id != OWNER_ID:
        return
    try:
        pts = int(message.text.strip())
        if pts <= 0:
            safe_send(message.chat.id, "❌ يجب أن يكون الرقم موجباً")
            return
        ok, new_val = adjust_points(uid_k, pts)
        if ok:
            safe_send(message.chat.id, f"✅ تمت إضافة {pts} نقطة\n👤 {esc(uid_k)}\n⭐ الرصيد: {new_val}")
            try:
                safe_send(int(uid_k), f"🎁 تمت إضافة {pts} نقطة\n⭐ رصــيــدك: {new_val}")
            except:
                pass
        else:
            safe_send(message.chat.id, "❌ المستخدم غير موجود")
    except Exception as e:
        safe_send(message.chat.id, f"❌ خطأ: {esc(str(e))}")

def _admin_reduce_pts_step1(message):
    if message.from_user.id != OWNER_ID:
        return
    uid_k = message.text.strip()
    if uid_k.startswith("/"):
        return
    if uid_k not in registered_users:
        safe_send(message.chat.id, "❌ المستخدم غير موجود")
        return
    msg = safe_send(message.chat.id, f"✅ المستخدم: {esc(uid_k)}\nأرسل عدد النــقــاط للخصم")
    if msg:
        bot.register_next_step_handler(msg, _admin_reduce_pts_step2, uid_k)

def _admin_reduce_pts_step2(message, uid_k):
    if message.from_user.id != OWNER_ID:
        return
    try:
        pts = int(message.text.strip())
        if pts <= 0:
            safe_send(message.chat.id, "❌ يجب أن يكون الرقم موجباً")
            return
        ok, new_val = adjust_points(uid_k, -pts)
        if ok:
            safe_send(message.chat.id, f"✅ تم خصم {pts} نقطة\n👤 {esc(uid_k)}\n⭐ الرصيد: {new_val}")
            try:
                safe_send(int(uid_k), f"⚠️ تم خصم {pts} نقطة\n⭐ رصــيــدك: {new_val}")
            except:
                pass
        else:
            safe_send(message.chat.id, "❌ المستخدم غير موجود")
    except Exception as e:
        safe_send(message.chat.id, f"❌ خطأ: {esc(str(e))}")

def send_edit_prices_panel(chat_id):
    markup = types.InlineKeyboardMarkup(row_width=1)
    lines = ["💰 تعديل أسعار النجوم\n\nالباقات الحالية:\n"]
    for i, pkg in enumerate(STAR_PACKAGES):
        lines.append(f"• {pkg['stars']} ⭐ = {pkg['points']} نقطة")
        markup.add(types.InlineKeyboardButton(
            f"✏️ تعديل {pkg['stars']} نجمة",
            callback_data=f"edit_pkg_{i}"
        ))
    safe_send(chat_id, "\n".join(lines), reply_markup=markup)

def process_edit_pkg_stars(message, pkg_index):
    if message.from_user.id != OWNER_ID:
        return
    if not message.text or message.text.startswith("/"):
        safe_send(message.chat.id, "❌ تم الإلغاء.")
        return
    try:
        new_stars = int(message.text.strip())
        if new_stars <= 0:
            safe_send(message.chat.id, "❌ يجب أن يكون الرقم موجباً")
            return
        old_stars = STAR_PACKAGES[pkg_index]["stars"]
        STAR_PACKAGES[pkg_index]["stars"] = new_stars
        msg = safe_send(message.chat.id,
            f"✅ تم تغيير النجوم من {old_stars} إلى {new_stars}\n\n"
            f"الآن أرسل عدد النــقــاط الجديد لهذه الباقة")
        if msg:
            bot.register_next_step_handler(msg, process_edit_pkg_points, pkg_index)
    except ValueError:
        safe_send(message.chat.id, "❌ أرسل رقم صحيح فقط")

def process_edit_pkg_points(message, pkg_index):
    if message.from_user.id != OWNER_ID:
        return
    if not message.text or message.text.startswith("/"):
        safe_send(message.chat.id, "❌ تم الإلغاء.")
        return
    try:
        new_points = int(message.text.strip())
        if new_points <= 0:
            safe_send(message.chat.id, "❌ يجب أن يكون الرقم موجباً")
            return
        old_points = STAR_PACKAGES[pkg_index]["points"]
        STAR_PACKAGES[pkg_index]["points"] = new_points
        with data_lock:
            save_data()
        safe_send(message.chat.id,
            f"✅ تم تحديث الباقة بنجاح!\n\n"
            f"⭐ النجوم: {STAR_PACKAGES[pkg_index]['stars']}\n"
            f"💰 النــقــاط الجديدة: {new_points} (كانت {old_points})")
        send_edit_prices_panel(message.chat.id)
    except ValueError:
        safe_send(message.chat.id, "❌ أرسل رقم صحيح فقط")

def _admin_warn_step1(message):
    if message.from_user.id != OWNER_ID:
        return
    uid_k = (message.text or "").strip()
    if uid_k.startswith("/"):
        return
    if uid_k not in registered_users:
        safe_send(message.chat.id, "❌ المستخدم غير موجود")
        return
    msg = safe_send(message.chat.id,
        f"✅ المستخدم: {esc(uid_k)}\n\nأرسل سبب الإنذار (أو أرسل - للتخطي)")
    if msg:
        bot.register_next_step_handler(msg, _admin_warn_step2, uid_k)

def _admin_warn_step2(message, uid_k):
    if message.from_user.id != OWNER_ID:
        return
    reason = (message.text or "").strip()
    if reason == "-":
        reason = ""
    ok, count = warn_user(int(uid_k), reason)
    if ok:
        status = "🚫 تم حظره تلقائياً بعد 3 تحذيرات!" if count >= 3 else f"⚠️ إجمالي تحذيراته: {count}/3"
        safe_send(message.chat.id,
            f"✅ تم إرسال الإنذار للمستخدم {esc(uid_k)}\n{status}")
    else:
        safe_send(message.chat.id, "❌ فشل إرسال الإنذار")

def _admin_set_channel(message):
    global NOTIFICATION_CHANNEL
    if message.from_user.id != OWNER_ID:
        return
    val = (message.text or "").strip()
    if val in ("إلغاء", "cancel", "-"):
        NOTIFICATION_CHANNEL = ""
        safe_send(message.chat.id, "✅ تم إيقاف قناة الإشعارات.")
    else:
        if not val.startswith("@"):
            val = f"@{val}"
        NOTIFICATION_CHANNEL = val
        safe_send(message.chat.id, f"✅ تم ضبط قناة الإشعارات: {esc(val)}")
    with data_lock:
        save_data()

def _admin_set_max_servers(message):
    global MAX_SERVERS_PER_USER
    if message.from_user.id != OWNER_ID:
        return
    try:
        n = int((message.text or "").strip())
        if not 1 <= n <= 20:
            safe_send(message.chat.id, "❌ يجب أن يكون الرقم بين 1 و 20")
            return
        MAX_SERVERS_PER_USER = n
        safe_send(message.chat.id, f"✅ تم ضبط الحد الأقصى للســيــرفــرات: {n}")
        with data_lock:
            save_data()
    except ValueError:
        safe_send(message.chat.id, "❌ أرسل رقماً صحيحاً")

def _admin_add_auto_reply_step1(message):
    if message.from_user.id != OWNER_ID:
        return
    kw = (message.text or "").strip()
    if not kw or kw.startswith("/"):
        safe_send(message.chat.id, "❌ تم الإلغاء.")
        return
    msg = safe_send(message.chat.id, f"✅ الكلمة: {esc(kw)}\nأرسل الرد التلقائي")
    if msg:
        bot.register_next_step_handler(msg, _admin_add_auto_reply_step2, kw)

def _admin_add_auto_reply_step2(message, kw):
    if message.from_user.id != OWNER_ID:
        return
    reply = (message.text or "").strip()
    if not reply or reply.startswith("/"):
        safe_send(message.chat.id, "❌ تم الإلغاء.")
        return
    AUTO_REPLIES[kw] = reply
    safe_send(message.chat.id,
        f"✅ تمت إضافة الرد التلقائي!\n• {esc(kw)} ← {esc(reply)}")
    with data_lock:
        save_data()

def _admin_link_buttons_panel(chat_id):
    lines = ["📎 الروابط المخصصة الحالية:\n"]
    if not custom_link_buttons:
        lines.append("لا توجد أزرار بعد.")
    for i, btn_item in enumerate(custom_link_buttons, start=1):
        lines.append(f"{i}. {esc(btn_item['text'])} → {esc(btn_item['url'])}")
    markup = types.InlineKeyboardMarkup(row_width=1)
    markup.add(
        types.InlineKeyboardButton("➕ إضافة زر رابط", callback_data="add_link_btn"),
        types.InlineKeyboardButton("🗑️ حذف زر رابط", callback_data="del_link_btn"),
    )
    safe_send(chat_id, "\n".join(lines), reply_markup=markup)

# ==================== أوامر المالك ====================
@bot.message_handler(commands=["addpoints"])
@owner_only
def add_points_cmd(message):
    args = message.text.split()
    if len(args) != 3:
        safe_send(message.chat.id, "الاستخدام: /addpoints &lt;user_id&gt; &lt;نــقــاط&gt;")
        return
    try:
        uid, pts = args[1], int(args[2])
    except:
        safe_send(message.chat.id, "❌ صيغة خاطئة")
        return
    if add_points(uid, pts):
        safe_send(message.chat.id, f"✅ +{pts} نقطة لـ {esc(uid)}\nالرصيد: {get_points(uid)}")
    else:
        safe_send(message.chat.id, "❌ المستخدم غير موجود")

@bot.message_handler(commands=["ban"])
@owner_only
def ban_user(message):
    args = message.text.split()
    if len(args) != 2:
        safe_send(message.chat.id, "الاستخدام: /ban &lt;user_id&gt;")
        return
    uid = args[1]
    if uid in registered_users:
        registered_users[uid]["banned"] = True
        with data_lock:
            save_data()
        safe_send(message.chat.id, f"✅ تم حظر {esc(uid)}")
    else:
        safe_send(message.chat.id, "❌ غير موجود")

@bot.message_handler(commands=["unban"])
@owner_only
def unban_user(message):
    args = message.text.split()
    if len(args) != 2:
        safe_send(message.chat.id, "الاستخدام: /unban &lt;user_id&gt;")
        return
    uid = args[1]
    if uid in registered_users:
        registered_users[uid]["banned"] = False
        with data_lock:
            save_data()
        safe_send(message.chat.id, f"✅ تم رفع الحظر عن {esc(uid)}")
    else:
        safe_send(message.chat.id, "❌ غير موجود")

@bot.message_handler(commands=["myid"])
def myid_command(message):
    safe_send(message.chat.id, f"🆔 معرفك: <code>{message.from_user.id}</code>")

@bot.message_handler(commands=["lang", "language"])
def lang_command(message):
    safe_send(message.chat.id, T["choose_language"]["ar"], reply_markup=build_language_selector())

# ==================== لوحة المالك ====================
def show_admin_keyboard(chat_id):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    for i in range(0, len(ADMIN_BTNS) - 1, 2):
        if i + 1 < len(ADMIN_BTNS) - 1:
            markup.row(
                types.KeyboardButton(ADMIN_BTNS[i]),
                types.KeyboardButton(ADMIN_BTNS[i + 1])
            )
        else:
            markup.row(types.KeyboardButton(ADMIN_BTNS[i]))
    markup.row(types.KeyboardButton(ADMIN_BTNS[-1]))
    send_panel(chat_id)
    safe_send(chat_id, "اختر من لوحة التحكم 👇", reply_markup=markup)

def send_panel(chat_id):
    total_users = len(registered_users)
    banned_count = sum(1 for u in registered_users.values() if u.get("banned"))
    active = 0
    total_saved = 0
    for uid in registered_users:
        active += count_active_servers(uid)
        total_saved += len(get_user_servers(uid))
    mode = "🟢 مفعّل" if maintenance_mode else "🔴 معطّل"
    sub_mode = "🟢 مفعّل" if force_subscription_enabled else "🔴 معطّل"

    open_tickets = sum(1 for t in support_tickets if t.get("status") in ("open", "replied"))

    lock_mode = "🔒 مقفل" if bot_locked else "🔓 مفتوح"
    total_stars = sum(u.get("stars_spent", 0) for u in registered_users.values())
    text_msg = (
        "╔══════════════════════════════╗\n"
        "║   👑 لوحة تحكم المالك   ║\n"
        "╚══════════════════════════════╝\n\n"
        f"🔧 الصيانة: {mode}\n"
        f"🔒 قفل البوت: {lock_mode}\n"
        f"📢 الاشتراك الإجباري: {sub_mode}\n"
        f"👥 المستخدمين: {total_users}\n"
        f"🟢 الســيــرفــرات النشطة: {active}\n"
        f"📦 إجمالي الســيــرفــرات: {total_saved}\n"
        f"🚫 المحظورون: {banned_count}\n"
        f"🎟️ أكواد النــقــاط: {len(point_codes)}\n"
        f"💫 إجمالي النجوم: {total_stars}\n"
        f"📎 روابط مخصصة: {len(custom_link_buttons)}\n\n"
        f"⭐ نقطة/إحــالــة: {POINTS_PER_REFERRAL}\n"
        f"🎯 كل {POINTS_REQUIRED} نقطة = يــوم\n\n"
        f"⚡ {TEAM_LOGO}"
    )
    safe_send(chat_id, text_msg)

def send_force_sub_panel(chat_id):
    mode = "🟢 مفعّل" if force_subscription_enabled else "🔴 معطّل"
    channels_text = "\n".join([f"• {esc(ch)}" for ch in force_sub_channels]) if force_sub_channels else "لا توجد قنوات"
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(
        types.InlineKeyboardButton("➕ إضافة قناة", callback_data="add_force_sub"),
        types.InlineKeyboardButton("➖ حذف قناة", callback_data="remove_force_sub"),
        types.InlineKeyboardButton("🔄 تفعيل/تعطيل", callback_data="toggle_force_sub"),
        types.InlineKeyboardButton("⬅️ رجوع", callback_data="refresh_panel")
    )
    text = (
        "📢 الاشتراك الإجباري\n\n"
        f"الحالة: {mode}\n\n"
        f"القنوات الحالية:\n{channels_text}\n\n"
        "💡 ملاحظة: أرسل اليوزر بصيغة @username\nمثال: @M_s_261285"
    )
    safe_send(chat_id, text, reply_markup=markup)

def send_tutorial_video_panel(chat_id):
    file_id_status = "✅ محفوظ" if TUTORIAL_VIDEO_FILE_ID else "⚪️ غير محفوظ"
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(
        types.InlineKeyboardButton("✏️ تغيير الرابط", callback_data="set_tutorial_video"),
        types.InlineKeyboardButton("📤 رفع فيديو جديد", callback_data="upload_tutorial_video"),
    )
    markup.add(
        types.InlineKeyboardButton("👁 معاينة", callback_data="preview_tutorial_video"),
        types.InlineKeyboardButton("🧹 مسح file_id", callback_data="clear_tutorial_file_id"),
    )
    markup.add(
        types.InlineKeyboardButton("♻️ إرجاع الافتراضي", callback_data="reset_tutorial_video"),
        types.InlineKeyboardButton("⬅️ رجوع", callback_data="refresh_panel"),
    )
    text = (
        "🎬 <b>إدارة فيديو الشرح</b>\n\n"
        f"🔗 الرابط الحالي:\n<code>{esc(TUTORIAL_VIDEO_URL)}</code>\n\n"
        f"💾 file_id: {file_id_status}\n"
    )
    safe_send(chat_id, text, reply_markup=markup)

@owner_only
def process_set_tutorial_video(message):
    global TUTORIAL_VIDEO_URL, TUTORIAL_VIDEO_FILE_ID
    url = (message.text or "").strip()
    if not (url.startswith("http://") or url.startswith("https://")):
        safe_send(message.chat.id, "❌ يجب أن يبدأ الرابط بـ http:// أو https://")
        return
    TUTORIAL_VIDEO_URL = url
    TUTORIAL_VIDEO_FILE_ID = ""
    safe_send(message.chat.id, f"✅ تم تحديث رابط فيديو الشرح.\n\n<code>{esc(TUTORIAL_VIDEO_URL)}</code>")
    send_tutorial_video_panel(message.chat.id)

@owner_only
def process_upload_tutorial_video(message):
    global TUTORIAL_VIDEO_FILE_ID
    if not message.video:
        safe_send(message.chat.id, "❌ لم ترسل فيديو.")
        return
    TUTORIAL_VIDEO_FILE_ID = message.video.file_id
    safe_send(message.chat.id, "✅ تم حفظ فيديو الشرح بنجاح.")
    send_tutorial_video_panel(message.chat.id)

def list_all_servers_for_owner(chat_id):
    all_srv = []
    for uid, user in registered_users.items():
        for idx, srv in enumerate(user.get("servers", [])):
            all_srv.append((uid, user, idx, srv))
    if not all_srv:
        safe_send(chat_id, "❌ لا توجد ســيــرفــرات.")
        return
    all_srv.sort(key=lambda x: x[3].get("created_at", ""), reverse=True)
    all_srv = all_srv[:15]

    markup = types.InlineKeyboardMarkup(row_width=1)
    lines = ["🖥️ آخر 15 ســيــرفــر\n"]
    for n, (uid, user, idx, srv) in enumerate(all_srv, start=1):
        rem, expiry = format_remaining_time(srv.get("expiry"))
        status = "✅ نشط" if rem is not None else "⛔ منتهي"
        uname = user.get("username", "—")
        sname = srv.get("panel_username", "—")
        lines.append(
            f"#{n} {status}\n"
            f"👤 {esc(uname)} | 🆔 {uid}\n"
            f"🖥️ {esc(sname)}\n"
        )
        markup.add(types.InlineKeyboardButton(
            f"🗑️ حذف {sname[:20]}",
            callback_data=f"owner_del_{uid}_{idx}"
        ))
    safe_send(chat_id, "\n".join(lines), reply_markup=markup)

def show_leaderboard(chat_id, viewer_id):
    items = [
        (uid_k, d) for uid_k, d in registered_users.items()
        if not d.get("banned") and not d.get("is_bot") and d.get("total_referrals", 0) > 0
    ]
    items.sort(key=lambda x: (-x[1].get("total_referrals", 0), -x[1].get("points", 0)))
    if not items:
        safe_send(chat_id, "🏆 لوحة المتصدرين\n\n📭 لا يوجد محيلون بعد!")
        return
    medals = {1: "🥇", 2: "🥈", 3: "🥉"}
    lines = ["🏆 لوحة المتصدرين", ""]
    for idx, (uid_k, d) in enumerate(items[:10], start=1):
        rank_icon = medals.get(idx, f"{idx}.")
        name = d.get("username") or f"User{uid_k[-4:]}"
        name = esc(str(name))[:20]
        refs = d.get("total_referrals", 0)
        pts = d.get("points", 0)
        srv = d.get("servers_created", 0)
        lines.append(f"{rank_icon} {name}\n   👥 {refs} | ⭐ {pts} | 🖥️ {srv}")
    viewer_uid = str(viewer_id)
    lines.append("")
    viewer_rank = None
    for idx, (uid_k, _) in enumerate(items, start=1):
        if uid_k == viewer_uid:
            viewer_rank = idx
            break
    if viewer_rank:
        vd = registered_users[viewer_uid]
        lines.append(f"📍 ترتيبك: #{viewer_rank}")
    else:
        lines.append("📍 لم تُحِل أي شخص بعد!")
    safe_send(chat_id, "\n".join(lines))

# ==================== خدمة العملاء ====================
def create_support_ticket(user_id, username, message_text):
    global next_support_ticket_id
    ticket = {
        "id": next_support_ticket_id,
        "user_id": int(user_id),
        "username": username or "",
        "message": message_text,
        "status": "open",
        "created_at": datetime.now().isoformat(),
        "reply": None,
        "replied_at": None,
    }
    support_tickets.append(ticket)
    next_support_ticket_id += 1
    return ticket

def get_ticket(ticket_id):
    for t in support_tickets:
        if int(t.get("id", 0)) == int(ticket_id):
            return t
    return None

def build_support_ticket_markup(ticket_id, user_id):
    m = types.InlineKeyboardMarkup(row_width=2)
    m.add(
        types.InlineKeyboardButton("💬 رد", callback_data=f"suprep_{ticket_id}_{user_id}"),
        types.InlineKeyboardButton("📁 أرشيف", callback_data=f"suparc_{ticket_id}")
    )
    return m

def send_ticket_to_owner(ticket):
    text = (
        "🛎️ رسالة جديدة من دعم العملاء\n\n"
        f"🎫 رقم التذكرة: #{ticket['id']}\n"
        f"👤 المستخدم: {esc(ticket.get('username') or ticket.get('user_id'))}\n"
        f"🆔 ID: {ticket.get('user_id')}\n"
        f"🕒 الوقت: {esc(ticket.get('created_at', '')[:19].replace('T', ' '))}\n\n"
        f"📝 الرسالة:\n{esc(ticket.get('message'))}"
    )
    safe_send(OWNER_ID, text, reply_markup=build_support_ticket_markup(ticket["id"], ticket["user_id"]))

def show_open_support(chat_id):
    opened = [t for t in support_tickets if t.get("status") in ("open", "replied")]
    if not opened:
        safe_send(chat_id, "💬 لا توجد رسائل دعم مفتوحة.")
        return
    for t in opened[-20:]:
        text = (
            f"🎫 #{t['id']} | 👤 {esc(t.get('username') or t.get('user_id'))}\n"
            f"🆔 ID: {t.get('user_id')}\n"
            f"📌 الحالة: {esc(t.get('status'))}\n"
            f"📝 {esc((t.get('message') or '')[:200])}\n"
        )
        safe_send(chat_id, text, reply_markup=build_support_ticket_markup(t["id"], t["user_id"]))

def process_owner_reply(message, ticket_id, user_id):
    if message.from_user.id != OWNER_ID:
        return
    if not message.text:
        safe_send(message.chat.id, "❌ يجب إرسال رد نصي.")
        return
    reply_text = message.text.strip()
    ticket = get_ticket(ticket_id)
    if not ticket:
        safe_send(message.chat.id, "❌ التذكرة غير موجودة.")
        return
    ticket["reply"] = reply_text
    ticket["replied_at"] = datetime.now().isoformat()
    ticket["status"] = "replied"

    try:
        safe_send(int(user_id), tr(int(user_id), "support_reply_received", message=esc(reply_text)))
        safe_send(message.chat.id, f"✅ تم إرسال الرد للمستخدم {user_id}")
    except Exception as e:
        safe_send(message.chat.id, f"❌ فشل الإرسال: {esc(str(e))}")

# ==================== الإذاعة ====================
def send_broadcast(message):
    if message.from_user.id != OWNER_ID:
        return
    success = failed = 0
    header = "📢 رسالة من الإدارة\n\n"
    for user_id in list(registered_users.keys()):
        if registered_users[user_id].get("is_bot"):
            continue
        try:
            target = int(user_id)
            ctype = message.content_type
            sent = None
            if ctype == "text":
                sent = safe_send(target, header + esc(message.text))
            elif ctype == "photo":
                cap = (header + esc(message.caption)) if message.caption else header.strip()
                try:
                    sent = bot.send_photo(target, message.photo[-1].file_id, caption=cap, parse_mode="HTML")
                except:
                    sent = bot.send_photo(target, message.photo[-1].file_id, caption=message.caption or "")
            elif ctype == "video":
                cap = (header + esc(message.caption)) if message.caption else header.strip()
                try:
                    sent = bot.send_video(target, message.video.file_id, caption=cap, parse_mode="HTML")
                except:
                    sent = bot.send_video(target, message.video.file_id, caption=message.caption or "")
            else:
                try:
                    sent = bot.forward_message(target, message.chat.id, message.message_id)
                except:
                    sent = None
            if sent:
                success += 1
            else:
                failed += 1
        except Exception as e:
            failed += 1
        time.sleep(0.05)
    safe_send(message.chat.id, f"📊 نتائج الإذاعة\n\n✅ نجح: {success}\n❌ فشل: {failed}")

# ==================== هاندلرز نــقــاط المالك ====================
def process_add_points_owner(message):
    if message.from_user.id != OWNER_ID:
        return
    try:
        parts = message.text.split()
        if len(parts) != 2:
            safe_send(message.chat.id, "❌ صيغة خاطئة. مثال: 123456789 10")
            return
        uid_k = parts[0]
        pts = int(parts[1])
        if pts <= 0:
            safe_send(message.chat.id, "❌ يجب أن يكون الرقم موجباً")
            return
        ok, new_val = adjust_points(uid_k, pts)
        if ok:
            safe_send(message.chat.id,
                f"✅ تمت إضافة {pts} نقطة\n👤 {esc(uid_k)}\n⭐ الرصيد: {new_val}")
            try:
                safe_send(int(uid_k), f"🎁 تمت إضافة {pts} نقطة\n⭐ رصــيــدك: {new_val}")
            except:
                pass
        else:
            safe_send(message.chat.id, "❌ المستخدم غير موجود")
    except Exception as e:
        safe_send(message.chat.id, f"❌ خطأ: {esc(str(e))}")

def process_reduce_points_owner(message):
    if message.from_user.id != OWNER_ID:
        return
    try:
        parts = message.text.split()
        if len(parts) != 2:
            safe_send(message.chat.id, "❌ صيغة خاطئة. مثال: 123456789 5")
            return
        uid_k = parts[0]
        pts = int(parts[1])
        if pts <= 0:
            safe_send(message.chat.id, "❌ يجب أن يكون الرقم موجباً")
            return
        ok, new_val = adjust_points(uid_k, -pts)
        if ok:
            safe_send(message.chat.id,
                f"✅ تم خصم {pts} نقطة\n👤 {esc(uid_k)}\n⭐ الرصيد: {new_val}")
            try:
                safe_send(int(uid_k), f"⚠️ تم خصم {pts} نقطة\n⭐ رصــيــدك: {new_val}")
            except:
                pass
        else:
            safe_send(message.chat.id, "❌ المستخدم غير موجود")
    except Exception as e:
        safe_send(message.chat.id, f"❌ خطأ: {esc(str(e))}")

def process_edit_points(message):
    if message.from_user.id != OWNER_ID:
        return
    try:
        parts = message.text.split()
        uid_k = parts[0]
        pts = int(parts[1])
        if uid_k in registered_users:
            registered_users[uid_k]["points"] = max(0, pts)
            safe_send(message.chat.id, f"✅ نــقــاط {esc(uid_k)} = {max(0, pts)}")
            try:
                safe_send(int(uid_k), f"⚙️ تم تعديل رصــيــدك\n⭐ رصــيــدك: {max(0, pts)} نقطة")
            except:
                pass
        else:
            safe_send(message.chat.id, "❌ المستخدم غير موجود")
    except:
        safe_send(message.chat.id, "❌ صيغة خاطئة")

def process_edit_referral_points(message):
    if message.from_user.id != OWNER_ID:
        return
    global POINTS_PER_REFERRAL
    try:
        new_val = int(message.text.strip())
        if new_val <= 0:
            safe_send(message.chat.id, "❌ يجب أن يكون موجباً")
            return
        old = POINTS_PER_REFERRAL
        POINTS_PER_REFERRAL = new_val
        safe_send(message.chat.id, f"✅ تم التحديث\n📊 القديم: {old}\n🆕 الجديد: {new_val}")
    except Exception as e:
        safe_send(message.chat.id, f"❌ خطأ: {esc(str(e))}")

def process_edit_points_per_day(message):
    if message.from_user.id != OWNER_ID:
        return
    global POINTS_REQUIRED
    if not message.text or message.text.strip().startswith("/"):
        safe_send(message.chat.id, "❌ تم الإلغاء.")
        return
    try:
        new_val = int(message.text.strip())
        if new_val <= 0:
            safe_send(message.chat.id, "❌ يجب أن يكون الرقم موجباً")
            return
        old = POINTS_REQUIRED
        POINTS_REQUIRED = new_val
        with data_lock:
            save_data()
        safe_send(message.chat.id,
            f"✅ <b>تم تحديث سعر السيرفر!</b>\n\n"
            f"📊 القديم: <b>{old}</b> نقطة\n"
            f"🆕 الجديد: <b>{new_val}</b> نقطة لـ 30 يوم")
    except Exception as e:
        safe_send(message.chat.id, f"❌ خطأ: {esc(str(e))}")

def find_user_key(query):
    query = str(query).strip()
    if query.startswith("@"):
        query = query[1:]
    for uid_k, d in registered_users.items():
        username = str(d.get("username") or "")
        if username.startswith("@"):
            username_cmp = username[1:]
        else:
            username_cmp = username
        if uid_k == query or d.get("panel_username") == query or username == query or username_cmp == query:
            return uid_k
    return None

def toggle_ban_by_uid(uid_k):
    if uid_k not in registered_users:
        return None, None
    registered_users[uid_k]["banned"] = not registered_users[uid_k].get("banned", False)
    with data_lock:
        save_data()
    return registered_users[uid_k]["banned"], registered_users[uid_k]

def process_ban_user_only(message):
    if message.from_user.id != OWNER_ID:
        return
    uid_k = find_user_key(message.text.strip())
    if not uid_k:
        safe_send(message.chat.id, "❌ لم يُعثر على المستخدم")
        return
    if registered_users[uid_k].get("banned"):
        safe_send(message.chat.id, f"⚠️ المستخدم <code>{uid_k}</code> محظور مسبقاً")
        return
    registered_users[uid_k]["banned"] = True
    with data_lock:
        save_data()
    safe_send(message.chat.id, f"🚫 تم حظر المستخدم <code>{uid_k}</code> بنجاح")
    try:
        safe_send(int(uid_k), tr(uid_k, "banned"))
    except Exception:
        pass

def process_unban_user_only(message):
    if message.from_user.id != OWNER_ID:
        return
    uid_k = find_user_key(message.text.strip())
    if not uid_k:
        safe_send(message.chat.id, "❌ لم يُعثر على المستخدم")
        return
    if not registered_users[uid_k].get("banned"):
        safe_send(message.chat.id, f"⚠️ المستخدم <code>{uid_k}</code> غير محظور أصلاً")
        return
    registered_users[uid_k]["banned"] = False
    with data_lock:
        save_data()
    safe_send(message.chat.id, f"✅ تم فك حظر المستخدم <code>{uid_k}</code> بنجاح")
    try:
        safe_send(int(uid_k), "✅ تم رفع الحظر عن حسابك. يمكنك استخدام البوت الآن.")
    except Exception:
        pass

def _admin_delete_message(message):
    if message.from_user.id != OWNER_ID:
        return
    try:
        parts = message.text.strip().split()
        if len(parts) != 2:
            safe_send(message.chat.id, "❌ صيغة خاطئة. مثال: 123456789 987")
            return
        target_chat_id = int(parts[0])
        msg_id = int(parts[1])
        bot.delete_message(target_chat_id, msg_id)
        safe_send(message.chat.id, f"✅ تم حذف الرسالة {msg_id} من المحادثة {target_chat_id}")
    except Exception as e:
        safe_send(message.chat.id, f"❌ فشل الحذف: {esc(str(e))}")

def process_toggle_ban_user(message):
    if message.from_user.id != OWNER_ID:
        return
    uid_k = find_user_key(message.text.strip())
    if not uid_k:
        safe_send(message.chat.id, "❌ لم يُعثر على المستخدم")
        return
    new_state, user_data = toggle_ban_by_uid(uid_k)
    status = "محظور 🚫" if new_state else "نشط ✅"
    safe_send(message.chat.id, f"✅ تم تحديث حالة المستخدم <code>{uid_k}</code>\n🔒 الحالة الآن: {status}")
    try:
        if new_state:
            safe_send(int(uid_k), tr(uid_k, "banned"))
    except Exception:
        pass

def confirm_delete_user(message):
    if message.from_user.id != OWNER_ID:
        return
    query = message.text.strip()
    for uid_k, d in list(registered_users.items()):
        if uid_k == query or d.get("panel_username") == query or d.get("username") == query:
            for srv in d.get("servers", []):
                pname = srv.get("panel_username")
                if pname:
                    delete_user_on_panel(pname)
            code = d.get("referral_code")
            if code and code in referral_codes:
                del referral_codes[code]
            del registered_users[uid_k]
            safe_send(message.chat.id, f"✅ تم حذف: {esc(query)}")
            return
    safe_send(message.chat.id, "❌ لم يُعثر على المستخدم")

def search_user_info(message):
    if message.from_user.id != OWNER_ID:
        return
    query = message.text.strip()
    for uid_k, d in registered_users.items():
        if uid_k == query or d.get("panel_username") == query or d.get("username") == query:
            pts = d.get("points", 0)
            ref = d.get("total_referrals", 0)
            srv = d.get("servers_created", 0)
            active_n = count_active_servers(uid_k)
            banned = "🚫 محظور" if d.get("banned") else "✅ نشط"
            servers_lines = ""
            for i, s in enumerate(d.get("servers", []), start=1):
                rem, _ = format_remaining_time(s.get("expiry"))
                st = "✅" if rem else "⛔"
                servers_lines += f"\n  {i}. {st} {esc(s.get('panel_username', '—'))}"
            text = (
                "🔍 معلومات المستخدم\n\n"
                f"🆔 ID: <code>{uid_k}</code>\n"
                f"👤 الاسم: {esc(d.get('username', '—'))}\n"
                f"⭐ النــقــاط: {pts}\n"
                f"👥 الإحالات: {ref}\n"
                f"🖥️ الســيــرفــرات: {srv}\n"
                f"🟢 النشطة: {active_n}\n"
                f"🔒 الحالة: {banned}\n"
                f"\n📦 الســيــرفــرات:{servers_lines if servers_lines else ' لا يوجد'}"
            )
            markup = types.InlineKeyboardMarkup(row_width=2)
            markup.add(
                types.InlineKeyboardButton(
                    "🚫 حظر المستخدم",
                    callback_data=f"owner_ban_{uid_k}"
                ),
                types.InlineKeyboardButton(
                    "✅ فك الحظر",
                    callback_data=f"owner_unban_{uid_k}"
                )
            )
            for idx, s in enumerate(d.get("servers", [])):
                markup.add(types.InlineKeyboardButton(
                    f"🗑️ حذف {s.get('panel_username', '#'+str(idx+1))[:20]}",
                    callback_data=f"owner_del_{uid_k}_{idx}"
                ))
            safe_send(message.chat.id, text, reply_markup=markup)
            return
    safe_send(message.chat.id, "❌ لم يُعثر على المستخدم")

def process_add_force_sub(message):
    if message.from_user.id != OWNER_ID:
        return
    text_input = message.text.strip()
    # التحقق من الصيغة - يجب أن تكون @username
    if not text_input.startswith("@"):
        if re.match(r'^[a-zA-Z0-9_]+$', text_input):
            text_input = f"@{text_input}"
        else:
            safe_send(message.chat.id,
                "❌ صيغة غير صحيحة.\n\n"
                "يجب إرسال اليوزر بصيغة @username\n"
                "مثال: @M_s_261285")
            return
    ch = text_input
    if ch in force_sub_channels:
        safe_send(message.chat.id, "❌ القناة موجودة مسبقاً.")
        return
    try:
        bot.get_chat(ch)
    except Exception as e:
        safe_send(message.chat.id, f"⚠️ تحذير: لم أتمكن من الوصول للقناة ({esc(str(e))})")
    force_sub_channels.append(ch)
    safe_send(message.chat.id, f"✅ تمت إضافة القناة: {esc(ch)}")

def process_remove_force_sub(message):
    if message.from_user.id != OWNER_ID:
        return
    ch = normalize_channel_ref(message.text)
    if ch in force_sub_channels:
        force_sub_channels.remove(ch)
        safe_send(message.chat.id, f"✅ تم حذف القناة: {esc(ch)}")
    else:
        safe_send(message.chat.id, "❌ القناة غير موجودة في القائمة.")

# ==================== نظام كود النــقــاط ====================
def process_redeem_code(message):
    user_id = message.from_user.id
    lang = get_user_lang(user_id) or "ar"
    code = message.text.strip()

    if code.startswith("/cancel") or code == "cancel":
        safe_send(message.chat.id, "❌ تم إلغاء العملية.")
        return

    if code.startswith("/"):
        return

    if code not in point_codes:
        safe_send(message.chat.id, T["code_not_found"][lang])
        return

    code_data = point_codes[code]

    if code_data["used_count"] >= code_data["max_uses"]:
        safe_send(message.chat.id, T["code_expired"][lang])
        return

    if str(user_id) in code_data["users"]:
        safe_send(message.chat.id, T["code_already_used"][lang])
        return

    points_to_add = code_data["points"]
    ensure_user_exists(user_id)
    add_points(user_id, points_to_add)

    code_data["used_count"] += 1
    code_data["users"].append(str(user_id))

    safe_send(message.chat.id, T["code_success"][lang].format(points=points_to_add))

    try:
        remaining = code_data["max_uses"] - code_data["used_count"]
        user_info = registered_users.get(str(user_id), {})
        u_name = esc(user_info.get("username") or message.from_user.first_name or str(user_id))
        owner_msg = (
            "🔔 <b>استرداد كود</b>\n\n"
            f"👤 المستخدم: {u_name} (<code>{user_id}</code>)\n"
            f"🎟️ الكود: <code>{code}</code>\n"
            f"💰 النــقــاط: {points_to_add}\n"
            f"📉 المتبقي: {remaining}"
        )
        safe_send(OWNER_ID, owner_msg)
    except Exception as e:
        logger.error(f"Error notifying owner about code: {e}")

def create_point_code_start(call):
    msg = safe_send(call.message.chat.id, "🎟️ أرسل اسم الكود (مثال: RAMADAN2024)", reply_markup=types.ForceReply(selective=True))
    if msg:
        bot.register_next_step_handler(msg, process_admin_code_name)

def process_admin_code_name(message):
    if message.text.startswith("/"): return
    code_name = message.text.strip()
    msg = safe_send(message.chat.id, f"🔢 الكود: {code_name}\nأرسل عدد النــقــاط", reply_markup=types.ForceReply(selective=True))
    if msg:
        bot.register_next_step_handler(msg, process_admin_code_points, code_name)

def process_admin_code_points(message, code_name):
    try:
        pts = int(message.text.strip())
        msg = safe_send(message.chat.id, f"🔢 الكود: {code_name}\n💰 النــقــاط: {pts}\nأرسل عدد الاستخدامات المسموح", reply_markup=types.ForceReply(selective=True))
        if msg:
            bot.register_next_step_handler(msg, process_admin_code_users, code_name, pts)
    except ValueError:
        safe_send(message.chat.id, "❌ يرجى إرسال رقم صحيح.")

def process_admin_code_users(message, code_name, pts):
    try:
        max_u = int(message.text.strip())
        point_codes[code_name] = {
            "points": pts,
            "max_uses": max_u,
            "used_count": 0,
            "users": [],
            "created_at": datetime.now().isoformat()
        }
        text = (
            "✅ تم إنشاء كود النــقــاط!\n\n"
            f"🎟️ الكود: <code>{code_name}</code>\n"
            f"💰 النــقــاط: {pts}\n"
            f"👥 عدد الاستخدامات: {max_u}\n"
        )
        safe_send(message.chat.id, text)
    except ValueError:
        safe_send(message.chat.id, "❌ يرجى إرسال رقم صحيح.")

def list_point_codes_for_owner(chat_id, edit=False, message_id=None):
    if not point_codes:
        text = "❌ لا توجد أكواد نشطة."
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("⬅️ رجوع", callback_data="refresh_panel"))
        if edit:
            safe_edit(chat_id, message_id, text, reply_markup=markup)
        else:
            safe_send(chat_id, text, reply_markup=markup)
        return

    markup = types.InlineKeyboardMarkup(row_width=1)
    text = "🎫 <b>قائمة الأكواد النشطة:</b>\n\n"

    for code, data in point_codes.items():
        rem = data["max_uses"] - data["used_count"]
        text += (
            f"🎟️ الكود: <code>{code}</code>\n"
            f"💰 النــقــاط: {data['points']}\n"
            f"📊 الاستخدام: {data['used_count']}/{data['max_uses']} (المتبقي: {rem})\n"
            "------------------------\n"
        )
        markup.add(types.InlineKeyboardButton(f"🗑️ حذف: {code}", callback_data=f"del_code_{code}"))

    markup.add(types.InlineKeyboardButton("⬅️ رجوع", callback_data="refresh_panel"))

    if edit:
        safe_edit(chat_id, message_id, text, reply_markup=markup)
    else:
        safe_send(chat_id, text, reply_markup=markup)

# ==================== مدفوعات النجوم ====================
def send_stars_invoice(chat_id, user_id, stars_amount):
    stars_amount = int(stars_amount)
    package = next((pkg for pkg in STAR_PACKAGES if int(pkg["stars"]) == stars_amount), None)
    if not package:
        safe_send(chat_id, "❌ الباقة غير صالحة.")
        return False
    points = int(package["points"])
    days = points // POINTS_REQUIRED if POINTS_REQUIRED > 0 else 0
    payload = json.dumps({
        "type": STAR_INVOICE_PREFIX,
        "user_id": int(user_id),
        "stars": stars_amount,
        "points": points,
        "days": days
    }, ensure_ascii=False)
    try:
        bot.send_invoice(
            chat_id,
            title="شراء نــقــاط بالنجوم",
            description=f"ستحصل على {points} نقطة مقابل {stars_amount} نجمة.",
            invoice_payload=payload,
            provider_token=TELEGRAM_STARS_PROVIDER_TOKEN or "",
            currency="XTR",
            prices=[types.LabeledPrice(label=f"{points} نقطة", amount=stars_amount)],
            start_parameter=f"stars-{stars_amount}"
        )
        return True
    except Exception as e:
        logger.error(f"[STARS INVOICE] {e}")
        safe_send(chat_id, "❌ تعذر إرسال فاتورة النجوم.")
        return False

def send_stars_shop(chat_id):
    packages_lines = []
    for stars, points, eqv in get_star_packages():
        packages_lines.append(f"• {stars} نجمة = {points} نقطة • {eqv}")
    text_msg = (
        "💫 شراء النــقــاط بالنجوم\n\n"
        "اشحن نــقــاطك مباشرة باستخدام Telegram Stars.\n\n"
        "الباقات الحالية:\n"
        + "\n".join(packages_lines) + "\n\n"
        + f"📌 كل {POINTS_REQUIRED} نقطة = يــوم واحد."
    )
    safe_send(chat_id, text_msg, reply_markup=build_stars_shop_markup())

@bot.pre_checkout_query_handler(func=lambda q: True)
def process_pre_checkout_query(pre_checkout_query):
    try:
        payload = json.loads(pre_checkout_query.invoice_payload)
        if payload.get("type") != STAR_INVOICE_PREFIX:
            bot.answer_pre_checkout_query(pre_checkout_query.id, ok=False, error_message="فاتورة غير معروفة")
            return
        bot.answer_pre_checkout_query(pre_checkout_query.id, ok=True)
    except Exception as e:
        logger.error(f"[PRE CHECKOUT] {e}")
        bot.answer_pre_checkout_query(pre_checkout_query.id, ok=False, error_message="تعذر التحقق")

@bot.message_handler(content_types=["successful_payment"])
def handle_successful_payment(message):
    payment = message.successful_payment
    try:
        payload = json.loads(payment.invoice_payload)
    except Exception:
        return
    if payload.get("type") != STAR_INVOICE_PREFIX:
        return
    charge_id = getattr(payment, "telegram_payment_charge_id", None) or getattr(payment, "provider_payment_charge_id", None)
    if charge_id and charge_id in processed_star_charge_ids:
        return

    user_id = message.from_user.id
    ensure_user_exists(user_id, message.from_user.username or str(user_id))

    days = int(payload.get("days", 0))
    points = int(payload.get("points", 0))
    stars = int(getattr(payment, "total_amount", 0) or payload.get("stars", 0))

    if points <= 0:
        return

    add_points(user_id, points)
    uid = str(user_id)
    registered_users[uid]["stars_spent"] = registered_users[uid].get("stars_spent", 0) + stars
    registered_users[uid]["paid_points"] = registered_users[uid].get("paid_points", 0) + points
    registered_users[uid]["successful_payments"] = registered_users[uid].get("successful_payments", 0) + 1
    if charge_id:
        processed_star_charge_ids.append(charge_id)

    safe_send(message.chat.id,
        "✅ تم الدفع بنجاح\n\n"
        f"💫 المدفوع: {stars} نجمة\n"
        f"⭐ النــقــاط المضافة: {points} نقطة\n"
        f"⏳ تكفي لمدة: {format_days_label(days)}\n"
        f"💰 رصــيــدك الحالي: {get_points(user_id)} نقطة")
    with data_lock:
        save_data()

    try:
        uname = esc(message.from_user.username or message.from_user.first_name or str(user_id))
        safe_send(OWNER_ID,
            "💸 شراء جديد بالنجوم\n\n"
            f"👤 {uname}\n"
            f"🆔 ID: {user_id}\n"
            f"💫 النجوم: {stars}\n"
            f"⭐ النــقــاط: {points}")
    except Exception as e:
        logger.warning(f"owner payment notify failed: {e}")

# ==================== الحضور اليــومي ====================
@bot.message_handler(func=lambda m: m.text in btn_all("daily_checkin"))
@maintenance_check
@banned_check
@subscription_check
@language_check
def daily_checkin_handler(message):
    user_id = message.from_user.id
    uid = str(user_id)
    ensure_user_exists(user_id, message.from_user.username)
    today = datetime.now().date().isoformat()
    last = registered_users[uid].get("last_checkin")
    if last == today:
        safe_send(message.chat.id,
            "⏳ لقد سجّلت حضورك اليــوم بالفعل!\n\n"
            "🔄 عُد غداً للحصول على نــقــاطك اليــومية.\n"
            f"💰 رصــيــدك الحالي: {get_points(user_id)} نقطة")
        return
    registered_users[uid]["last_checkin"] = today
    add_points(user_id, DAILY_CHECKIN_POINTS)
    with data_lock:
        save_data()
    safe_send(message.chat.id,
        "✅ تم تسجيل حضورك اليــوم!\n\n"
        f"🎁 حصلت على {DAILY_CHECKIN_POINTS} نقطة\n"
        f"💰 رصــيــدك الآن: {get_points(user_id)} نقطة\n\n"
        "🔄 عُد غداً للمزيد من النــقــاط!")

# ==================== تمديد الســيــرفــر (Callback) ====================
def handle_extend_server(call):
    cid = call.message.chat.id
    user_id = call.from_user.id
    uid = str(user_id)
    ensure_user_exists(user_id)
    active_servers = get_active_servers(user_id)
    if not active_servers:
        safe_send(cid, "❌ ليس لديك ســيــرفــرات نشطة لتمديدها.")
        return
    points = get_points(user_id)
    max_ext = get_max_days_for_points(points)
    if max_ext <= 0:
        safe_send(cid,
            f"❌ نــقــاطك غير كافية للتمديد.\n\n"
            f"⭐ رصــيــدك: {points} نقطة\n"
            f"🎯 المطلوب: {POINTS_REQUIRED} نقطة لكل يــوم")
        return
    markup = types.InlineKeyboardMarkup(row_width=1)
    for idx, srv, rem, expiry in active_servers:
        days_rem = rem[0] if rem else 0
        name = esc(srv.get("panel_username", "—"))
        markup.add(types.InlineKeyboardButton(
            f"🖥️ {name} — متبقي {days_rem} يــوم",
            callback_data=f"extend_pick_{idx}"
        ))
    safe_send(cid,
        f"🔄 تمديد ســيــرفــر\n\n"
        f"⭐ رصــيــدك: {points} نقطة\n"
        f"📆 يمكنك التمديد حتى {max_ext} يــوم\n\n"
        "اختر الســيــرفــر الذي تريد تمديده",
        reply_markup=markup)

def handle_extend_pick(call, srv_idx):
    cid = call.message.chat.id
    user_id = call.from_user.id
    uid = str(user_id)
    servers = get_user_servers(user_id)
    if srv_idx >= len(servers):
        safe_send(cid, "❌ الســيــرفــر غير موجود.")
        return
    srv = servers[srv_idx]
    points = get_points(user_id)
    max_ext = get_max_days_for_points(points)
    name = esc(srv.get("panel_username", "—"))
    msg = safe_send(cid,
        f"🔄 تمديد ســيــرفــر: <code>{name}</code>\n\n"
        f"⭐ رصــيــدك: {points} نقطة\n"
        f"📆 يمكنك التمديد حتى {max_ext} يــوم\n\n"
        "كم يــوماً تريد التمديد؟ (أرسل رقماً)")
    if msg:
        bot.register_next_step_handler(msg, _process_extend_days, srv_idx)

def _process_extend_days(message, srv_idx):
    cid = message.chat.id
    user_id = message.from_user.id
    uid = str(user_id)
    if not message.text or message.text.startswith("/"):
        safe_send(cid, "❌ تم الإلغاء.")
        return
    try:
        days = int(message.text.strip())
    except ValueError:
        safe_send(cid, "❌ أرسل رقماً صحيحاً.")
        return
    servers = get_user_servers(user_id)
    if srv_idx < 0 or srv_idx >= len(servers):
        safe_send(cid, "❌ الســيــرفــر غير موجود.")
        return
    cost = calculate_points_for_days(days)
    points = get_points(user_id)
    max_ext = get_max_days_for_points(points)
    if days < 1 or days > MAX_SERVER_DAYS:
        safe_send(cid, f"❌ أرسل رقماً من 1 إلى {MAX_SERVER_DAYS} يــوم.")
        return
    if days > max_ext:
        safe_send(cid,
            f"❌ نــقــاطك غير كافية.\n\n"
            f"⭐ رصــيــدك: {points}\n"
            f"🎯 المطلوب: {cost} نقطة\n"
            f"📆 يمكنك حتى {max_ext} يــوم فقط")
        return
    srv = registered_users[uid]["servers"][srv_idx]
    try:
        old_expiry = datetime.fromisoformat(srv["expiry"])
    except Exception:
        old_expiry = datetime.now()
    new_expiry = max(old_expiry, datetime.now()) + timedelta(days=days)
    registered_users[uid]["servers"][srv_idx]["expiry"] = new_expiry.isoformat()
    registered_users[uid]["expiry"] = new_expiry.isoformat()
    add_points(user_id, -cost)
    with data_lock:
        save_data()
    safe_send(cid,
        f"✅ تم تمديد الســيــرفــر بنجاح!\n\n"
        f"🖥️ الســيــرفــر: <code>{esc(srv.get('panel_username', '—'))}</code>\n"
        f"📅 ينتهي في: {new_expiry.strftime('%Y-%m-%d')}\n"
        f"💸 خُصم: {cost} نقطة\n"
        f"💰 رصــيــدك المتبقي: {get_points(user_id)} نقطة")

# ==================== إشعارات انتهاء الســيــرفــر ====================
def expiry_notification_loop():
    """إشعار المستخدمين قبل 3 أيام وقبل 24 ساعة من انتهاء ســيــرفــراتهم"""
    while True:
        time.sleep(3600)  # كل ساعة
        now = datetime.now()
        for uid_k, d in list(registered_users.items()):
            if d.get("banned") or d.get("is_bot"):
                continue
            for idx, srv in enumerate(d.get("servers", [])):
                try:
                    expiry = datetime.fromisoformat(srv["expiry"])
                    remaining_hours = (expiry - now).total_seconds() / 3600
                    srv_name = esc(srv.get("panel_username", "—"))
                    server_key = f"{uid_k}_{idx}_{srv.get('expiry','')}"

                    # إشعار 24 ساعة فقط
                    if 22 < remaining_hours <= 26:
                        notified_1d = d.setdefault("expiry_notified_1d", [])
                        if server_key not in notified_1d:
                            notified_1d.append(server_key)
                            try:
                                markup_notif = types.InlineKeyboardMarkup()
                                markup_notif.add(types.InlineKeyboardButton(
                                    "🔄 تمديد الســيــرفــر", callback_data="extend_server_cb"))
                                safe_send(int(uid_k),
                                    f"🚨 تنبيه أخير: ســيــرفــرك سينتهي خلال 24 ساعة!\n\n"
                                    f"🖥️ الســيــرفــر: <code>{srv_name}</code>\n"
                                    f"📅 تاريخ الانتهاء: {expiry.strftime('%Y-%m-%d %H:%M')}\n\n"
                                    "⚡ جدّد الآن قبل فوات الأوان!",
                                    reply_markup=markup_notif)
                            except Exception:
                                pass
                except Exception:
                    continue
        with data_lock:
            save_data()

# ==================== التقرير اليــومي للمالك ====================
def daily_report_loop():
    """إرسال تقرير يــومي للمالك كل 24 ساعة"""
    while True:
        # انتظر حتى الساعة 9 صباحاً
        now = datetime.now()
        next_run = now.replace(hour=9, minute=0, second=0, microsecond=0)
        if now >= next_run:
            next_run += timedelta(days=1)
        time.sleep((next_run - datetime.now()).total_seconds())

        try:
            today = datetime.now().date()
            yesterday = today - timedelta(days=1)
            new_today = sum(1 for d in registered_users.values()
                          if d.get("created", "")[:10] == today.isoformat())
            new_yesterday = sum(1 for d in registered_users.values()
                              if d.get("created", "")[:10] == yesterday.isoformat())
            total_users = len(registered_users)
            total_servers = sum(len(d.get("servers", [])) for d in registered_users.values())
            active_servers = sum(
                sum(1 for s in d.get("servers", [])
                    if format_remaining_time(s.get("expiry"))[0] is not None)
                for d in registered_users.values()
            )
            total_stars = sum(d.get("stars_spent", 0) for d in registered_users.values())
            safe_send(OWNER_ID,
                f"📊 التقرير اليــومي — {today.isoformat()}\n\n"
                f"👥 إجمالي المستخدمين: {total_users}\n"
                f"🆕 مستخدمون جدد اليــوم: {new_today}\n"
                f"📅 مستخدمون أمس: {new_yesterday}\n\n"
                f"🖥️ إجمالي الســيــرفــرات: {total_servers}\n"
                f"🟢 ســيــرفــرات نشطة: {active_servers}\n\n"
                f"⭐ إجمالي النجوم المنفقة: {total_stars}\n"
                f"🚫 محظورون: {len(blocked_users)}")
        except Exception as e:
            logger.warning(f"فشل التقرير اليــومي: {e}")

# ==================== نظام الردود التلقائية ====================
@bot.message_handler(func=lambda m: m.text and any(
    kw.lower() in m.text.lower() for kw in AUTO_REPLIES.keys()
) and m.from_user.id != OWNER_ID)
def auto_reply_handler(message):
    if message.text in (btn for btns in [
        list(BTN[k].values()) for k in BTN
    ] for btn in btns):
        return
    for kw, reply in AUTO_REPLIES.items():
        if kw.lower() in message.text.lower():
            safe_send(message.chat.id, f"🤖 {esc(reply)}")
            return

# ==================== نظام التحذيرات ====================
def warn_user(user_id, reason=""):
    uid = str(user_id)
    if uid not in registered_users:
        return False, 0
    registered_users[uid]["warnings"] = registered_users[uid].get("warnings", 0) + 1
    count = registered_users[uid]["warnings"]
    try:
        safe_send(user_id,
            f"⚠️ تحذير #{count} من المالك\n\n"
            f"{'📝 السبب: ' + esc(reason) + chr(10) if reason else ''}"
            f"⚠️ عند الوصول لـ 3 تحذيرات سيتم حظر حسابك.")
    except Exception:
        pass
    if count >= 3:
        registered_users[uid]["banned"] = True
    with data_lock:
        save_data()
    return True, count

def send_channel_notification(text):
    """إرسال إشعار لقناة الإشعارات إذا تم ضبطها"""
    if NOTIFICATION_CHANNEL:
        try:
            bot.send_message(NOTIFICATION_CHANNEL, text, parse_mode="HTML")
        except Exception as e:
            logger.warning(f"فشل إرسال إشعار للقناة: {e}")

# ==================== تصدير البيانات CSV ====================
def export_users_csv():
    import io
    import csv as csv_lib
    output = io.StringIO()
    writer = csv_lib.writer(output)
    writer.writerow(["ID", "Username", "Points", "Referrals", "Servers", "Stars_Spent", "Banned", "Created"])
    for uid_k, d in registered_users.items():
        writer.writerow([
            uid_k,
            d.get("username", ""),
            d.get("points", 0),
            d.get("total_referrals", 0),
            len(d.get("servers", [])),
            d.get("stars_spent", 0),
            d.get("banned", False),
            d.get("created", "")[:10],
        ])
    return output.getvalue().encode("utf-8-sig")

# ==================== اكتشاف حظر البوت ====================
@bot.my_chat_member_handler()
def handle_chat_member_update(update):
    global total_blocked
    try:
        new_status = update.new_chat_member.status
        old_status = update.old_chat_member.status
        from_user = update.from_user
        uid = str(from_user.id)

        if from_user.id == OWNER_ID:
            return

        # المستخدم حظر البوت
        if new_status == "kicked" and old_status in ("member", "restricted", "left", "creator", "administrator"):
            blocked_users.add(from_user.id)
            total_blocked = len(blocked_users)
            first_name = esc(from_user.first_name or "—")
            username_raw = from_user.username
            youser = f"@{esc(username_raw)}" if username_raw else "—"
            try:
                safe_send(OWNER_ID,
                    "🚫 قام أحد الأعضاء بحظر البوت الخاص بك\n\n"
                    "👤 معلومات العضو:\n"
                    f"• الاسم: {first_name}\n"
                    f"• المعرف: <code>{uid}</code>\n"
                    f"• اليوزر: {youser}\n\n"
                    f"📊 إجمالي الحظر: {total_blocked}"
                )
            except Exception as e:
                logger.warning(f"فشل إشعار المالك بالحظر: {e}")
            with data_lock:
                save_data()

        # المستخدم رفع الحظر عن البوت
        elif old_status == "kicked" and new_status in ("member", "left"):
            blocked_users.discard(from_user.id)
            total_blocked = len(blocked_users)
            with data_lock:
                save_data()
    except Exception as e:
        logger.warning(f"[CHAT_MEMBER_UPDATE] {e}")

# ==================== تنظيف المنتهية ====================
def cleanup_expired_servers():
    # الســيــرفــرات لا تُحذف تلقائياً — الحذف يدوي فقط
    while True:
        time.sleep(24 * 3600)
        logger.info("[CLEANUP] الحذف التلقائي معطّل")

# ==================== Callbacks ====================
@bot.callback_query_handler(func=lambda call: True)
def handle_callback(call):
    global TUTORIAL_VIDEO_URL, TUTORIAL_VIDEO_FILE_ID, maintenance_mode, force_subscription_enabled
    cid = call.message.chat.id
    safe_answer_callback(call.id)

    # ===== الكابتشا =====
    if call.data.startswith("captcha_"):
        parts = call.data.split("_", 2)
        if len(parts) == 3:
            _, target_uid_str, chosen_emoji = parts
            try:
                target_uid = int(target_uid_str)
            except:
                return
            if call.from_user.id != target_uid:
                safe_answer_callback(call.id, "❌ هذا الكابتشا ليس لك!", show_alert=True)
                return
            correct = captcha_pending.get(target_uid)
            if not correct:
                return
            if chosen_emoji == correct:
                captcha_passed_users.add(target_uid)
                del captcha_pending[target_uid]
                try:
                    bot.delete_message(cid, call.message.message_id)
                except:
                    pass
                safe_send(cid, "✅ تم التحقق بنجاح!")
                # الآن أكمل عملية البدء
                ensure_user_exists(target_uid,
                    call.from_user.username or call.from_user.first_name or str(target_uid))
                if not is_user_subscribed(target_uid):
                    require_subscription_message(cid, target_uid)
                    return
                finalize_pending_referral(target_uid, call.from_user)
                if not get_user_lang(target_uid):
                    send_language_selector(cid)
                    return
                fake_msg = type("M", (), {})()
                fake_msg.chat = call.message.chat
                fake_msg.from_user = call.from_user
                fake_msg.text = ""
                _show_welcome_and_menu(fake_msg)
            else:
                # خطأ - إعادة الكابتشا
                new_correct = random.choice(CAPTCHA_EMOJIS)
                captcha_pending[target_uid] = new_correct
                wrong_choices = [e for e in CAPTCHA_EMOJIS if e != new_correct]
                choices = random.sample(wrong_choices, min(4, len(wrong_choices)))
                choices.append(new_correct)
                random.shuffle(choices)
                markup = types.InlineKeyboardMarkup(row_width=3)
                buttons = [types.InlineKeyboardButton(e, callback_data=f"captcha_{target_uid}_{e}") for e in choices]
                markup.add(*buttons)
                try:
                    bot.edit_message_text(
                        f"❌ خطأ! حاول مرة أخرى.\n\nاضغط على: <b>{new_correct}</b>",
                        cid, call.message.message_id,
                        reply_markup=markup, parse_mode="HTML"
                    )
                except:
                    pass
        return

    # ===== اختيار اللغة =====
    if call.data.startswith("setlang_"):
        lang = call.data.split("_", 1)[1]
        if lang in LANGS:
            ensure_user_exists(call.from_user.id, call.from_user.username or call.from_user.first_name or str(call.from_user.id))
            set_user_lang(call.from_user.id, lang)
            safe_send(cid, T["language_saved"][lang])
            fake = type("M", (), {})()
            fake.chat = call.message.chat
            fake.from_user = call.from_user
            _show_welcome_and_menu(fake)
        return

    # ===== أزرار المالك =====
    if call.from_user.id == OWNER_ID:
        if call.data == "stats":
            total = len(registered_users)
            banned = sum(1 for u in registered_users.values() if u.get("banned"))
            active = 0
            saved = 0
            for uid in registered_users:
                active += count_active_servers(uid)
                saved += len(get_user_servers(uid))
            total_pts = sum(u.get("points", 0) for u in registered_users.values())
            total_ref = sum(u.get("total_referrals", 0) for u in registered_users.values())
            text = (
                "📊 إحصائيات البوت\n\n"
                f"👥 المستخدمين: {total}\n"
                f"🟢 ســيــرفــرات نشطة: {active}\n"
                f"📦 إجمالي الســيــرفــرات: {saved}\n"
                f"🚫 محظورون: {banned}\n"
                f"⭐ إجمالي النــقــاط: {total_pts}\n"
                f"🔗 إجمالي الإحالات: {total_ref}"
            )
            safe_send(cid, text)
            return

        elif call.data == "list_users":
            if not registered_users:
                safe_send(cid, "❌ لا يوجد مستخدمين")
                return
            lines = ["👥 آخر 20 مستخدم:\n"]
            for uid_k, d in list(registered_users.items())[-20:]:
                uname = esc(d.get("username") or "—")
                pts = d.get("points", 0)
                srv_count = len(d.get("servers", []))
                banned = "🚫" if d.get("banned") else "✅"
                lines.append(f"{banned} {uid_k} | {uname} | ⭐{pts} | 🖥️{srv_count}")
            lines.append(f"\n📊 الإجمالي: {len(registered_users)}")
            safe_send(cid, "\n".join(lines))
            return

        elif call.data == "list_servers":
            list_all_servers_for_owner(cid)
            return

        elif call.data == "show_top":
            show_leaderboard(cid, OWNER_ID)
            return

        elif call.data == "support_open":
            show_open_support(cid)
            return

        elif call.data == "broadcast":
            msg = safe_send(cid, "📢 أرسل رسالة الإذاعة الآن")
            if msg:
                bot.register_next_step_handler(msg, send_broadcast)
            return

        elif call.data == "toggle_maintenance":
            maintenance_mode = not maintenance_mode
            state = "مفعّل 🟢" if maintenance_mode else "معطّل 🔴"
            safe_send(cid, f"🔧 وضع الصيانة الآن: {state}")
            return

        elif call.data == "admin_cancel":
            bot.clear_step_handler_by_chat_id(cid)
            safe_send(cid, "❌ تم إلغاء العملية.")
            return

        elif call.data == "admin_add_pts_cb":
            msg = safe_send(cid, "➕ أرسل الـ ID للمستخدم لإضافة نقاط إليه:", reply_markup=admin_cancel_markup())
            if msg:
                bot.register_next_step_handler(msg, _admin_add_pts_step1)
            return

        elif call.data == "admin_edit_pts_cb":
            msg = safe_send(cid, "⚙️ أرسل الـ ID للمستخدم لتعديل نقاطه (تعيين قيمة محددة):", reply_markup=admin_cancel_markup())
            if msg:
                bot.register_next_step_handler(msg, _admin_edit_pts_direct_step1)
            return

        elif call.data == "edit_server_price":
            msg = safe_send(cid,
                f"💰 <b>تعديل سعر السيرفر</b>\n\n"
                f"📌 السعر الحالي: <b>{POINTS_REQUIRED}</b> نقطة لـ 30 يوم\n\n"
                "أرسل السعر الجديد بالنقاط:",
                reply_markup=admin_cancel_markup())
            if msg:
                bot.register_next_step_handler(msg, process_edit_points_per_day)
            return

        elif call.data == "delete_user":
            msg = safe_send(cid, "🗑️ أرسل معرف أو اسم المستخدم لحذفه")
            if msg:
                bot.register_next_step_handler(msg, confirm_delete_user)
            return

        elif call.data == "delete_server_owner":
            list_all_servers_for_owner(cid)
            return

        elif call.data.startswith("owner_toggle_ban_"):
            target_uid = call.data.replace("owner_toggle_ban_", "", 1)
            new_state, user_data = toggle_ban_by_uid(target_uid)
            if user_data is None:
                safe_answer_callback(call.id, "❌ المستخدم غير موجود", show_alert=True)
                return
            status = "محظور 🚫" if new_state else "نشط ✅"
            safe_answer_callback(call.id, f"تم التحديث: {status}", show_alert=True)
            safe_send(cid, f"✅ تم تحديث حالة المستخدم <code>{target_uid}</code>\n🔒 الحالة الآن: {status}")
            try:
                if new_state:
                    safe_send(int(target_uid), tr(target_uid, "banned"))
            except Exception:
                pass
            return

        elif call.data.startswith("owner_ban_"):
            target_uid = call.data.replace("owner_ban_", "", 1)
            if target_uid not in registered_users:
                safe_answer_callback(call.id, "❌ المستخدم غير موجود", show_alert=True)
                return
            if registered_users[target_uid].get("banned"):
                safe_answer_callback(call.id, "⚠️ المستخدم محظور مسبقاً", show_alert=True)
                return
            registered_users[target_uid]["banned"] = True
            with data_lock:
                save_data()
            safe_answer_callback(call.id, "🚫 تم حظر المستخدم", show_alert=True)
            safe_send(cid, f"🚫 تم حظر المستخدم <code>{target_uid}</code> بنجاح")
            try:
                safe_send(int(target_uid), tr(target_uid, "banned"))
            except Exception:
                pass
            return

        elif call.data.startswith("owner_unban_"):
            target_uid = call.data.replace("owner_unban_", "", 1)
            if target_uid not in registered_users:
                safe_answer_callback(call.id, "❌ المستخدم غير موجود", show_alert=True)
                return
            if not registered_users[target_uid].get("banned"):
                safe_answer_callback(call.id, "⚠️ المستخدم غير محظور أصلاً", show_alert=True)
                return
            registered_users[target_uid]["banned"] = False
            with data_lock:
                save_data()
            safe_answer_callback(call.id, "✅ تم فك حظر المستخدم", show_alert=True)
            safe_send(cid, f"✅ تم فك حظر المستخدم <code>{target_uid}</code> بنجاح")
            try:
                safe_send(int(target_uid), "✅ تم رفع الحظر عن حسابك. يمكنك استخدام البوت الآن.")
            except Exception:
                pass
            return

        elif call.data == "edit_referral_points":
            msg = safe_send(cid, f"🎯 الحالي: {POINTS_PER_REFERRAL}\nأرسل العدد الجديد")
            if msg:
                bot.register_next_step_handler(msg, process_edit_referral_points)
            return

        elif call.data == "edit_points_per_day":
            msg = safe_send(cid, f"💰 ســعــر 30 يــوم الــحــالــي: {POINTS_REQUIRED}\nأرســل الــســعــر الــجــديــد لـ 30 يــوم")
            if msg:
                bot.register_next_step_handler(msg, process_edit_points_per_day)
            return

        elif call.data == "search_user":
            msg = safe_send(cid, "🔍 أرسل معرف أو اسم المستخدم")
            if msg:
                bot.register_next_step_handler(msg, search_user_info)
            return

        elif call.data == "refresh_panel":
            send_panel(cid)
            return

        elif call.data == "sub_panel":
            send_force_sub_panel(cid)
            return

        elif call.data == "tutorial_video_panel":
            send_tutorial_video_panel(cid)
            return

        elif call.data == "set_tutorial_video":
            msg = safe_send(cid,
                "🎬 أرسل الرابط الجديد لفيديو الشرح (https://...)\n"
                f"📌 الحالي:\n<code>{esc(TUTORIAL_VIDEO_URL)}</code>")
            if msg:
                bot.register_next_step_handler(msg, process_set_tutorial_video)
            return

        elif call.data == "upload_tutorial_video":
            msg = safe_send(cid, "🎬 أرسل الآن فيديو الشرح كملف (فيديو فقط).")
            if msg:
                bot.register_next_step_handler(msg, process_upload_tutorial_video)
            return

        elif call.data == "reset_tutorial_video":
            TUTORIAL_VIDEO_URL = DEFAULT_TUTORIAL_VIDEO_URL
            TUTORIAL_VIDEO_FILE_ID = ""
            safe_answer_callback(call.id, "✅ تم إرجاع الرابط للافتراضي", show_alert=True)
            send_tutorial_video_panel(cid)
            return

        elif call.data == "clear_tutorial_file_id":
            TUTORIAL_VIDEO_FILE_ID = ""
            safe_answer_callback(call.id, "✅ تم مسح الـfile_id", show_alert=True)
            send_tutorial_video_panel(cid)
            return

        elif call.data == "preview_tutorial_video":
            safe_send_video_with_caption(cid, TUTORIAL_VIDEO_URL)
            return

        elif call.data == "create_point_code":
            create_point_code_start(call)
            return

        elif call.data == "manage_point_codes":
            list_point_codes_for_owner(cid)
            return

        elif call.data.startswith("del_code_"):
            code_to_del = call.data.replace("del_code_", "")
            if code_to_del in point_codes:
                del point_codes[code_to_del]
                safe_answer_callback(call.id, "✅ تم حذف الكود", show_alert=True)
                list_point_codes_for_owner(cid, edit=True, message_id=call.message.message_id)
            return

        elif call.data == "add_force_sub":
            msg = safe_send(cid, "➕ أرسل يوزر القناة مع @\nمثال: @M_s_261285")
            if msg:
                bot.register_next_step_handler(msg, process_add_force_sub)
            return

        elif call.data == "remove_force_sub":
            if not force_sub_channels:
                safe_send(cid, "❌ لا توجد قنوات.")
                return
            msg = safe_send(cid, "➖ أرسل يوزر القناة لحذفها")
            if msg:
                bot.register_next_step_handler(msg, process_remove_force_sub)
            return

        elif call.data == "toggle_force_sub":
            if not force_sub_channels and not force_subscription_enabled:
                safe_send(cid, "❌ أضف قناة واحدة على الأقل قبل التفعيل.")
                return
            force_subscription_enabled = not force_subscription_enabled
            state = "مفعّل 🟢" if force_subscription_enabled else "معطّل 🔴"
            safe_send(cid, f"📢 الاشتراك الإجباري: {state}")
            return

        elif call.data == "extend_server_cb":
            handle_extend_server(call)
            return

        elif call.data.startswith("extend_pick_"):
            try:
                srv_idx = int(call.data.split("_")[-1])
                handle_extend_pick(call, srv_idx)
            except Exception as e:
                safe_send(cid, f"❌ خطأ: {esc(str(e))}")
            return

        elif call.data.startswith("edit_pkg_"):
            try:
                pkg_index = int(call.data.split("_")[-1])
                if pkg_index < 0 or pkg_index >= len(STAR_PACKAGES):
                    safe_send(cid, "❌ الباقة غير موجودة")
                    return
                pkg = STAR_PACKAGES[pkg_index]
                msg = safe_send(cid,
                    f"✏️ تعديل الباقة #{pkg_index+1}\n\n"
                    f"الحالي: {pkg['stars']} نجمة = {pkg['points']} نقطة\n\n"
                    "أرسل السعر الجديد بالنجوم")
                if msg:
                    bot.register_next_step_handler(msg, process_edit_pkg_stars, pkg_index)
            except Exception as e:
                safe_send(cid, f"❌ خطأ: {esc(str(e))}")
            return

        elif call.data.startswith("owner_del_"):
            try:
                _, _, target_uid, idx = call.data.split("_", 3)
                idx = int(idx)
                ok, msg_text = delete_server_by_index(target_uid, idx)
                safe_send(cid, ("✅ " if ok else "❌ ") + msg_text)
                if ok:
                    try:
                        safe_send(int(target_uid), "⚠️ تم حذف أحد ســيــرفــراتك من قِبل المالك.")
                    except:
                        pass
            except Exception as e:
                safe_send(cid, f"❌ خطأ: {esc(str(e))}")
            return

        elif call.data.startswith("suprep_"):
            try:
                _, ticket_id, target_uid = call.data.split("_", 2)
                msg = safe_send(cid, T["support_reply_prompt"]["ar"])
                if msg:
                    bot.register_next_step_handler(msg, process_owner_reply, ticket_id, target_uid)
            except Exception as e:
                safe_send(cid, f"❌ خطأ: {esc(str(e))}")
            return

        elif call.data.startswith("suparc_"):
            try:
                ticket_id = int(call.data.split("_", 1)[1])
                t = get_ticket(ticket_id)
                if not t:
                    safe_send(cid, "❌ التذكرة غير موجودة.")
                    return
                t["status"] = "archived"
                safe_send(cid, f"📁 تم وضع التذكرة #{ticket_id} في الأرشيف.")
            except Exception as e:
                safe_send(cid, f"❌ خطأ: {esc(str(e))}")
            return

    # ===== أزرار المستخدمين =====
    if call.data == "show_my_points":
        user_id = call.from_user.id
        ensure_user_exists(user_id)
        user_data = registered_users.get(str(user_id), {})
        points = user_data.get("points", 0)
        total_ref = user_data.get("total_referrals", 0)
        max_days = get_max_days_for_points(points)
        code, referral_link = get_referral_link(user_id)
        markup = types.InlineKeyboardMarkup(row_width=1)
        markup.add(
            types.InlineKeyboardButton("💫 شراء نــقــاط بالنجوم", callback_data="open_stars_shop"),
            types.InlineKeyboardButton("📤 مشاركة رابط الإحــالــة",
                url=f"https://t.me/share/url?url={referral_link}&text=🔥 احصل على VPS مــجــانــي!")
        )
        text_msg = (
            "⭐ نــقــاطي والإحــالــة\n\n"
            f"💰 رصــيدك: {points} نقطة\n"
            f"👥 إجمالي إحالاتك: {total_ref}\n"
            f"🗓️ أقصى مدة: {max_days} يــوم\n\n"
            "🔗 رابط إحالتك:\n"
            f"<code>{esc(referral_link)}</code>\n\n"
            f"📋 الكود: <code>{esc(code)}</code>"
        )
        safe_send(cid, text_msg, reply_markup=markup)
        return

    elif call.data == "open_stars_shop":
        send_stars_shop(cid)
        return

    elif call.data == "show_my_servers_cb":
        user_id = call.from_user.id
        ensure_user_exists(user_id)
        if not get_user_servers(user_id):
            safe_send(cid, tr(user_id, "no_servers"))
            return
        safe_send(cid, build_servers_text(user_id, with_passwords=True),
                  reply_markup=build_user_servers_markup(user_id, owner_view=False))
        return

    elif call.data == "show_remaining_cb":
        user_id = call.from_user.id
        ensure_user_exists(user_id)
        active = get_active_servers(user_id)
        if not active:
            safe_send(cid, "❌ ليس لديك أي ســيــرفــرات نشطة حالياً.")
            return
        lines = ["⏳ المدة المتبقية لســيــرفــراتك\n"]
        for i, srv, rem, expiry in active:
            lines.append(
                f"👤 <code>{esc(srv.get('panel_username', '—'))}</code>\n"
                f"📅 {rem[0]} يــوم | {rem[1]} ساعة | {rem[2]} دقيقة\n"
                f"⏰ ينتهي: {esc(expiry.strftime('%Y-%m-%d %H:%M'))}\n"
            )
        safe_send(cid, "\n".join(lines))
        return

    elif call.data == "show_delete_cb":
        user_id = call.from_user.id
        if not get_user_servers(user_id):
            safe_send(cid, "❌ لا يوجد لديك ســيــرفــرات لحذفها.")
            return
        safe_send(cid,
            "🗑️ اختر الســيــرفــر لحذفه\n\n" + build_servers_text(user_id, with_passwords=False),
            reply_markup=build_user_servers_markup(user_id, owner_view=False))
        return

    elif call.data.startswith("buy_stars_"):
        try:
            stars_amount = int(call.data.split("_")[-1])
            ensure_user_exists(call.from_user.id, call.from_user.username or str(call.from_user.id))
            send_stars_invoice(cid, call.from_user.id, stars_amount)
        except Exception as e:
            safe_send(cid, f"❌ تعذر إنشاء الفاتورة: {esc(str(e))}")
        return

    elif call.data == "new_server":
        user_id = call.from_user.id
        ensure_user_exists(user_id)
        points = get_points(user_id)
        max_days = get_max_days_for_points(points)
        if max_days <= 0:
            markup = types.InlineKeyboardMarkup()
            markup.add(types.InlineKeyboardButton("💫 شراء نــقــاط بالنجوم", callback_data="open_stars_shop"))
            safe_send(cid, f"❌ نــقــاطك غير كافية.\nتحتاج {POINTS_REQUIRED} نقطة لأول يــوم.", reply_markup=markup)
            return
        msg = safe_send(cid,
            f"⏳ كم عدد الأيام التي تريدها؟\n"
            f"⭐ نــقــاطك: {points} | 🎯 كل {POINTS_REQUIRED} نقطة = يــوم\n"
            "(أرسل رقماً من 3 إلى 365)")
        if msg:
            bot.register_next_step_handler(msg, process_server_days_text)
        return

    elif call.data == "check_subscription":
        if is_user_subscribed(call.from_user.id):
            safe_answer_callback(call.id, "✅ تم التحقق من اشتراكك!", show_alert=True)
            ensure_user_exists(call.from_user.id, call.from_user.username or call.from_user.first_name or str(call.from_user.id))
            finalize_pending_referral(call.from_user.id, call.from_user)
            fake = type("M", (), {})()
            fake.chat = call.message.chat
            fake.from_user = call.from_user
            if not get_user_lang(call.from_user.id):
                send_language_selector(cid)
            else:
                notify_new_user_to_owner(call.from_user)
                show_main_menu(fake)
        else:
            safe_answer_callback(call.id, "❌ لم تشترك بعد في كل القنوات!", show_alert=True)
        return

    elif call.data == "noop_sub":
        return

    elif call.data.startswith("user_del_"):
        try:
            idx = int(call.data.replace("user_del_", ""))
            ok, msg_text = delete_server_by_index(call.from_user.id, idx)
            safe_send(cid, ("✅ " if ok else "❌ ") + msg_text)
            if ok and get_user_servers(call.from_user.id):
                safe_send(cid,
                          build_servers_text(call.from_user.id, with_passwords=False),
                          reply_markup=build_user_servers_markup(call.from_user.id, owner_view=False))
        except Exception as e:
            safe_send(cid, f"❌ خطأ: {esc(str(e))}")
        return

    elif call.data == "add_auto_reply":
        if call.from_user.id != OWNER_ID:
            return
        msg = safe_send(cid, "🤖 أرسل الكلمة المفتاحية للرد التلقائي")
        if msg:
            bot.register_next_step_handler(msg, _admin_add_auto_reply_step1)
        return

    elif call.data == "del_auto_reply":
        if call.from_user.id != OWNER_ID:
            return
        if not AUTO_REPLIES:
            safe_send(cid, "❌ لا توجد ردود تلقائية.")
            return
        markup_del = types.InlineKeyboardMarkup(row_width=1)
        for kw in AUTO_REPLIES:
            markup_del.add(types.InlineKeyboardButton(
                f"🗑️ {kw}", callback_data=f"del_ar_{kw[:30]}"))
        safe_send(cid, "اختر الرد لحذفه", reply_markup=markup_del)
        return

    elif call.data.startswith("del_ar_"):
        if call.from_user.id != OWNER_ID:
            return
        kw_to_del = call.data[7:]
        matched = next((k for k in AUTO_REPLIES if k[:30] == kw_to_del), None)
        if matched:
            del AUTO_REPLIES[matched]
            with data_lock:
                save_data()
            safe_answer_callback(call.id, f"✅ تم حذف: {matched}", show_alert=True)
        else:
            safe_answer_callback(call.id, "❌ لم يُعثر على الرد", show_alert=True)
        return

    elif call.data.startswith("copy_code_"):
        code = call.data.replace("copy_code_", "")
        safe_answer_callback(call.id, f"الكود: {code}", show_alert=True)
        return

    elif call.data == "add_link_btn":
        if call.from_user.id != OWNER_ID:
            return
        msg = safe_send(cid, "📎 أرسل نص الزر الذي سيظهر للمستخدمين\nمثال: 📢 قناتنا الرسمية")
        if msg:
            bot.register_next_step_handler(msg, _link_btn_step1)
        return

    elif call.data == "del_link_btn":
        if call.from_user.id != OWNER_ID:
            return
        if not custom_link_buttons:
            safe_send(cid, "❌ لا توجد أزرار لحذفها.")
            return
        markup = types.InlineKeyboardMarkup(row_width=1)
        for i, btn_item in enumerate(custom_link_buttons):
            markup.add(types.InlineKeyboardButton(
                f"🗑️ {btn_item['text']}", callback_data=f"del_lbtn_{i}"))
        safe_send(cid, "اختر الزر لحذفه", reply_markup=markup)
        return

    elif call.data.startswith("del_lbtn_"):
        if call.from_user.id != OWNER_ID:
            return
        try:
            idx = int(call.data.split("_")[-1])
            removed = custom_link_buttons.pop(idx)
            safe_answer_callback(call.id, f"✅ تم حذف: {removed['text']}", show_alert=True)
        except Exception:
            safe_answer_callback(call.id, "❌ خطأ في الحذف", show_alert=True)
        return

# ==================== دوال أزرار الروابط ====================
def _link_btn_step1(message):
    if message.from_user.id != OWNER_ID:
        return
    btn_text = (message.text or "").strip()
    if not btn_text or btn_text.startswith("/"):
        safe_send(message.chat.id, "❌ تم الإلغاء.")
        return
    msg = safe_send(message.chat.id,
        f"✅ نص الزر: {esc(btn_text)}\n\nأرسل الآن الرابط (يجب أن يبدأ بـ https://)")
    if msg:
        bot.register_next_step_handler(msg, _link_btn_step2, btn_text)

def _link_btn_step2(message, btn_text):
    if message.from_user.id != OWNER_ID:
        return
    url = (message.text or "").strip()
    if not url.startswith("http"):
        safe_send(message.chat.id, "❌ الرابط غير صالح. يجب أن يبدأ بـ https://")
        return
    custom_link_buttons.append({"text": btn_text, "url": url})
    safe_send(message.chat.id,
        f"✅ تمت إضافة الزر بنجاح!\n\n"
        f"📎 النص: {esc(btn_text)}\n"
        f"🔗 الرابط: {esc(url)}\n\n"
        f"سيظهر الزر الآن في قائمة المستخدمين.")

# ==================== التشغيل ====================




if __name__ == "__main__":
    load_data()
    print(f"""
    ╔══════════════════════════════════════════════╗
    ║      🔥 MS almohtal VPS free - Telegram Bot              ║
    ║      # 𝚅𝙿𝚂 𝙾𝙼𝙰𝚁                     ║
    ╠══════════════════════════════════════════════╣
    ║  Panel   : {PANEL_URL[:40]}
    ║  Owner   : {OWNER_ID} (@{OWNER_USERNAME})
    ║  Pts/Ref : {POINTS_PER_REFERRAL}
    ║  Per Day : {POINTS_REQUIRED} pts
    ║  Data    : Persistent (JSON file)
    ╚══════════════════════════════════════════════╝
    """)
    cleaner = threading.Thread(target=cleanup_expired_servers, daemon=True)
    cleaner.start()
    saver = threading.Thread(target=auto_save_loop, daemon=True)
    saver.start()
    notifier = threading.Thread(target=expiry_notification_loop, daemon=True)
    notifier.start()
    reporter = threading.Thread(target=daily_report_loop, daemon=True)
    reporter.start()
    while True:
        try:
            logger.info("البوت يعمل...")
            bot.infinity_polling(timeout=10, long_polling_timeout=5, allowed_updates=["message", "callback_query", "pre_checkout_query", "my_chat_member"])
        except Exception as e:
            logger.error(f"[BOT ERROR] {e}")
            time.sleep(15)
