"""KHADRI PRIME app  -  for Pydroid 3 (Android, PORTRAIT)
=======================================================
Modules:
  * PRIME-MIND AI  (offline, English + Swahili)
  * CALCULATOR     (CASIO fx-82MS style + 2nd Edition S-V.P.A.M.)
  * MULTIMEDIA     (Video player, Music player + EQ/Freq, Sound recorder, Image viewer, Life counter)
  * FILE BACKUP    (Upload phone -> app, Import app -> phone + Khadrid Vault PIN)
  * QR GENERATOR   (inside Conversation Mode tab)
  * QUICK OPEN     (Phone, Contacts, Messages, Files, Settings, Developer options, Torch)
  * Cover page -> Security (PIN / Password / Pattern) -> Loading -> Main app
Put the cover picture "1795329132692.jpg" in the same folder as this file
(or in Download / Pictures / DCIM / phone root).
Optional for video: pip install ffpyplayer  (inside Pydroid)
Optional for QR:    pip install qrcode[pil] (inside Pydroid)
"""

# --- 1. PYTHON STANDARD - FOR DATA, FILE, TIME, MATH + SAVE PERMANENT ---
import json
import os
import re
import math
import random
import time
import datetime
from datetime import datetime, date
from pathlib import Path
from collections import Counter, defaultdict
import difflib  # FOR SPELLING MISTAKE
import unicodedata  # FOR FANCY FONT TO NORMAL
import ast
import operator
import shutil
import platform as pyplatform
import webbrowser

try:
    import qrcode
    QR_OK = True
except Exception:
    qrcode = None
    QR_OK = False

# --- 2. KIVY CORE ---
from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.core.text import LabelBase
from kivy.core.audio import SoundLoader
from kivy.lang import Builder
from kivy.properties import StringProperty, NumericProperty, ListProperty, BooleanProperty, ObjectProperty
from kivy.metrics import dp, sp
from kivy.utils import platform as kv_platform

# --- 3. KIVY UI ---
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.image import Image
from kivy.uix.popup import Popup
from kivy.uix.modalview import ModalView
from kivy.uix.widget import Widget
from kivy.uix.screenmanager import ScreenManager, Screen, FadeTransition
from kivy.uix.filechooser import FileChooserListView, FileChooserIconView
from kivy.uix.progressbar import ProgressBar
from kivy.uix.slider import Slider
from kivy.uix.switch import Switch
from kivy.uix.spinner import Spinner
from kivy.uix.checkbox import CheckBox
from kivy.uix.carousel import Carousel
from kivy.uix.tabbedpanel import TabbedPanel, TabbedPanelItem
from kivy.uix.recycleview import RecycleView
from kivy.uix.recycleboxlayout import RecycleBoxLayout
from kivy.uix.recyclegridlayout import RecycleGridLayout
from kivy.uix.videoplayer import VideoPlayer
from kivy.uix.camera import Camera
from kivy.graphics import Color, Rectangle, RoundedRectangle, Line, Ellipse
from kivy.animation import Animation

# --- 4. KIVY STORAGE ---
from kivy.storage.jsonstore import JsonStore

# --- 5. CALCULATOR ---
import cmath
from math import sin, cos, tan, sqrt, log, pi, e, factorial, pow, degrees, radians

# --- 6. ANDROID ONLY (each part separately, so Pydroid works too) ---
try:
    from jnius import autoclass, cast
    JNIUS_OK = True
except Exception:
    JNIUS_OK = False
    autoclass = None
    cast = None

try:
    from android.permissions import request_permissions, Permission
except Exception:
    request_permissions = None
    Permission = None

try:
    from android.storage import primary_external_storage_path, app_storage_path
except Exception:
    primary_external_storage_path = None
    app_storage_path = None

ANDROID = (kv_platform == "android") or JNIUS_OK

try:
    from plyer import filechooser, camera, audio, vibrator
    PLYER_OK = True
except Exception:
    PLYER_OK = False
    filechooser = None
    audio = None

try:
    from kivy.uix.webview import WebView
except Exception:
    WebView = None


# ============================================================
# FOLDERS
# ============================================================
def _writable_dir():
    try:
        base = os.path.dirname(os.path.abspath(__file__))
    except Exception:
        base = os.getcwd()
    if os.access(base, os.W_OK):
        return base
    return str(Path.home())


BASE_DIR = _writable_dir()
BACKUP_DIR = os.path.join(BASE_DIR, "KHADRI_BACKUP")      # permanent files inside the app
REC_DIR = os.path.join(BASE_DIR, "KHADRI_RECORDINGS")     # sound recordings


def ensure_dir(path):
    try:
        os.makedirs(path, exist_ok=True)
    except Exception:
        pass
    return path


ensure_dir(BACKUP_DIR)
ensure_dir(REC_DIR)

# ============================================================
# SAVE SETTINGS PERMANENT
# ============================================================
SETTINGS_FILE = os.path.join(BASE_DIR, "khadron_settings.json")
RECENT_FILE = os.path.join(BASE_DIR, "khadron_recent.json")

STORE = JsonStore(os.path.join(BASE_DIR, "khadron_store.json"))

DEFAULT_SETTINGS = {
    "bg_type": "color",
    "bg_color": [0, 0, 0.2, 1],
    "bg_image": "cover.jpg",
    "font_style": "Normal",
    "font_size": 14,
    "btn_color": [0.2, 0.2, 0.2, 1],
    "btn_border_color": [1, 1, 1, 1],
    "btn_text_color": [1, 1, 1, 1],
    "btn_shape": "Rectangle",
    "perm_Calendar": False,
    "perm_Camera": False,
    "perm_Contacts": False,
    "perm_Files and Media": False,
    "perm_Location": False,
    "perm_Microphone": False,
    "pin": "",
    "password": "",
    "pattern": "",
    "app_lock": False,
    "owner_name": "",
    "qr_theme": "Light",
    "vault_pin": "",
    "freq_theme": "Neon Green",
    "freq_type": "Bars",
    "music_bg_theme": "Dark",
}

SETTINGS = dict(DEFAULT_SETTINGS)
RECENT_LIST = []


def save_settings(data=None):
    global SETTINGS
    if data is not None:
        SETTINGS.update(data)
    try:
        with open(SETTINGS_FILE, "w") as f:
            json.dump(SETTINGS, f)
        for k, v in SETTINGS.items():
            STORE.put(k, value=v)
    except Exception as ex:
        print("Save Error:", ex)


def load_settings():
    global SETTINGS
    try:
        if os.path.exists(SETTINGS_FILE):
            with open(SETTINGS_FILE, "r") as f:
                SETTINGS.update(json.load(f))
        elif STORE.exists("bg_color"):
            for k in DEFAULT_SETTINGS.keys():
                if STORE.exists(k):
                    SETTINGS[k] = STORE.get(k)["value"]
    except Exception as ex:
        print("Load Error:", ex)
    return SETTINGS


def save_recent():
    try:
        with open(RECENT_FILE, "w") as f:
            json.dump(RECENT_LIST[:20], f)
    except Exception:
        pass


def load_recent():
    global RECENT_LIST
    try:
        if os.path.exists(RECENT_FILE):
            with open(RECENT_FILE, "r") as f:
                RECENT_LIST = json.load(f)
    except Exception:
        RECENT_LIST = []
    return RECENT_LIST


def add_to_recent(name):
    global RECENT_LIST
    if name in RECENT_LIST:
        RECENT_LIST.remove(name)
    RECENT_LIST.insert(0, name)
    RECENT_LIST = RECENT_LIST[:20]
    save_recent()


load_settings()
load_recent()


# ============================================================
# HELPERS
# ============================================================
def get_bg():
    return tuple(SETTINGS.get("bg_color", [0, 0, 0.2, 1]))


def get_btn():
    return tuple(SETTINGS.get("btn_color", [0.2, 0.2, 0.2, 1]))


def get_btn_text():
    return tuple(SETTINGS.get("btn_text_color", [1, 1, 1, 1]))


def get_font_size():
    return SETTINGS.get("font_size", 14)


def get_font_style():
    return SETTINGS.get("font_style", "Normal")


def get_font_name():
    style = SETTINGS.get("font_style", "Normal")
    if style == "Normal" or style == "" or style is None:
        return None
    if os.path.exists(str(style)):
        return style
    return None


def get_bg_type():
    return SETTINGS.get("bg_type", "color")


def get_bg_image():
    return SETTINGS.get("bg_image", "cover.jpg")


def get_bg_color():
    return tuple(SETTINGS.get("bg_color", [0, 0, 0.2, 1]))


def get_btn_border():
    return tuple(SETTINGS.get("btn_border_color", [1, 1, 1, 1]))


def get_btn_border_color():
    return tuple(SETTINGS.get("btn_border_color", [1, 1, 1, 1]))


def get_btn_shape():
    return SETTINGS.get("btn_shape", "Rectangle")


def get_btn_color():
    return tuple(SETTINGS.get("btn_color", [0.2, 0.2, 0.2, 1]))


def get_btn_text_color():
    return tuple(SETTINGS.get("btn_text_color", [1, 1, 1, 1]))


def get_setting(key, default=None):
    return SETTINGS.get(key, default)


def set_setting(key, value):
    SETTINGS[key] = value
    save_settings()


# --- PIN / PASSWORD / PATTERN ---
def get_pin():
    return str(SETTINGS.get("pin", ""))


def get_password():
    return str(SETTINGS.get("password", ""))


def get_pattern():
    return str(SETTINGS.get("pattern", ""))


def is_app_locked():
    return (str(SETTINGS.get("pin", "")) != "" or
            str(SETTINGS.get("password", "")) != "" or
            str(SETTINGS.get("pattern", "")) != "")


def check_pin_code(entered):
    correct = str(SETTINGS.get("pin", ""))
    entered = str(entered).strip()
    return entered != "" and entered == correct


def check_password_code(entered):
    correct = str(SETTINGS.get("password", ""))
    entered = str(entered).strip()
    return entered != "" and entered == correct


def check_pattern_code(entered):
    correct = str(SETTINGS.get("pattern", ""))
    entered = str(entered).strip()
    return entered != "" and entered == correct


# --- PERMISSIONS ---
def get_permission(name):
    return SETTINGS.get("perm_%s" % name, False)


def set_permission(name, value):
    SETTINGS["perm_%s" % name] = bool(value)
    save_settings()


def ask_permissions():
    # Pydroid 3 can throw PermissionsCallback Proxy errors on some Android/Python builds;
    # keep this safely guarded and non-fatal.
    if kv_platform != "android" or not request_permissions or not Permission:
        return
    if "ru.iiec.pydroid3" in BASE_DIR:
        return
    try:
        request_permissions([
            Permission.READ_EXTERNAL_STORAGE,
            Permission.WRITE_EXTERNAL_STORAGE,
            Permission.RECORD_AUDIO,
            Permission.CAMERA,
            Permission.READ_CONTACTS,
        ])
    except Exception as ex:
        print("Permission notice:", ex)


# --- TEXT / SPELLING (VOCAB is filled by PrimeMind) ---
VOCAB = set()
VOCAB_LIST = []
SMALL_CAPS = str.maketrans("ᴀʙᴄᴅᴇꜰɢʜɪᴊᴋʟᴍɴᴏᴘǫʀꜱᴛᴜᴠᴡxʏᴢ", "abcdefghijklmnopqrstuvwxyz")


def clean_text(text):
    if text is None:
        return ""
    text = str(text).strip()
    text = unicodedata.normalize("NFKD", text)
    text = "".join([c for c in text if not unicodedata.combining(c)])
    return text


def fancy_to_normal(text):
    """Fancy fonts (bold, script, fraktur, circled, full-width, small caps...) -> normal letters."""
    if text is None:
        return ""
    text = unicodedata.normalize("NFKC", str(text))
    text = text.translate(SMALL_CAPS)
    text = "".join(c for c in text if unicodedata.category(c) != "Cf")
    text = clean_text(text)
    return re.sub(r"\s+", " ", text).strip()


def correct_spelling(text):
    """Fix spelling mistakes using the AI vocabulary (difflib)."""
    if text is None:
        return ""
    text = str(text).strip()
    if not VOCAB_LIST:
        return text
    out = []
    for w in text.split(" "):
        core = re.sub(r"[^a-z']", "", w.lower())
        if len(core) >= 4 and core.isalpha() and core not in VOCAB:
            m = difflib.get_close_matches(core, VOCAB_LIST, n=1, cutoff=0.8)
            out.append(m[0] if m else w)
        else:
            out.append(w)
    return " ".join(out)


# --- NUMBER ---
def safe_float(value, default=0.0):
    try:
        return float(value)
    except Exception:
        return default


def safe_int(value, default=0):
    try:
        return int(float(value))
    except Exception:
        return default


def format_number(value):
    try:
        if float(value) == int(float(value)):
            return str(int(float(value)))
        return str(round(float(value), 6))
    except Exception:
        return str(value)


# --- TIME / DATE ---
def get_now_time():
    return datetime.now().strftime("%H:%M:%S")


def get_now_date():
    return datetime.now().strftime("%Y-%m-%d")


def get_now_datetime():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


# --- FILES ---
def file_exists(path):
    try:
        return os.path.exists(path)
    except Exception:
        return False


def get_file_name(path):
    try:
        return os.path.basename(str(path))
    except Exception:
        return str(path)


def get_file_size(path):
    try:
        size = os.path.getsize(path)
        if size < 1024:
            return "%d B" % size
        elif size < 1024 * 1024:
            return "%s KB" % round(size / 1024, 1)
        return "%s MB" % round(size / (1024 * 1024), 1)
    except Exception:
        return "Unknown"


def get_storage_path():
    try:
        if primary_external_storage_path:
            p = primary_external_storage_path()
            if p and os.path.exists(p):
                return p
        if kv_platform == "android" and os.path.exists("/storage/emulated/0"):
            return "/storage/emulated/0"
        return str(Path.home())
    except Exception:
        return str(Path.home())


def unique_path(folder, name):
    ensure_dir(folder)
    target = os.path.join(folder, name)
    base, ext = os.path.splitext(name)
    n = 1
    while os.path.exists(target):
        target = os.path.join(folder, "%s_%d%s" % (base, n, ext))
        n += 1
    return target


def list_folder(folder):
    try:
        return sorted([f for f in os.listdir(folder) if os.path.isfile(os.path.join(folder, f))])
    except Exception:
        return []


# --- RECENT ---
def clear_recent():
    global RECENT_LIST
    RECENT_LIST = []
    save_recent()


def get_recent_list():
    load_recent()
    return list(RECENT_LIST)


# --- COLORS ---
def hex_to_rgba(hex_color):
    try:
        hex_color = str(hex_color).replace("#", "").strip()
        if len(hex_color) == 6:
            r = int(hex_color[0:2], 16) / 255.0
            g = int(hex_color[2:4], 16) / 255.0
            b = int(hex_color[4:6], 16) / 255.0
            return (r, g, b, 1)
    except Exception:
        pass
    return (0, 0, 0.2, 1)


def rgba_to_list(color):
    try:
        return [float(c) for c in color]
    except Exception:
        return [0, 0, 0.2, 1]


def close_popup(pop):
    try:
        if pop:
            pop.dismiss()
    except Exception:
        pass


def lum(c):
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


def get_text_color():
    return (0, 0, 0, 1) if lum(get_bg()) > 0.6 else (1, 1, 1, 1)


def panel_color():
    bg = get_bg()
    if lum(bg) > 0.6:
        return tuple(max(0, c * 0.88) for c in bg[:3]) + (1,)
    return tuple(min(1, c * 0.6 + 0.16) for c in bg[:3]) + (1,)


def accent_color():
    return (0.0, 0.25, 0.75, 1) if lum(get_bg()) > 0.6 else (0.45, 0.85, 1.0, 1)


RAINBOW = [("Red", (1, 0, 0, 1)), ("Orange", (1, 0.5, 0, 1)), ("Yellow", (1, 1, 0, 1)),
           ("Green", (0, 0.8, 0, 1)), ("Blue", (0, 0.3, 1, 1)), ("Indigo", (0.29, 0, 0.51, 1)),
           ("Violet", (0.6, 0, 1, 1))]


def dark_version(c):
    return (c[0] * 0.35, c[1] * 0.35, c[2] * 0.35, 1)


# --- KHADRID VAULT & QR HELPERS ---
def _vault_root():
    st = get_storage_path()
    cand = os.path.join(st, "KhadridBackup")
    try:
        os.makedirs(cand, exist_ok=True)
        return cand
    except Exception:
        return ensure_dir(os.path.join(BASE_DIR, "KhadridBackup"))


def _qr_folder():
    st = get_storage_path()
    cand = os.path.join(st, "Pictures", "KhadridQR")
    try:
        os.makedirs(cand, exist_ok=True)
        return cand
    except Exception:
        return ensure_dir(os.path.join(BASE_DIR, "KhadridQR"))


def get_vault_pin():
    return str(SETTINGS.get("vault_pin", ""))


def set_vault_pin(p):
    set_setting("vault_pin", str(p))


def get_qr_theme():
    return str(SETTINGS.get("qr_theme", "Light"))


def set_qr_theme(t):
    set_setting("qr_theme", str(t))


def scan_media_files(extensions):
    st = get_storage_path()
    vroot = _vault_root()
    folders = [
        os.path.join(st, "Music"),
        os.path.join(st, "Movies"),
        os.path.join(st, "DCIM"),
        os.path.join(st, "Pictures"),
        os.path.join(st, "Download"),
        os.path.join(vroot, "Music"),
        os.path.join(vroot, "Video"),
        os.path.join(vroot, "Picture"),
        BACKUP_DIR,
        REC_DIR,
        BASE_DIR,
    ]
    found = []
    for folder in folders:
        if not folder or not os.path.exists(folder):
            continue
        for root, dirs, files in os.walk(folder):
            if "/Android" in root or "/." in root:
                continue
            for fn in files:
                if fn.lower().endswith(extensions):
                    full = os.path.join(root, fn)
                    if full not in found:
                        found.append(full)
            if root.count(os.sep) > 5:
                dirs[:] = []
    return sorted(found)


FREQ_THEMES = {
    "Neon Green": (0, 1, 0.5, 1),
    "Fire Red": (1, 0.2, 0.1, 1),
    "Ocean Blue": (0, 0.6, 1, 1),
    "Purple": (0.8, 0.2, 1, 1),
    "Yellow": (1, 0.9, 0, 1),
    "Orange": (1, 0.5, 0, 1),
    "White": (1, 1, 1, 1),
    "Cyan": (0, 1, 1, 1),
    "Pink": (1, 0.3, 0.7, 1),
    "Rainbow": (1, 0.5, 0, 1),
}
FREQ_TYPES = ["Bars", "Wave", "Spectrum", "Circle", "Line"]
MUSIC_BG_THEMES = {
    "Dark": (0.08, 0.08, 0.10, 1),
    "Blue": (0.05, 0.15, 0.35, 1),
    "Red": (0.25, 0.05, 0.05, 1),
    "Light": (0.95, 0.95, 0.95, 1),
    "Green": (0.05, 0.25, 0.15, 1),
    "Purple": (0.15, 0.05, 0.30, 1),
    "Orange": (0.30, 0.15, 0.02, 1),
    "Black": (0, 0, 0, 1),
    "Grey": (0.35, 0.35, 0.35, 1),
    "Pink": (0.35, 0.10, 0.25, 1),
}


# ============================================================
# ====================  PRIME-MIND AI  =======================
# ============================================================
SW_TO_EN = {
    "habari": "hello", "mambo": "how are you", "jina": "name", "asante": "thank you",
    "asante sana": "thank you very much", "karibu": "welcome", "kwaheri": "goodbye",
    "nakupenda": "i love you", "niko vizuri": "i am fine", "siko vizuri": "i am not fine",
    "uko aje": "how are you", "poa": "cool / fine", "fiti": "fine", "wasiwasi": "worried",
    "kazi": "work", "kampuni": "company", "mji mkuu": "capital city", "kaunti": "county",
    "serikali": "government", "mahakama": "judiciary / court", "majaji": "judges",
    "jaji": "judge", "rais": "president", "gavana": "governor", "mbunge": "mp",
    "chifu": "chief", "mzee wa kijiji": "village elder", "muundaji": "creator",
    "nani alikuunda": "who created you", "unaitwa": "your name is", "tengeneza": "create / make",
    "picha": "picture", "nyimbo": "songs", "muziki": "music", "rafiki": "friend",
    "mpenzi": "lover / dear", "mtoto": "child", "mama": "mother", "baba": "father",
    "ndugu": "brother / sister", "nyumba": "house", "shule": "school", "maji": "water",
    "chakula": "food", "pesa": "money", "siku": "day", "usiku": "night",
    "leo": "today", "kesho": "tomorrow", "jana": "yesterday", "ndio": "yes",
    "hapana": "no", "sawa": "okay", "pole": "sorry", "samahani": "sorry / excuse me",
    "nisaidie": "help me", "nimechoka": "i am tired", "nina furaha": "i am happy",
    "nina huzuni": "i am sad",
}
EN_TO_SW = {
    "hello": "habari", "good morning": "habari za asubuhi", "good night": "usiku mwema",
    "i am good": "niko vizuri", "i am not good": "siko vizuri", "how are you": "uko aje / habari",
    "what is your name": "jina lako ni nani", "who are you": "wewe ni nani",
    "i love you too": "nakupenda pia", "thank you": "asante", "welcome": "karibu",
    "goodbye": "kwaheri", "friend": "rafiki",
}
SW_TO_EN.update({
    "hujambo": "hello", "sijambo": "i am fine", "salama": "fine", "pole sana": "very sorry",
    "tafadhali": "please", "naomba": "please", "nini": "what", "nani": "who", "wapi": "where",
    "lini": "when", "kwa nini": "why", "vipi": "how", "saa ngapi": "what time",
    "tarehe": "date", "tafsiri": "translate", "fupisha": "summarize", "hesabu": "calculate",
    "niambie": "tell me", "mzaha": "joke", "utani": "joke", "msaada": "help",
    "wewe": "you", "mimi": "i", "yako": "your", "lako": "your", "ni": "is",
    "huzuni": "sad", "furaha": "happy", "hasira": "angry", "upweke": "lonely",
    "kuchoka": "tired", "nina njaa": "i am hungry", "kiswahili": "swahili",
    "kenya": "kenya", "afrika": "africa", "dunia": "world", "jua": "sun", "mwezi": "moon",
    "mvua": "rain", "afya": "health", "elimu": "education", "hesabu za": "calculate",
})

SW_SINGLE = set(w for w in SW_TO_EN if " " not in w)
STOPWORDS = set("the a an and or of to in on at is are was were be been it this that for with as by from "
                "i you he she we they my your his her our their me him them what who how when where why".split())

CAPITALS = {
    "kenya": "Nairobi", "tanzania": "Dodoma", "uganda": "Kampala", "rwanda": "Kigali",
    "burundi": "Gitega", "ethiopia": "Addis Ababa", "somalia": "Mogadishu", "south sudan": "Juba",
    "sudan": "Khartoum", "egypt": "Cairo", "nigeria": "Abuja", "ghana": "Accra",
    "south africa": "Pretoria (executive), Cape Town (legislative), Bloemfontein (judicial)",
    "zambia": "Lusaka", "zimbabwe": "Harare", "congo": "Kinshasa", "morocco": "Rabat",
    "usa": "Washington, D.C.", "united states": "Washington, D.C.", "america": "Washington, D.C.",
    "uk": "London", "united kingdom": "London", "england": "London", "france": "Paris",
    "germany": "Berlin", "italy": "Rome", "spain": "Madrid", "japan": "Tokyo", "china": "Beijing",
    "india": "New Delhi", "canada": "Ottawa", "brazil": "Brasilia", "russia": "Moscow",
    "australia": "Canberra", "saudi arabia": "Riyadh", "turkey": "Ankara", "mexico": "Mexico City",
}

JOKES = [
    "Why did the computer go to the doctor? Because it caught a virus!",
    "Why was the math book sad? It had too many problems.",
    "What do you call a fake noodle? An impasta!",
    "Why don't scientists trust atoms? Because they make up everything!",
    "I told my phone I needed space... now it's on airplane mode.",
]
MOTIVATION = [
    "Small steps every day lead to big results. Keep going!",
    "You don't have to be perfect to be great. Just start.",
    "Hard roads often lead to beautiful places. Haba na haba hujaza kibaba!",
    "Believe in yourself. You are stronger than you think.",
    "Every expert was once a beginner. Keep learning.",
]


def K(patterns, en, sw=None):
    return (patterns, en, sw)


def _greeting():
    h = datetime.now().hour
    if h < 12:
        return ("Good morning! How can I help you today?", "Habari za asubuhi! Nikusaidie vipi leo?")
    if h < 17:
        return ("Good afternoon! How can I help you today?", "Habari za mchana! Nikusaidie vipi leo?")
    return ("Good evening! How can I help you today?", "Habari za jioni! Nikusaidie vipi leo?")


KB = [
    K(["hello", "hi", "hey", "hallo", "greetings", "good morning", "good afternoon", "good evening"], _greeting),
    K(["how are you", "how do you do", "how is it going", "whats up"],
      "I'm doing great, thank you for asking! How are you feeling today?",
      "Niko vizuri, asante kwa kuuliza! Wewe uko aje leo?"),
    K(["i am fine", "i am good", "i am well", "i am cool", "i am fine thank you"],
      "That's wonderful to hear! How can I help you today?",
      "Nafurahi kusikia hivyo! Nikusaidie vipi leo?"),
    K(["i am not fine", "i am not good", "not feeling well", "i am not well"],
      "I'm sorry you're not feeling well. Do you want to tell me what is wrong? I'm listening.",
      "Pole sana kwa kutokuwa vizuri. Niambie kuna nini, nakusikiliza."),
    K(["what is your name", "your name", "what are you called", "your name is"],
      "My name is PRIME-MIND AI, the offline assistant inside the KHADRI PRIME app.",
      "Jina langu ni PRIME-MIND AI, msaidizi wa nje ya mtandao ndani ya programu ya KHADRI PRIME."),
    K(["who are you", "what are you", "introduce yourself", "tell me about yourself"],
      "I'm PRIME-MIND AI, an offline assistant. I understand English and Swahili, fix spelling mistakes, "
      "read fancy fonts, translate, summarize, calculate and chat with you.",
      "Mimi ni PRIME-MIND AI, msaidizi wa nje ya mtandao. Naelewa Kiingereza na Kiswahili, "
      "nasahihisha makosa ya tahajia, natafsiri, nafupisha, nahesabu na kuzungumza nawe."),
    K(["who created you", "who made you", "who built you", "your creator", "who developed you",
       "who programmed you", "creator"],
      "I was created by KHADRI as part of the KHADRI PRIME app. I run fully offline on your phone.",
      "Niliundwa na KHADRI kama sehemu ya programu ya KHADRI PRIME. Nafanya kazi bila mtandao kwenye simu yako."),
    K(["thank you", "thanks", "thank you very much", "thanks a lot"],
      "You're welcome! Happy to help.", "Karibu sana! Nimefurahi kukusaidia."),
    K(["welcome"], "Thank you! Karibu sana.", "Asante! Karibu sana."),
    K(["goodbye", "bye", "see you", "see you later", "farewell"],
      "Goodbye! Take care and come back soon.", "Kwaheri! Jihadhari na urudi hivi karibuni."),
    K(["good night"], "Good night! Sleep well and sweet dreams.", "Usiku mwema! Lala salama."),
    K(["i love you", "love you"],
      "That's very kind of you! I'm an AI so I don't feel love like people do, but I truly enjoy helping you.",
      "Asante kwa wema wako! Mimi ni AI kwa hivyo sihisi mapenzi kama binadamu, lakini nafurahia kukusaidia."),
    K(["i love you too"], "Thank you, that's sweet! I'm always here to help.", "Asante, ni jambo zuri! Niko hapa kukusaidia kila wakati."),
    K(["sorry", "excuse me", "pardon", "apologize"],
      "No problem at all!", "Hakuna shida kabisa!"),
    K(["okay", "ok", "alright", "sure"], "Okay! Tell me what you need.", "Sawa! Niambie unachohitaji."),
    K(["yes"], "Great! Please tell me more.", "Vizuri! Tafadhali niambie zaidi."),
    K(["no"], "Alright. Is there anything else I can do for you?", "Sawa. Kuna jambo lingine ninaloweza kukusaidia?"),
    K(["help", "what can you do", "your abilities", "commands", "features", "help me"],
      "I can: chat, answer general knowledge, understand English & Swahili, fix spelling, read fancy fonts, "
      "translate (translate ...), summarize (summarize ...), calculate (12*(3+4)), tell time/date, jokes, "
      "and learn from you (teach: question = answer).",
      "Naweza: kuzungumza, kujibu maarifa ya jumla, kuelewa Kiingereza na Kiswahili, kusahihisha tahajia, "
      "kutafsiri (tafsiri ...), kufupisha (fupisha ...), kuhesabu (12*(3+4)), kutoa saa/tarehe, vichekesho, "
      "na kujifunza kutoka kwako (teach: swali = jibu)."),
    K(["joke", "funny", "make me laugh"], lambda: (random.choice(JOKES), random.choice(JOKES))),
    K(["motivate me", "motivation", "inspire me", "encourage me"],
      lambda: (random.choice(MOTIVATION), random.choice(MOTIVATION))),
    K(["i am sad", "sad", "unhappy", "depressed", "feeling down", "heartbroken", "crying"],
      "I'm really sorry you feel this way. Your feelings matter. Take a deep breath; talking about it can help. "
      "I'm here to listen, and it's also good to talk to a friend or family member you trust.",
      "Pole sana unavyohisi hivyo. Hisia zako ni muhimu. Vuta pumzi ndefu; kuzungumza husaidia. "
      "Niko hapa kukusikiliza, na ni vizuri pia kuzungumza na rafiki au ndugu unayemwamini."),
    K(["i am happy", "happy", "excited", "joyful", "great day"],
      "That's fantastic! I'm happy for you. What made your day so good?",
      "Hiyo ni habari njema sana! Nimefurahi kwa ajili yako. Nini kimefanya siku yako iwe nzuri?"),
    K(["i am tired", "tired", "exhausted", "sleepy"],
      "You sound tired. Rest a little, drink some water and sleep well. Your health comes first.",
      "Unaonekana umechoka. Pumzika kidogo, kunywa maji na ulale vizuri. Afya yako ni kipaumbele."),
    K(["angry", "furious", "annoyed", "mad at"],
      "It's okay to feel angry. Try breathing slowly - in for 4 seconds, out for 6 - before you react.",
      "Ni sawa kuhisi hasira. Jaribu kupumua polepole kabla ya kujibu."),
    K(["worried", "anxious", "afraid", "scared", "nervous", "fear", "stressed", "stress"],
      "Worry can feel heavy. Break the problem into small steps, breathe slowly, and talk to someone you trust. You can do this.",
      "Wasiwasi unaweza kuwa mzito. Gawanya tatizo katika hatua ndogo, pumua polepole, na uongee na mtu unayemwamini. Unaweza."),
    K(["lonely", "alone", "no friends"],
      "You're not alone - I'm here to talk with you. Reaching out to an old friend or family member can also help.",
      "Hauko peke yako - niko hapa kuzungumza nawe. Kumtafuta rafiki wa zamani au ndugu pia kunaweza kusaidia."),
    K(["bored", "boring"],
      "Let's fix that! Ask me a question, try a joke, listen to music in MULTIMEDIA, or learn something new.",
      "Tuondoe uchovu huo! Niulize swali, sikiliza muziki kwenye MULTIMEDIA, au jifunze kitu kipya."),
    K(["i am hungry"], "Time for a good meal! Eat something healthy and drink water.", "Ni wakati wa kula chakula kizuri! Kula kitu chenye afya na unywe maji."),
    K(["independence", "uhuru"],
      "Kenya gained independence from Britain on 12 December 1963 and became a republic on 12 December 1964.",
      "Kenya ilipata uhuru kutoka kwa Uingereza tarehe 12 Desemba 1963 na ikawa jamhuri tarehe 12 Desemba 1964."),
    K(["county", "counties"],
      "Kenya has 47 counties. Each county is led by a governor and has a county assembly.",
      "Kenya ina kaunti 47. Kila kaunti inaongozwa na gavana na ina bunge la kaunti."),
    K(["government"],
      "Kenya's national government has three arms: the Executive (President), the Legislature (Parliament: National Assembly and Senate) and the Judiciary (courts).",
      "Serikali ya Kenya ina mihimili mitatu: Utendaji (Rais), Bunge (Bunge la Kitaifa na Seneti) na Mahakama."),
    K(["judiciary", "court", "judge", "judges"],
      "The Judiciary interprets the law and settles disputes. In Kenya it is headed by the Chief Justice, with the Supreme Court, Court of Appeal, High Court and magistrates' courts.",
      "Mahakama hufasiri sheria na kutatua mizozo. Kenya inaongozwa na Jaji Mkuu, ikiwa na Mahakama ya Juu, ya Rufaa, Kuu na za Hakimu."),
    K(["president"],
      "The President is the Head of State and Government in Kenya, elected for a five-year term (maximum two terms). I work offline, so I cannot confirm who holds the office today.",
      "Rais ni Mkuu wa Nchi na Serikali nchini Kenya, huchaguliwa kwa muhula wa miaka mitano (mihula miwili upeo). Nafanya kazi nje ya mtandao kwa hivyo siwezi kuthibitisha anayeshikilia nafasi leo."),
    K(["governor"],
      "A governor is the elected head of a county government in Kenya and runs county affairs such as health and agriculture.",
      "Gavana ni kiongozi aliyechaguliwa wa serikali ya kaunti nchini Kenya anayesimamia huduma kama afya na kilimo."),
    K(["mp", "member of parliament"],
      "A Member of Parliament (MP) is elected to represent a constituency in the National Assembly and makes laws.",
      "Mbunge huchaguliwa kuwakilisha eneo bunge katika Bunge la Kitaifa na hutunga sheria."),
    K(["chief"],
      "A chief is a government administrator at the location level who keeps peace and works with the community.",
      "Chifu ni msimamizi wa serikali katika ngazi ya eneo anayedumisha amani na kufanya kazi na jamii."),
    K(["village elder"],
      "A village elder is a respected community leader who helps resolve disputes and supports local administration.",
      "Mzee wa kijiji ni kiongozi anayeheshimika wa jamii anayesaidia kutatua mizozo na kusaidia utawala wa mtaa."),
    K(["company"],
      "A company is a legal organization formed to do business, make products or offer services.",
      "Kampuni ni shirika la kisheria linaloanzishwa kufanya biashara, kutengeneza bidhaa au kutoa huduma."),
    K(["constitution"], "Kenya's current Constitution was promulgated on 27 August 2010.", "Katiba ya sasa ya Kenya ilitangazwa rasmi tarehe 27 Agosti 2010."),
    K(["mount kenya"], "Mount Kenya is the highest mountain in Kenya (about 5,199 m) and the second highest in Africa.", "Mlima Kenya ndio mlima mrefu zaidi Kenya (takriban mita 5,199) na wa pili Afrika."),
    K(["kilimanjaro"], "Mount Kilimanjaro in Tanzania (about 5,895 m) is the highest mountain in Africa.", "Mlima Kilimanjaro nchini Tanzania (takriban mita 5,895) ndio mrefu zaidi Afrika."),
    K(["longest river", "nile"], "The Nile (about 6,650 km) is generally regarded as the longest river in Africa and one of the longest in the world.", None),
    K(["africa"], "Africa is the second-largest continent and has 54 recognised countries.", "Afrika ni bara la pili kwa ukubwa na lina nchi 54 zinazotambuliwa."),
    K(["continents"], "There are 7 continents: Africa, Antarctica, Asia, Australia/Oceania, Europe, North America and South America.", None),
    K(["swahili", "kiswahili"],
      "Swahili (Kiswahili) is a Bantu language spoken across East Africa. It is an official language in Kenya and Tanzania and widely used in Uganda, Rwanda, Burundi and the DR Congo.",
      "Kiswahili ni lugha ya Kibantu inayozungumzwa Afrika Mashariki. Ni lugha rasmi Kenya na Tanzania."),
    K(["numbers in swahili", "count in swahili"], "1 moja, 2 mbili, 3 tatu, 4 nne, 5 tano, 6 sita, 7 saba, 8 nane, 9 tisa, 10 kumi.", None),
    K(["days in swahili", "days of the week in swahili"], "Jumatatu (Mon), Jumanne (Tue), Jumatano (Wed), Alhamisi (Thu), Ijumaa (Fri), Jumamosi (Sat), Jumapili (Sun).", None),
    K(["sun"], "The Sun is a star at the centre of our solar system. It gives us light and heat; its light takes about 8 minutes to reach Earth.", "Jua ni nyota katikati ya mfumo wetu wa jua. Hutupa mwanga na joto."),
    K(["moon"], "The Moon is Earth's only natural satellite and orbits Earth about every 27 days.", "Mwezi ni satelaiti pekee ya asili ya Dunia."),
    K(["planets", "solar system"], "The 8 planets in order from the Sun: Mercury, Venus, Earth, Mars, Jupiter, Saturn, Uranus, Neptune.", None),
    K(["earth"], "Earth is the third planet from the Sun and the only known planet with life. About 71% of its surface is water.", "Dunia ni sayari ya tatu kutoka jua na pekee inayojulikana kuwa na uhai."),
    K(["water"], "Water (H2O) boils at 100 C and freezes at 0 C at sea level. Adults should drink roughly 6-8 glasses a day.", "Maji (H2O) huchemka kwa nyuzi 100 na kuganda kwa nyuzi 0. Kunywa maji ya kutosha kila siku."),
    K(["gravity"], "Gravity is the force that pulls objects toward each other. On Earth it accelerates things at about 9.8 m/s squared.", None),
    K(["photosynthesis"], "Photosynthesis is how plants use sunlight, water and carbon dioxide to make food (glucose) and release oxygen.", None),
    K(["atom"], "An atom is the smallest unit of an element. It has a nucleus of protons and neutrons with electrons around it.", None),
    K(["speed of light"], "The speed of light in a vacuum is about 299,792 km per second.", None),
    K(["rainbow", "colours of rainbow", "colors of rainbow"], "The rainbow colours: red, orange, yellow, green, blue, indigo, violet.", "Rangi za upinde wa mvua: nyekundu, chungwa, njano, kijani, buluu, nili, zambarau."),
    K(["primary colours", "primary colors"], "The primary colours of light are red, green and blue; for pigments they are red, yellow and blue.", None),
    K(["days in a year", "how many days"], "A normal year has 365 days; a leap year has 366.", "Mwaka wa kawaida una siku 365; mwaka mrukaji una siku 366."),
    K(["months of the year"], "January, February, March, April, May, June, July, August, September, October, November, December.", None),
    K(["days of the week"], "Monday, Tuesday, Wednesday, Thursday, Friday, Saturday, Sunday.", None),
    K(["alphabet"], "The English alphabet has 26 letters, A to Z.", None),
    K(["prime number"], "A prime number is greater than 1 and divisible only by 1 and itself: 2, 3, 5, 7, 11, 13...", None),
    K(["pythagoras", "pythagorean"], "Pythagoras' theorem: in a right-angled triangle, a squared + b squared = c squared (c is the hypotenuse).", None),
    K(["value of pi", "what is pi"], "Pi (3.14159265...) is the ratio of a circle's circumference to its diameter.", None),
    K(["computer"], "A computer is an electronic machine that processes data using instructions (programs).", None),
    K(["internet"], "The Internet is a worldwide network of connected computers that share information.", None),
    K(["artificial intelligence", "ai"], "Artificial Intelligence (AI) is the ability of machines to perform tasks that normally need human intelligence, like understanding language.", None),
    K(["python"], "Python is a popular, easy-to-read programming language used for apps, data, AI and automation.", None),
    K(["android"], "Android is a mobile operating system by Google, used by most smartphones in the world.", None),
    K(["pydroid"], "Pydroid 3 is an Android app that lets you write and run Python (and Kivy) programs on your phone.", None),
    K(["malaria"], "Malaria is spread by infected Anopheles mosquitoes. Sleep under a treated net and see a health worker quickly if you have fever or chills. (I'm not a doctor.)", None),
    K(["sleep"], "Most adults need about 7-9 hours of sleep each night.", "Watu wazima wengi wanahitaji saa 7-9 za usingizi kila usiku."),
    K(["exercise"], "Aim for around 30 minutes of physical activity most days - walking counts!", None),
    K(["health"], "Good health: balanced food, clean water, exercise, enough sleep and regular check-ups.", "Afya njema: chakula bora, maji safi, mazoezi, usingizi wa kutosha na kupima afya mara kwa mara."),
    K(["money", "save money", "saving"], "Good money habits: budget, save a part of every income, avoid unnecessary debt and plan for emergencies.", "Tabia nzuri za pesa: tengeneza bajeti, weka akiba, epuka madeni yasiyo ya lazima."),
    K(["friend", "friendship"], "A good friend is honest, supportive and respectful. Be the kind of friend you want to have.", "Rafiki mwema ni mkweli, msaidizi na mwenye heshima."),
    K(["school", "education", "study"], "Study tips: set a schedule, take short breaks, review often and ask questions. Elimu ni ufunguo wa maisha!", "Elimu ni ufunguo wa maisha! Panga ratiba, pumzika mara kwa mara na uulize maswali."),
    K(["work", "job"], "Work well: plan your tasks, be on time, keep learning and respect your team.", "Fanya kazi vizuri: panga majukumu yako, fika kwa wakati na endelea kujifunza."),
    K(["create picture", "make picture", "draw picture", "picture"],
      "I can't draw pictures yet, but you can view your pictures with the Image Viewer in MULTIMEDIA.",
      "Siwezi kuchora picha bado, lakini unaweza kuona picha zako kwenye Image Viewer ndani ya MULTIMEDIA."),
    K(["music", "songs", "song"], "You can play your songs with the Music Player in MULTIMEDIA.", "Unaweza kucheza nyimbo zako kwenye Music Player ndani ya MULTIMEDIA."),
    K(["today", "what day"], lambda: _today_answer()),
]

SAFETY_PATTERNS = ["kill myself", "suicide", "want to die", "end my life", "hurt myself", "self harm"]
SAFETY_REPLY = ("I'm really sorry you're in so much pain, and I'm glad you told me. You deserve support right now. "
                "Please reach out to someone you trust, or contact a local crisis helpline or emergency services "
                "(for example Befrienders Kenya, or your local emergency number). If you are in immediate danger, "
                "please call emergency services now. I'm here to keep talking with you.")

COMMON_WORDS = ("please translate summarize summary calculate calculation weather news music video picture "
                "friend family brother sister mother father morning evening afternoon night today tomorrow "
                "yesterday because between about after before again always never maybe tell explain describe "
                "question answer teach learn remember forget language english swahili number letter word "
                "what where when which would could should there their these those people world country "
                "government president school student teacher doctor hospital money market phone message "
                "contact settings torch camera security password pattern backup upload import recorder "
                "multimedia calculator conversation").split()


def _today_answer():
    now = datetime.now()
    return ("Today is %s, %s. The time is %s." % (now.strftime("%A"), now.strftime("%d %B %Y"), now.strftime("%H:%M")),
            "Leo ni %s, %s. Saa ni %s." % (now.strftime("%A"), now.strftime("%d %B %Y"), now.strftime("%H:%M")))


class CalcError(Exception):
    pass


class CalcEngine:
    """Scientific calculator brain (CASIO fx-82MS style)."""
    BIN = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
           ast.Div: operator.truediv, ast.Pow: operator.pow, ast.Mod: operator.mod,
           ast.FloorDiv: operator.floordiv}

    def __init__(self):
        self.angle = "DEG"
        self.ans = 0
        self.memory = 0
        self.funcs = {
            "sin": lambda x: self._sin(x), "cos": lambda x: self._cos(x), "tan": lambda x: self._tan(x),
            "asin": lambda x: self._from_rad(math.asin(x)), "acos": lambda x: self._from_rad(math.acos(x)),
            "atan": lambda x: self._from_rad(math.atan(x)),
            "sinh": math.sinh, "cosh": math.cosh, "tanh": math.tanh,
            "asinh": math.asinh, "acosh": math.acosh, "atanh": math.atanh,
            "log": self._log, "ln": math.log, "sqrt": math.sqrt,
            "cbrt": lambda x: math.copysign(abs(x) ** (1.0 / 3.0), x),
            "abs": abs, "exp": math.exp, "fact": self._fact, "floor": math.floor, "ceil": math.ceil,
            "ncr": lambda n, r: math.comb(int(n), int(r)), "npr": lambda n, r: math.perm(int(n), int(r)),
        }

    def cycle_angle(self):
        order = ["DEG", "RAD", "GRA"]
        self.angle = order[(order.index(self.angle) + 1) % 3]
        return self.angle

    def _to_rad(self, x):
        if self.angle == "DEG":
            return x * math.pi / 180.0
        if self.angle == "GRA":
            return x * math.pi / 200.0
        return x

    def _from_rad(self, x):
        if self.angle == "DEG":
            return x * 180.0 / math.pi
        if self.angle == "GRA":
            return x * 200.0 / math.pi
        return x

    def _sin(self, x):
        return math.sin(self._to_rad(x))

    def _cos(self, x):
        return math.cos(self._to_rad(x))

    def _tan(self, x):
        if self.angle == "DEG" and x % 180 == 90:
            raise ZeroDivisionError
        if self.angle == "GRA" and x % 200 == 100:
            raise ZeroDivisionError
        return math.tan(self._to_rad(x))

    @staticmethod
    def _log(x, b=10):
        return math.log10(x) if b == 10 else math.log(x, b)

    @staticmethod
    def _fact(x):
        if x < 0 or x != int(x) or x > 170:
            raise ValueError
        return math.factorial(int(x))

    def _prep(self, expr):
        s = str(expr).strip().lower()
        s = (s.replace("×", "*").replace("÷", "/").replace("−", "-").replace("π", "pi")
             .replace("√", "sqrt").replace("^", "**"))
        s = re.sub(r"(?<=\d)\s*x\s*(?=\d)", "*", s)
        s = re.sub(r"(\d+(?:\.\d+)?)%", r"(\1/100)", s)
        s = re.sub(r"(\d+(?:\.\d+)?|\([^()]*\))!", r"fact(\1)", s)
        s = re.sub(r"(\d|\)|\bpi\b|\bans\b)\s*(?=\()", r"\1*", s)
        s = re.sub(r"(\d|\))\s*(?=(?:pi|ans|e|m)\b|[a-z]{2,}\()", r"\1*", s)
        s = re.sub(r"(\bpi\b|\bans\b|\))\s*(?=\d)", r"\1*", s)
        opened = s.count("(") - s.count(")")
        if opened > 0:
            s += ")" * opened
        return s

    def _eval(self, node):
        if isinstance(node, ast.Expression):
            return self._eval(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in self.BIN:
            left = self._eval(node.left)
            right = self._eval(node.right)
            if isinstance(node.op, ast.Pow) and abs(right) > 10000 and abs(left) > 1:
                raise OverflowError
            return self.BIN[type(node.op)](left, right)
        if isinstance(node, ast.UnaryOp):
            v = self._eval(node.operand)
            if isinstance(node.op, ast.USub):
                return -v
            if isinstance(node.op, ast.UAdd):
                return v
        if isinstance(node, ast.Name):
            names = {"pi": math.pi, "e": math.e, "ans": self.ans, "m": self.memory, "ran": random.random()}
            if node.id in names:
                return names[node.id]
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in self.funcs:
            args = [self._eval(a) for a in node.args]
            return self.funcs[node.func.id](*args)
        raise CalcError("Syntax ERROR")

    def evaluate(self, expr):
        s = self._prep(expr)
        if not s:
            raise CalcError("Syntax ERROR")
        try:
            tree = ast.parse(s, mode="eval")
            val = self._eval(tree)
        except CalcError:
            raise
        except SyntaxError:
            raise CalcError("Syntax ERROR")
        except (ZeroDivisionError, ValueError, OverflowError):
            raise CalcError("Math ERROR")
        except Exception:
            raise CalcError("Syntax ERROR")
        if isinstance(val, complex):
            raise CalcError("Math ERROR")
        if isinstance(val, float) and (math.isnan(val) or math.isinf(val)):
            raise CalcError("Math ERROR")
        self.ans = val
        return val

    @staticmethod
    def fmt(v):
        if isinstance(v, float):
            if abs(v) < 1e-12:
                return "0"
            if abs(v - round(v)) < 1e-9 and abs(v) < 1e10:
                return str(int(round(v)))
            return ("%.10g" % v)
        if isinstance(v, int) and abs(v) >= 10 ** 10:
            return "%.9e" % v
        return str(v)


class PrimeMind:
    NAME = "PRIME-MIND AI"
    VERSION = "1.0"

    def __init__(self):
        self.calc = CalcEngine()
        self.learned = {}
        self._load_learned()
        self.sw_phrases = sorted(SW_TO_EN.keys(), key=lambda x: -len(x.split()))
        self.rev = {}
        for k, v in SW_TO_EN.items():
            if "/" not in v:
                self.rev[v] = k
            else:
                self.rev.setdefault(v.split("/")[0].strip(), k)
        for k, v in EN_TO_SW.items():
            self.rev[k] = v.split("/")[0].strip()
        self.build_vocab()

    def build_vocab(self):
        global VOCAB, VOCAB_LIST
        words = set(COMMON_WORDS)
        for patterns, en, sw in KB:
            for p in patterns:
                words.update(p.split())
        for k, v in SW_TO_EN.items():
            words.update(k.split())
            words.update(re.findall(r"[a-z']+", v))
        for k, v in EN_TO_SW.items():
            words.update(k.split())
            words.update(re.findall(r"[a-z']+", v))
        words = set(w for w in words if w.isalpha() or "'" in w)
        VOCAB = words
        VOCAB_LIST = sorted(words)
        self.vocab = words

    def _load_learned(self):
        try:
            if STORE.exists("learned"):
                self.learned = dict(STORE.get("learned")["items"])
        except Exception:
            self.learned = {}

    def _save_learned(self):
        try:
            STORE.put("learned", items=self.learned)
        except Exception:
            pass

    def normalize(self, text):
        return fancy_to_normal(text)

    def fix_spelling(self, text):
        return correct_spelling(text)

    def sw_to_en_text(self, text):
        words = text.split()
        out = []
        i = 0
        n = len(words)
        while i < n:
            done = False
            for L in (3, 2):
                if i + L <= n:
                    ph = " ".join(words[i:i + L])
                    if ph in SW_TO_EN:
                        out.append(SW_TO_EN[ph])
                        i += L
                        done = True
                        break
            if done:
                continue
            out.append(SW_TO_EN.get(words[i], words[i]))
            i += 1
        return " ".join(out)

    def detect_language(self, text):
        words = re.findall(r"[a-z']+", text.lower())
        sw = sum(1 for w in words if w in SW_SINGLE)
        for ph in SW_TO_EN:
            if " " in ph and ph in text.lower():
                sw += 2
        en = sum(1 for w in words if w in self.vocab and w not in SW_SINGLE)
        return "sw" if sw > 0 and sw >= en else "en"

    def translate(self, text):
        t = self.normalize(text).lower().strip(" .!?")
        if t in EN_TO_SW:
            return "English -> Swahili: " + EN_TO_SW[t]
        if t in SW_TO_EN:
            return "Swahili -> English: " + SW_TO_EN[t]
        words = t.split()
        sw_hits = sum(1 for w in words if w in SW_SINGLE) + sum(1 for ph in SW_TO_EN if " " in ph and ph in t)
        en_hits = sum(1 for w in words if w in self.rev)
        if sw_hits > en_hits:
            direction, out = "Swahili -> English", self.sw_to_en_text(t)
            unknown = [w for w in words if w not in SW_TO_EN]
        else:
            direction = "English -> Swahili"
            res = []
            i = 0
            unknown = []
            while i < len(words):
                done = False
                for L in (4, 3, 2):
                    ph = " ".join(words[i:i + L])
                    if i + L <= len(words) and ph in self.rev:
                        res.append(self.rev[ph])
                        i += L
                        done = True
                        break
                if done:
                    continue
                w = words[i]
                if w in self.rev:
                    res.append(self.rev[w])
                else:
                    res.append("[%s]" % w)
                    unknown.append(w)
                i += 1
            out = " ".join(res)
        note = ""
        if unknown:
            note = "\n(Offline dictionary: words in [ ] are not in my dictionary yet. Use teach: to add more.)"
        return "%s: %s%s" % (direction, out, note)

    def summarize(self, text, n=3):
        text = text.strip()
        sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]
        if len(sentences) <= n:
            return text if len(text.split()) < 25 else "Summary: " + " ".join(sentences[:n])
        words = [w for w in re.findall(r"[a-z']+", text.lower()) if w not in STOPWORDS and len(w) > 2]
        freq = Counter(words)
        scored = []
        for i, s in enumerate(sentences):
            ws = [w for w in re.findall(r"[a-z']+", s.lower()) if w not in STOPWORDS]
            score = sum(freq.get(w, 0) for w in ws) / float(len(ws) + 1)
            scored.append((score, i, s))
        top = sorted(scored, reverse=True)[:n]
        top.sort(key=lambda x: x[1])
        return "Summary: " + " ".join(s for _, _, s in top)

    def math_try(self, t):
        m = re.match(r"^(?:calculate|calc|compute|hesabu|solve|what is|whats|what's)\s+(.*)$", t)
        expr = m.group(1) if m else t
        expr = expr.rstrip("?= ")
        if not re.fullmatch(r"[0-9a-z\s\.\+\-\*/\^\(\)%×÷!,π]+", expr):
            return None
        if not re.search(r"\d", expr):
            return None
        if not (re.search(r"[\+\-\*/\^%×÷!]", expr) or re.search(r"sqrt|sin|cos|tan|log|ln|cbrt", expr)):
            return None
        try:
            val = self.calc.evaluate(expr)
            return "%s = %s" % (expr, CalcEngine.fmt(val))
        except CalcError as ex:
            if str(ex) == "Math ERROR":
                return str(ex)
            return None

    def match_kb(self, en_text):
        text = en_text.replace("/", " ")
        words = re.findall(r"[a-z']+", text)
        wset = set(words)
        best, best_score = None, 0
        for entry in KB:
            patterns, en, sw = entry
            for p in patterns:
                pw = p.split()
                if all(w in wset for w in pw):
                    if len(pw) == 1 and len(words) > 6:
                        continue
                    score = len(pw) * 10 + (2 if p in text else 0)
                    if score > best_score:
                        best, best_score = entry, score
        return best

    def respond(self, text):
        raw = str(text or "").strip()
        if not raw:
            return "Please type something."
        norm = self.normalize(raw)
        prefix = ""
        if re.sub(r"\s+", " ", raw).lower() != norm.lower() and re.search(r"[A-Za-z]", norm):
            prefix = "[Read as: %s]\n" % norm
        low = norm.lower()

        m = re.match(r"^(?:translate|tafsiri)\s*[:\-]?\s*(.+)$", low, re.S)
        if m:
            return prefix + self.translate(m.group(1))
        m = re.match(r"^(?:summarize|summarise|fupisha|summary)\s*[:\-]?\s*(.+)$", norm, re.S | re.I)
        if m:
            return prefix + self.summarize(m.group(1))
        m = re.match(r"^(?:correct|spell|fix)\s*[:\-]\s*(.+)$", low, re.S)
        if m:
            return prefix + "Corrected: " + self.fix_spelling(m.group(1))
        m = re.match(r"^teach\s*[:\-]\s*(.+?)\s*=\s*(.+)$", norm, re.S | re.I)
        if m:
            q = re.sub(r"[^a-z0-9 ]", "", m.group(1).lower()).strip()
            self.learned[q] = m.group(2).strip()
            self._save_learned()
            return "Thank you! I learned that. Ask me: " + m.group(1).strip()

        key = re.sub(r"[^a-z0-9 ]", "", low).strip()
        if key and self.learned:
            hit = difflib.get_close_matches(key, list(self.learned.keys()), n=1, cutoff=0.85)
            if hit:
                return prefix + self.learned[hit[0]]

        res = self.math_try(low)
        if res:
            return prefix + res

        for p in SAFETY_PATTERNS:
            if p in low:
                return SAFETY_REPLY

        fixed = self.fix_spelling(low)
        lang = self.detect_language(fixed)
        en_text = self.sw_to_en_text(fixed)
        extra = ""
        if fixed != low:
            extra = "[Corrected: %s]\n" % fixed

        if re.search(r"\b(what time|the time|saa ngapi|time now|current time)\b", en_text):
            now = datetime.now().strftime("%H:%M")
            return prefix + extra + (("Saa ni %s." % now) if lang == "sw" else ("The time is %s." % now))
        if re.search(r"\b(what date|the date|todays date|what is today|which day|what day)\b", en_text) or \
                ("date" in en_text.split() and len(en_text.split()) <= 4):
            en, sw = _today_answer()
            return prefix + extra + (sw if lang == "sw" else en)

        if "capital" in en_text:
            for country in sorted(CAPITALS, key=lambda c: -len(c)):
                if re.search(r"\b%s\b" % re.escape(country), en_text):
                    return prefix + extra + "The capital of %s is %s." % (country.title(), CAPITALS[country])

        entry = self.match_kb(en_text)
        if entry:
            patterns, en, sw = entry
            ans = en() if callable(en) else (en, sw)
            if isinstance(ans, tuple):
                en_a, sw_a = ans
            else:
                en_a, sw_a = ans, None
            reply = sw_a if (lang == "sw" and sw_a) else en_a
            return prefix + extra + reply

        if lang == "sw":
            return (prefix + extra + "Samahani, bado sielewi vizuri. Jaribu kuuliza kwa njia nyingine, "
                    "au nifundishe kwa: teach: swali = jibu")
        return (prefix + extra + "I'm not sure about that yet. Try asking in another way, or teach me with:\n"
                "teach: your question = the answer")

    def details(self):
        return ("Name: %s  v%s\nMode: 100%% offline\nLanguages: English + Swahili (%d Swahili words/phrases)\n"
                "Knowledge topics: %d\nVocabulary (spelling check): %d words\nLearned from you: %d facts\n\n"
                "Skills:\n- Greetings, emotions & attitudes\n- General & special knowledge (Kenya, government, science, tech, health)\n"
                "- Auto spelling correction\n- Fancy fonts to normal text\n- Translate (translate ...)\n"
                "- Summarize (summarize ...)\n- Calculator inside chat (e.g. 12*(3+4), sqrt(81))\n"
                "- Time, date, jokes, motivation\n- Learn new facts (teach: question = answer)"
                % (self.NAME, self.VERSION, len(SW_TO_EN), len(KB), len(self.vocab), len(self.learned)))


AI = PrimeMind()

# ============================================================
# ===== UI =====
# ============================================================
CHAT = []          # {"who": "you"/"ai", "text": str, "t": str}
POPUP_STACK = []
TORCH_STATE = {"on": False}


def load_chat():
    global CHAT
    try:
        if STORE.exists("chat_history"):
            CHAT = list(STORE.get("chat_history")["items"])
    except Exception:
        CHAT = []


def save_chat():
    try:
        STORE.put("chat_history", items=CHAT[-200:])
    except Exception:
        pass


load_chat()


def fsize(extra=0):
    return sp(get_font_size() + extra)


class AutoLabel(Label):
    def __init__(self, **kw):
        kw.setdefault("size_hint_y", None)
        kw.setdefault("color", get_text_color())
        kw.setdefault("halign", "left")
        kw.setdefault("valign", "top")
        kw.setdefault("font_size", fsize())
        super(AutoLabel, self).__init__(**kw)
        self.bind(width=self._w, texture_size=self._t)

    def _w(self, *a):
        self.text_size = (self.width, None)

    def _t(self, *a):
        self.height = self.texture_size[1] + dp(8)


class SButton(Button):
    def __init__(self, **kw):
        kw.setdefault("font_size", fsize())
        super(SButton, self).__init__(**kw)
        self.background_normal = ""
        self.background_down = ""
        self.background_color = (0, 0, 0, 0)
        self.halign = "center"
        self.valign = "middle"
        self.bind(pos=self.redraw, size=self.redraw, state=self.redraw)
        self.bind(size=self._ts)
        self.apply_style()

    def _ts(self, *a):
        self.text_size = (max(0, self.width - dp(6)), self.height)

    def apply_style(self):
        self.color = get_btn_text_color()
        fn = get_font_name()
        if fn:
            self.font_name = fn
        self.redraw()

    def redraw(self, *a):
        self.canvas.before.clear()
        with self.canvas.before:
            c = get_btn_color()
            if self.state == "down":
                c = tuple(min(1, x * 1.4 + 0.1) for x in c[:3]) + (1,)
            Color(*c)
            rounded = get_btn_shape() == "Rounded"
            if rounded:
                RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(14)])
            else:
                Rectangle(pos=self.pos, size=self.size)
            Color(*get_btn_border())
            if rounded:
                Line(rounded_rectangle=(self.x, self.y, self.width, self.height, dp(14)), width=1.2)
            else:
                Line(rectangle=(self.x, self.y, self.width, self.height), width=1.2)


class ThemedBox(BoxLayout):
    def __init__(self, **kw):
        super(ThemedBox, self).__init__(**kw)
        with self.canvas.before:
            Color(*get_bg())
            self._r = Rectangle(pos=self.pos, size=self.size)
            Color(*get_btn_border())
            self._l = Line(rectangle=(self.x, self.y, self.width, self.height), width=1.2)
        self.bind(pos=self._u, size=self._u)

    def _u(self, *a):
        self._r.pos = self.pos
        self._r.size = self.size
        self._l.rectangle = (self.x, self.y, self.width, self.height)


class Panel(BoxLayout):
    def __init__(self, **kw):
        super(Panel, self).__init__(**kw)
        with self.canvas.before:
            Color(*panel_color())
            self._r = Rectangle(pos=self.pos, size=self.size)
            Color(*get_btn_border())
            self._l = Line(rectangle=(self.x, self.y, self.width, self.height), width=1.2)
        self.bind(pos=self._u, size=self._u)

    def _u(self, *a):
        self._r.pos = self.pos
        self._r.size = self.size
        self._l.rectangle = (self.x, self.y, self.width, self.height)


def make_input(**kw):
    kw.setdefault("font_size", fsize())
    ti = TextInput(**kw)
    ti.foreground_color = get_text_color()
    ti.background_color = panel_color()
    ti.cursor_color = get_text_color()
    ti.hint_text_color = tuple(list(get_text_color()[:3]) + [0.5])
    return ti


def open_popup(title, content, size_hint=(0.96, 0.9), on_close=None):
    """All windows (Options, Calculator, Multimedia...) are opened with this."""
    box = ThemedBox(orientation="vertical", padding=dp(6), spacing=dp(6))
    header = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(6))
    lbl = Label(text=title, bold=True, color=get_text_color(), font_size=sp(16), halign="left", valign="middle")
    lbl.bind(size=lambda w, s: setattr(w, "text_size", s))
    header.add_widget(lbl)
    mv = ModalView(size_hint=size_hint, auto_dismiss=False, background="",
                   background_color=(0, 0, 0, 0), overlay_color=(0, 0, 0, 0.6))
    xb = SButton(text="X", size_hint_x=None, width=dp(48))
    xb.bind(on_release=lambda *_: mv.dismiss())
    header.add_widget(xb)
    box.add_widget(header)
    box.add_widget(content)
    mv.add_widget(box)

    def _closed(*_):
        if mv in POPUP_STACK:
            POPUP_STACK.remove(mv)
        if on_close:
            try:
                on_close()
            except Exception:
                pass

    mv.bind(on_dismiss=_closed)
    POPUP_STACK.append(mv)
    mv.open()
    return mv


def scroll_column(spacing=6):
    sv = ScrollView()
    col = BoxLayout(orientation="vertical", size_hint_y=None, spacing=dp(spacing), padding=dp(4))
    col.bind(minimum_height=col.setter("height"))
    sv.add_widget(col)
    return sv, col


def info_popup(title, text):
    sv, col = scroll_column()
    col.add_widget(AutoLabel(text=text))
    return open_popup(title, sv, size_hint=(0.94, 0.8))


def confirm_popup(title, message, on_yes, yes_text="YES"):
    box = BoxLayout(orientation="vertical", spacing=dp(10), padding=dp(8))
    box.add_widget(Label(text=message, color=get_text_color(), font_size=fsize(), halign="center",
                         valign="middle", text_size=(Window.width * 0.8, None)))
    row = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(8))
    holder = {}
    yes = SButton(text=yes_text)
    no = SButton(text="CANCEL")

    def _yes(*_):
        holder["p"].dismiss()
        on_yes()

    yes.bind(on_release=_yes)
    no.bind(on_release=lambda *_: holder["p"].dismiss())
    row.add_widget(yes)
    row.add_widget(no)
    box.add_widget(row)
    holder["p"] = open_popup(title, box, size_hint=(0.88, 0.4))


def ext_filter(exts):
    exts = tuple(x.lower() for x in exts)
    return lambda folder, fname: fname.lower().endswith(exts)


def pick_file(title, callback, exts=None, start=None, multiselect=False):
    start = start or get_storage_path()
    if not os.path.isdir(start):
        start = str(Path.home())
    chooser = FileChooserListView(path=start, multiselect=multiselect,
                                  filters=[ext_filter(exts)] if exts else [])
    box = BoxLayout(orientation="vertical", spacing=dp(6))
    box.add_widget(chooser)
    row = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(6))
    holder = {}
    ok = SButton(text="SELECT")
    cancel = SButton(text="CANCEL")

    def _ok(*_):
        if chooser.selection:
            sel = list(chooser.selection)
            holder["p"].dismiss()
            callback(sel if multiselect else sel[0])

    ok.bind(on_release=_ok)
    cancel.bind(on_release=lambda *_: holder["p"].dismiss())
    row.add_widget(ok)
    row.add_widget(cancel)
    box.add_widget(row)
    holder["p"] = open_popup(title, box)


# ============================================================
# ANDROID HELPERS (Quick open)
# ============================================================
def android_activity():
    if not JNIUS_OK:
        return None
    for cn in ("org.kivy.android.PythonActivity", "org.renpy.android.PythonActivity"):
        try:
            act = autoclass(cn).mActivity
            if act:
                return act
        except Exception:
            continue
    return None


def run_intent(action, uri=None, mime=None, category=None):
    act = android_activity()
    if not act:
        return False, "Android activity not available here (needs Android with pyjnius)."
    try:
        Intent = autoclass("android.content.Intent")
        Uri = autoclass("android.net.Uri")
        it = Intent(action)
        if uri:
            it.setData(Uri.parse(uri))
        if mime:
            it.setType(mime)
        if category:
            it.addCategory(category)
        it.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
        act.startActivity(it)
        return True, "Opened"
    except Exception as ex:
        return False, "Could not open: %s" % ex


def set_torch(on):
    act = android_activity()
    if not act:
        return False, "Torch needs Android (pyjnius)."
    try:
        Context = autoclass("android.content.Context")
        cm = cast("android.hardware.camera2.CameraManager", act.getSystemService(Context.CAMERA_SERVICE))
        ids = cm.getCameraIdList()
        cm.setTorchMode(ids[0], bool(on))
        TORCH_STATE["on"] = bool(on)
        return True, "Torch ON" if on else "Torch OFF"
    except Exception as ex:
        return False, "Torch error: %s" % ex


# ============================================================
# SOUND RECORDER
# ============================================================
class Recorder:
    def __init__(self):
        self.rec = None
        self.path = None
        self.using = None

    def start(self):
        ensure_dir(REC_DIR)
        name = "REC_%s" % datetime.now().strftime("%Y%m%d_%H%M%S")
        if JNIUS_OK:
            try:
                MR = autoclass("android.media.MediaRecorder")
                AS = autoclass("android.media.MediaRecorder$AudioSource")
                OF = autoclass("android.media.MediaRecorder$OutputFormat")
                AE = autoclass("android.media.MediaRecorder$AudioEncoder")
                self.path = os.path.join(REC_DIR, name + ".m4a")
                r = MR()
                r.setAudioSource(AS.MIC)
                r.setOutputFormat(OF.MPEG_4)
                r.setAudioEncoder(AE.AAC)
                r.setOutputFile(self.path)
                r.prepare()
                r.start()
                self.rec = r
                self.using = "jnius"
                return True, "Recording..."
            except Exception as ex:
                print("MediaRecorder failed:", ex)
        if PLYER_OK and audio:
            try:
                self.path = os.path.join(REC_DIR, name + ".3gp")
                audio.file_path = self.path
                audio.start()
                self.using = "plyer"
                return True, "Recording..."
            except Exception as ex:
                return False, "Recorder error: %s" % ex
        return False, "Sound recorder is not available on this device."

    def stop(self):
        try:
            if self.using == "jnius" and self.rec:
                self.rec.stop()
                self.rec.release()
            elif self.using == "plyer":
                audio.stop()
        except Exception as ex:
            return False, "Stop error: %s" % ex
        finally:
            self.rec = None
            self.using = None
        return True, "Saved: %s" % os.path.basename(self.path or "")


# ============================================================
# PATTERN PAD (draw 3x3 pattern)
# ============================================================
class PatternPad(Widget):
    def __init__(self, on_done=None, **kw):
        super(PatternPad, self).__init__(**kw)
        self.on_done = on_done
        self.seq = []
        self.pt = None
        self.bind(pos=self.redraw, size=self.redraw)

    def dots(self):
        size = min(self.width, self.height)
        ox = self.x + (self.width - size) / 2.0
        oy = self.y + (self.height - size) / 2.0
        step = size / 3.0
        pts = []
        for r in range(3):
            for c in range(3):
                pts.append((ox + step * (c + 0.5), oy + step * (2 - r + 0.5)))
        return pts, step

    def hit(self, x, y):
        pts, step = self.dots()
        for i, (dx, dy) in enumerate(pts):
            if math.hypot(x - dx, y - dy) < step * 0.32 and i not in self.seq:
                self.seq.append(i)

    def clear_pattern(self):
        self.seq = []
        self.pt = None
        self.redraw()

    def redraw(self, *a):
        self.canvas.clear()
        pts, step = self.dots()
        col = get_text_color()
        with self.canvas:
            Color(col[0], col[1], col[2], 0.25)
            Rectangle(pos=self.pos, size=self.size)
            for i, (dx, dy) in enumerate(pts):
                if i in self.seq:
                    Color(0.2, 0.8, 1, 1)
                    Ellipse(pos=(dx - step * 0.14, dy - step * 0.14), size=(step * 0.28, step * 0.28))
                else:
                    Color(col[0], col[1], col[2], 1)
                    Ellipse(pos=(dx - step * 0.07, dy - step * 0.07), size=(step * 0.14, step * 0.14))
            if self.seq:
                Color(0.2, 0.8, 1, 1)
                line = []
                for i in self.seq:
                    line.extend(pts[i])
                if self.pt:
                    line.extend(self.pt)
                Line(points=line, width=dp(2.5))

    def on_touch_down(self, touch):
        if self.collide_point(*touch.pos):
            touch.grab(self)
            self.seq = []
            self.pt = touch.pos
            self.hit(*touch.pos)
            self.redraw()
            return True
        return super(PatternPad, self).on_touch_down(touch)

    def on_touch_move(self, touch):
        if touch.grab_current is self:
            self.pt = touch.pos
            self.hit(*touch.pos)
            self.redraw()
            return True
        return super(PatternPad, self).on_touch_move(touch)

    def on_touch_up(self, touch):
        if touch.grab_current is self:
            touch.ungrab(self)
            self.pt = None
            self.redraw()
            code = "".join(str(i + 1) for i in self.seq)
            if self.on_done:
                self.on_done(code if len(self.seq) >= 4 else "")
            return True
        return super(PatternPad, self).on_touch_up(touch)


# ============================================================
# CALCULATOR  (CASIO fx-82MS 2nd edition, S-V.P.A.M.)
# ============================================================

class CalculatorWidget(BoxLayout):
    ROWS = [
        [("SHIFT", "@SHIFT", "SHIFT", "@SHIFT"), ("DEG", "@MODE", "DEG", "@MODE"),
         ("M+", "@M+", "M-", "@M-"), ("MR", "@MR", "MR", "@MR"), ("MC", "@MC", "MC", "@MC")],
        [("sin", "sin(", "sin-1", "asin("), ("cos", "cos(", "cos-1", "acos("), ("tan", "tan(", "tan-1", "atan("),
         ("log", "log(", "10^x", "10^("), ("ln", "ln(", "e^x", "e^(")],
        [("x^2", "^2", "x^3", "^3"), ("x^y", "^", "y-root", "^(1/"), ("sqrt", "sqrt(", "cbrt", "cbrt("),
         ("1/x", "1/(", "nCr", "ncr("), ("x!", "!", "nPr", "npr(")],
        [("(", "(", "(", "("), (")", ")", ")", ")"), ("pi", "pi", "e", "e"), (",", ",", ",", ","), ("%", "%", "%", "%")],
        [("7", "7", "7", "7"), ("8", "8", "8", "8"), ("9", "9", "9", "9"), ("DEL", "@DEL", "DEL", "@DEL"), ("AC", "@AC", "AC", "@AC")],
        [("4", "4", "4", "4"), ("5", "5", "5", "5"), ("6", "6", "6", "6"), ("x", "*", "x", "*"), ("/", "/", "/", "/")],
        [("1", "1", "1", "1"), ("2", "2", "2", "2"), ("3", "3", "3", "3"), ("+", "+", "+", "+"), ("-", "-", "-", "-")],
        [("0", "0", "0", "0"), (".", ".", ".", "."), ("Ans", "ans", "Ans", "ans"), ("(-)", "(-", "(-)", "(-"), ("=", "@EQ", "=", "@EQ")],
    ]

    def __init__(self, **kw):
        super(CalculatorWidget, self).__init__(orientation="vertical", spacing=dp(4), **kw)
        self.engine = AI.calc
        self.expr = ""
        self.shift = False
        self.just_done = False
        self.keys = []

        disp = Panel(orientation="vertical", size_hint_y=0.24, padding=dp(6))
        self.status = Label(text="", size_hint_y=None, height=dp(18), color=accent_color(),
                            font_size=sp(12), halign="left", valign="middle")
        self.status.bind(size=lambda w, s: setattr(w, "text_size", s))
        self.l_expr = Label(text="", color=get_text_color(), font_size=sp(20), halign="right", valign="middle")
        self.l_expr.bind(size=lambda w, s: setattr(w, "text_size", s))
        self.l_res = Label(text="0", color=get_text_color(), font_size=sp(34), bold=True, halign="right", valign="middle")
        self.l_res.bind(size=lambda w, s: setattr(w, "text_size", s))
        disp.add_widget(self.status)
        disp.add_widget(self.l_expr)
        disp.add_widget(self.l_res)
        self.add_widget(disp)

        grid = GridLayout(cols=5, spacing=dp(4), size_hint_y=0.76)
        for row in self.ROWS:
            for spec in row:
                b = SButton(text=spec[0], font_size=sp(13))
                b.bind(on_release=lambda w, s=spec: self.press(s))
                grid.add_widget(b)
                self.keys.append((b, spec))
        self.add_widget(grid)
        self.refresh()

    def refresh(self):
        for b, spec in self.keys:
            if spec[1] == "@MODE":
                b.text = self.engine.angle
            else:
                b.text = spec[2] if self.shift else spec[0]
        disp = self.expr.replace("*", "×").replace("/", "÷")
        self.l_expr.text = disp
        flags = []
        if self.shift:
            flags.append("SHIFT")
        flags.append(self.engine.angle)
        if self.engine.memory:
            flags.append("M")
        self.status.text = "   ".join(flags)

    def press(self, spec):
        key = spec[3] if self.shift else spec[1]
        was_shift = self.shift
        if key == "@SHIFT":
            self.shift = not self.shift
        elif key == "@MODE":
            self.engine.cycle_angle()
        elif key == "@AC":
            self.expr = ""
            self.l_res.text = "0"
            self.just_done = False
        elif key == "@DEL":
            self.expr = self.expr[:-1]
        elif key == "@EQ":
            self.equals()
        elif key in ("@M+", "@M-"):
            try:
                val = self.engine.evaluate(self.expr) if self.expr else self.engine.ans
                self.engine.memory += val if key == "@M+" else -val
                self.l_res.text = CalcEngine.fmt(val)
            except CalcError as ex:
                self.l_res.text = str(ex)
        elif key == "@MR":
            self.insert("m")
        elif key == "@MC":
            self.engine.memory = 0
        else:
            self.insert(key)
        if was_shift and key != "@SHIFT":
            self.shift = False
        self.refresh()

    def insert(self, text):
        if self.just_done:
            if text[0] in "+-*/^!%":
                self.expr = "ans"
            else:
                self.expr = ""
            self.just_done = False
        self.expr += text

    def equals(self):
        try:
            val = self.engine.evaluate(self.expr)
            self.l_res.text = CalcEngine.fmt(val)
            self.just_done = True
        except CalcError as ex:
            self.l_res.text = str(ex)


class Casio2ndEdWidget(BoxLayout):
    """CASIO fx-82MS 2nd Edition S-V.P.A.M. (fed from KHADRID SUPER APP)."""

    def __init__(self, **kw):
        super(Casio2ndEdWidget, self).__init__(orientation="vertical", padding=dp(6), spacing=dp(4), **kw)
        self.power = True
        self.expr = ""
        self.cursor_pos = 0
        self.cursor_visible = True
        self.ans = 0
        self.mem = 0
        self.shift = False
        self.alpha = False
        self.mode = "DEG"
        self.disp_mode = "NORM"
        self.fix_digits = 2
        self.hyp = False
        self.sto = False
        self.rcl = False
        self.eng = False
        self.vars = {k: 0 for k in ("A", "B", "C", "D", "E", "F", "X", "Y", "M")}
        self.history = []
        self.hist_idx = 0
        self.btn_map = {}
        self._blink_ev = Clock.schedule_interval(self.blink_cursor, 0.5)

        self.shift_labels = {
            "x⁻¹": "x!", "nPr": "nCr", "Pol(": "Rec(", "x³": "∛",
            "ab/c": "d/c", "√": "∛", "x²": "√", "x√": "^",
            "log": "10ˣ", "ln": "eˣ", "(-)": "A", "°,,,": "B",
            "hyp": "ahyp", "sin": "sin⁻¹", "cos": "cos⁻¹", "tan": "tan⁻¹",
            "RCL": "STO", "ENG": "←ENG", "(": "X", ")": "Y",
            ",": ";", "M+": "M-", "7": "CONST", "8": "CONV",
            "9": "CLR", "DEL": "INS", "AC": "OFF", "0": "Rnd",
            ".": "Ran#", "EXP": "π", "Ans": "DRG▶", "MODE": "CLR", "On": "OFF",
        }
        self.alpha_labels = {
            "x⁻¹": "e", "nPr": "M", "Pol(": "F", "(-)": "A", "°,,,": "B",
            "sin": "A", "cos": "B", "tan": "C", "log": "D", "ln": "E",
            "(": "X", ")": "Y", "hyp": "F", "M+": "M", "EXP": "e",
            ",": ":", "x³": "F",
        }

        top = BoxLayout(size_hint_y=None, height=dp(36))
        top.add_widget(Label(text="CASIO", bold=True, font_size=sp(18), color=(1, 1, 1, 1)))
        mid = BoxLayout(orientation="vertical")
        mid.add_widget(Label(text="fx-82MS", bold=True, font_size=sp(14), color=(1, 1, 1, 1)))
        mid.add_widget(Label(text="2nd EDITION S-V.P.A.M.", font_size=sp(8), color=(0.78, 0.84, 1, 1)))
        top.add_widget(mid)
        top.add_widget(Label(text="NATURAL\nDISPLAY", font_size=sp(8), color=(1, 0.84, 0, 1), bold=True))
        self.add_widget(top)

        screen_box = FloatLayout(size_hint_y=0.22)
        with screen_box.canvas.before:
            Color(0.82, 0.90, 0.78, 1)
            self.rect = RoundedRectangle(pos=screen_box.pos, size=screen_box.size, radius=[dp(8)])
        screen_box.bind(
            pos=lambda a, b: setattr(self.rect, "pos", b),
            size=lambda a, b: setattr(self.rect, "size", b),
        )
        inner = BoxLayout(orientation="vertical", padding=dp(8), spacing=dp(1), size_hint=(1, 1), pos_hint={"x": 0, "y": 0})
        self.ind_label = Label(text="", font_size=sp(9), bold=True, color=(0, 0, 0, 1), halign="left", size_hint_y=0.24)
        self.ind_label.bind(size=self.ind_label.setter("text_size"))
        self.input_label = Label(text="", font_size=sp(22), bold=True, color=(0, 0, 0, 1), halign="right", valign="middle", size_hint_y=0.38)
        self.input_label.bind(size=self.input_label.setter("text_size"))
        self.output_label = Label(text="0", font_size=sp(20), color=(0, 0, 0, 1), halign="right", size_hint_y=0.38)
        self.output_label.bind(size=self.output_label.setter("text_size"))
        inner.add_widget(self.ind_label)
        inner.add_widget(self.input_label)
        inner.add_widget(self.output_label)
        screen_box.add_widget(inner)
        self.power_label = Label(text="", font_size=sp(30), bold=True, italic=True, color=(0.25, 0.25, 0.25, 1), halign="right", valign="bottom", size_hint=(0.5, 0.5), pos_hint={"x": 0.5, "y": 0})
        self.power_label.bind(size=self.power_label.setter("text_size"))
        screen_box.add_widget(self.power_label)
        self.add_widget(screen_box)

        keys = BoxLayout(orientation="vertical", spacing=dp(3), size_hint_y=0.78)

        def btn(text, func, bg=(0.85, 0.85, 0.85, 1), fg=(0, 0, 0, 1), fs=13):
            b = Button(text=text, font_size=sp(fs), bold=True, background_normal="", background_color=bg, color=fg, size_hint=(1, 1), halign="center")
            b.bind(on_press=lambda inst, t=text: func(t))
            b.original_bg = bg
            b.original_fg = fg
            self.btn_map[text] = b
            return b

        def nav_btn(text, func):
            b = Button(text=text, font_size=sp(16), bold=True, background_normal="", background_color=(0.12, 0.12, 0.12, 1), color=(1, 1, 1, 1), size_hint=(1, 1))
            b.bind(on_press=lambda inst: func())
            return b

        def row(cols, widgets):
            g = GridLayout(cols=cols, spacing=dp(3), size_hint_y=1)
            for w in widgets:
                g.add_widget(w)
            return g

        keys.add_widget(row(5, [
            btn("SHIFT", lambda t: self.do_shift(), bg=(0.1, 0.1, 0.1, 1), fg=(1, 1, 1, 1), fs=11),
            btn("ALPHA", lambda t: self.do_alpha(), bg=(0.1, 0.1, 0.1, 1), fg=(1, 1, 1, 1), fs=11),
            btn("Δ", lambda t: self.move_up(), bg=(0.1, 0.1, 0.1, 1), fg=(1, 1, 1, 1)),
            btn("MODE", lambda t: self.do_mode(), bg=(0.1, 0.1, 0.1, 1), fg=(1, 1, 1, 1), fs=11),
            btn("On", lambda t: self.do_on(), bg=(0.1, 0.1, 0.1, 1), fg=(1, 1, 1, 1)),
        ]))
        nav = BoxLayout(spacing=dp(3), size_hint_y=0.75)
        nav.add_widget(nav_btn("<", self.move_left))
        nav.add_widget(Label(text="◉", color=(1, 0.84, 0, 1), bold=True, font_size=sp(13)))
        nav.add_widget(nav_btn(">", self.move_right))
        keys.add_widget(nav)
        keys.add_widget(row(5, [
            btn("x⁻¹", lambda t: self.insert("^(-1)"), bg=(0.29, 0.29, 0.29, 1), fg=(1, 1, 1, 1)),
            btn("nPr", lambda t: self.insert("P"), bg=(0.29, 0.29, 0.29, 1), fg=(1, 1, 1, 1)),
            btn("∇", lambda t: self.move_down(), bg=(0.1, 0.1, 0.1, 1), fg=(1, 1, 1, 1)),
            btn("Pol(", lambda t: self.insert("Pol("), bg=(0.29, 0.29, 0.29, 1), fg=(1, 1, 1, 1), fs=11),
            btn("x³", lambda t: self.insert("^3"), bg=(0.29, 0.29, 0.29, 1), fg=(1, 1, 1, 1)),
        ]))
        keys.add_widget(row(6, [
            btn("ab/c", lambda t: self.insert("/"), fs=11),
            btn("√", lambda t: self.insert("sqrt(")),
            btn("x²", lambda t: self.insert("^2")),
            btn("x√", lambda t: self.insert("xroot"), fs=11),
            btn("log", lambda t: self.insert("log(")),
            btn("ln", lambda t: self.insert("ln(")),
        ]))
        keys.add_widget(row(6, [
            btn("(-)", lambda t: self.insert("(-)"), fs=11),
            btn("°,,,", lambda t: self.insert("°"), fs=11),
            btn("hyp", lambda t: self.do_hyp(), fs=11),
            btn("sin", lambda t: self.insert("sin(")),
            btn("cos", lambda t: self.insert("cos(")),
            btn("tan", lambda t: self.insert("tan(")),
        ]))
        keys.add_widget(row(6, [
            btn("RCL", lambda t: self.do_rcl_mode(), bg=(0.1, 0.1, 0.1, 1), fg=(1, 1, 1, 1), fs=11),
            btn("ENG", lambda t: self.do_eng(), bg=(0.1, 0.1, 0.1, 1), fg=(1, 1, 1, 1), fs=11),
            btn("(", lambda t: self.insert("(")),
            btn(")", lambda t: self.insert(")")),
            btn(",", lambda t: self.insert(",")),
            btn("M+", lambda t: self.do_mplus(), fs=11),
        ]))
        keys.add_widget(row(5, [
            btn("7", lambda t: self.insert("7")),
            btn("8", lambda t: self.insert("8")),
            btn("9", lambda t: self.insert("9")),
            btn("DEL", lambda t: self.do_del(), bg=(0.76, 0.17, 0.17, 1), fg=(1, 1, 1, 1), fs=11),
            btn("AC", lambda t: self.do_ac(), bg=(0.76, 0.17, 0.17, 1), fg=(1, 1, 1, 1)),
        ]))
        keys.add_widget(row(5, [
            btn("4", lambda t: self.insert("4")),
            btn("5", lambda t: self.insert("5")),
            btn("6", lambda t: self.insert("6")),
            btn("×", lambda t: self.insert("*")),
            btn("÷", lambda t: self.insert("/")),
        ]))
        keys.add_widget(row(5, [
            btn("1", lambda t: self.insert("1")),
            btn("2", lambda t: self.insert("2")),
            btn("3", lambda t: self.insert("3")),
            btn("+", lambda t: self.insert("+")),
            btn("-", lambda t: self.insert("-")),
        ]))
        keys.add_widget(row(5, [
            btn("0", lambda t: self.insert("0")),
            btn(".", lambda t: self.insert(".")),
            btn("EXP", lambda t: self.insert("*10^"), fs=11),
            btn("Ans", lambda t: self.insert("Ans"), fs=11),
            btn("=", lambda t: self.do_equal(), fs=16),
        ]))
        self.add_widget(keys)
        self.update_indicators()

    def stop_clock(self):
        if self._blink_ev:
            self._blink_ev.cancel()
            self._blink_ev = None

    def power_on(self):
        self.power = True
        self.expr = ""
        self.cursor_pos = 0
        self.output_label.text = "0"
        self.power_label.text = ""
        self.update_indicators()

    def power_off(self):
        self.power = False
        self.shift = self.alpha = self.hyp = self.sto = self.rcl = False
        self.expr = ""
        self.cursor_pos = 0
        self.ind_label.text = ""
        self.input_label.text = ""
        self.output_label.text = ""
        self.power_label.text = "CASIO"
        self.update_button_labels()

    def update_button_labels(self):
        for main, button in self.btn_map.items():
            if self.power and self.shift and main in self.shift_labels:
                button.text = self.shift_labels[main]
                button.background_color = (1, 0.84, 0, 1)
                button.color = (0, 0, 0, 1)
            elif self.power and self.alpha and main in self.alpha_labels:
                button.text = self.alpha_labels[main]
                button.background_color = (1, 0.2, 0.2, 1)
                button.color = (1, 1, 1, 1)
            else:
                button.text = main
                button.background_color = button.original_bg
                button.color = button.original_fg

    def blink_cursor(self, dt):
        if not self.power:
            return
        self.cursor_visible = not self.cursor_visible
        self.update_display_only()

    def update_display_only(self):
        if not self.power:
            self.input_label.text = ""
            return
        cur = "|" if self.cursor_visible else " "
        self.input_label.text = self.expr[:self.cursor_pos] + cur + self.expr[self.cursor_pos:]

    def update_indicators(self):
        if not self.power:
            return
        parts = [
            "S" if self.shift else "·",
            "A" if self.alpha else "·",
            "M" if self.mem != 0 else "·",
            "STO" if self.sto else "···",
            "RCL" if self.rcl else "···",
            "hyp" if self.hyp else "···",
            "ENG" if self.eng else "···",
            self.disp_mode,
            self.mode,
        ]
        self.ind_label.text = " ".join(parts)
        self.update_display_only()

    def do_shift(self):
        if not self.power:
            return
        self.shift = not self.shift
        self.alpha = False
        self.output_label.text = "SHIFT ACTIVE" if self.shift else ""
        self.update_button_labels()
        self.update_indicators()

    def do_alpha(self):
        if not self.power:
            return
        self.alpha = not self.alpha
        self.shift = False
        self.output_label.text = "ALPHA ACTIVE" if self.alpha else ""
        self.update_button_labels()
        self.update_indicators()

    def do_hyp(self):
        if not self.power:
            return
        self.hyp = not self.hyp
        self.output_label.text = "hyp ACTIVE" if self.hyp else ""
        self.update_indicators()

    def do_on(self):
        if not self.power:
            self.power_on()
            return
        self.expr = ""
        self.cursor_pos = 0
        self.output_label.text = "0"
        self.shift = self.alpha = self.hyp = self.sto = self.rcl = False
        self.update_button_labels()
        self.update_indicators()

    def do_mode(self):
        if not self.power:
            return
        if self.shift:
            self.shift = False
            self.expr = ""
            self.cursor_pos = 0
            self.mem = 0
            self.ans = 0
            self.vars = {k: 0 for k in self.vars}
            self.output_label.text = "CLR - All Clear"
            self.update_button_labels()
            self.update_indicators()
            return
        order = ["DEG", "RAD", "GRD"]
        self.mode = order[(order.index(self.mode) + 1) % len(order)]
        self.output_label.text = f"MODE: {self.mode}"
        self.update_indicators()

    def do_ac(self):
        if not self.power:
            return
        if self.shift:
            self.power_off()
            return
        self.expr = ""
        self.cursor_pos = 0
        self.output_label.text = "0"
        self.update_indicators()

    def do_del(self):
        if not self.power:
            return
        if self.expr and self.cursor_pos > 0:
            self.expr = self.expr[:self.cursor_pos - 1] + self.expr[self.cursor_pos:]
            self.cursor_pos -= 1
        self.update_indicators()

    def move_left(self):
        if self.power and self.cursor_pos > 0:
            self.cursor_pos -= 1
            self.cursor_visible = True
            self.update_indicators()

    def move_right(self):
        if self.power and self.cursor_pos < len(self.expr):
            self.cursor_pos += 1
            self.cursor_visible = True
            self.update_indicators()

    def move_up(self):
        if self.power and self.history:
            self.hist_idx = max(0, self.hist_idx - 1)
            self.expr = self.history[self.hist_idx]
            self.cursor_pos = len(self.expr)
            self.update_indicators()

    def move_down(self):
        if self.power and self.history:
            self.hist_idx = min(len(self.history) - 1, self.hist_idx + 1)
            self.expr = self.history[self.hist_idx]
            self.cursor_pos = len(self.expr)
            self.update_indicators()

    def do_rcl_mode(self):
        if not self.power:
            return
        if self.shift:
            self.shift = False
            self.sto = True
            self.rcl = False
            self.output_label.text = "STO - press A-F, X, Y, M"
            self.update_button_labels()
        else:
            self.rcl = True
            self.sto = False
            self.output_label.text = "RCL - press variable"
        self.update_indicators()

    def do_eng(self):
        if not self.power:
            return
        self.eng = not self.eng
        try:
            v = float(self.output_label.text)
            self.output_label.text = format(v, ".2e") if self.eng else str(v)
        except Exception:
            self.output_label.text = "ENG ACTIVE" if self.eng else ""
        self.update_indicators()

    def do_mplus(self):
        if not self.power:
            return
        if self.alpha:
            self.alpha = False
            self.update_button_labels()
            s = str(self.vars["M"])
            self.expr = self.expr[:self.cursor_pos] + s + self.expr[self.cursor_pos:]
            self.cursor_pos += len(s)
            self.update_indicators()
            return
        try:
            v = self.calc(self.expr)
            if self.shift:
                self.mem -= v
                self.shift = False
                self.update_button_labels()
                self.output_label.text = f"M- : {self.mem}"
            else:
                self.mem += v
                self.output_label.text = f"M+ : {self.mem}"
            self.vars["M"] = self.mem
        except Exception:
            self.output_label.text = "Error"
        self.update_indicators()

    def insert(self, s):
        if not self.power:
            return
        var_map = {"sin(": "A", "cos(": "B", "tan(": "C", "log(": "D", "ln(": "E"}
        if self.sto and s in var_map:
            var = var_map[s]
            try:
                self.vars[var] = self.calc(self.expr)
                self.output_label.text = f"{var} = {self.vars[var]}"
            except Exception:
                self.output_label.text = "Error"
            self.sto = False
            self.update_indicators()
            return
        if self.rcl and s in var_map:
            s = str(self.vars[var_map[s]])
            self.rcl = False
        else:
            self.rcl = False

        if self.shift:
            mp = {
                "^(-1)": "!", "P": "C", "Pol(": "Rec(", "^3": "cbrt(", "/": "d/c",
                "sqrt(": "cbrt(", "^2": "sqrt(", "xroot": "**", "log(": "10^(",
                "ln(": "e^(", "sin(": "asin(", "cos(": "acos(", "tan(": "atan(",
                "(": "X", ")": "Y", ",": ";", "*10^": "pi", "0": "Rnd", ".": "Ran#",
            }
            s = mp.get(s, s)
            self.shift = False
            self.update_button_labels()
        elif self.alpha:
            mp = {
                "sin(": "A", "cos(": "B", "tan(": "C", "log(": "D", "ln(": "E",
                "(": "X", ")": "Y", "^(-1)": "e", "P": "M", "Pol(": "F",
            }
            var = mp.get(s, s)
            s = str(self.vars[var]) if var in self.vars else (str(math.e) if var == "e" else var)
            self.alpha = False
            self.update_button_labels()

        if self.hyp:
            hyp_map = {"sin(": "sinh(", "cos(": "cosh(", "tan(": "tanh(", "asin(": "asinh("}
            s = hyp_map.get(s, s)
            self.hyp = False

        if s == "(-)":
            s = "-"
        self.expr = self.expr[:self.cursor_pos] + s + self.expr[self.cursor_pos:]
        self.cursor_pos += len(s)
        self.cursor_visible = True
        self.update_indicators()

    def calc(self, e):
        s = e.replace("Ans", f"({self.ans})").replace("pi", "(math.pi)")
        s = s.replace("Rnd", "(round(random.random(),3))").replace("Ran#", "(random.random())")
        s = s.replace("sqrt(", "math.sqrt(").replace("cbrt(", "((lambda x: x**(1/3))(")
        s = s.replace("log(", "math.log10(").replace("ln(", "math.log(")
        s = s.replace("10^(", "(10**(").replace("e^(", "(math.e**(")
        f = "math.pi/180*" if self.mode == "DEG" else ("math.pi/200*" if self.mode == "GRD" else "")
        s = s.replace("sin(", f"math.sin({f}").replace("cos(", f"math.cos({f}").replace("tan(", f"math.tan({f}")
        s = s.replace("asin(", "math.asin(").replace("acos(", "math.acos(").replace("atan(", "math.atan(")
        s = s.replace("°", "*(math.pi/180)").replace("Pol(", "math.hypot(").replace("Rec(", "math.hypot(")
        s = s.replace("^", "**").replace("d/c", "/")
        s = re.sub(r"(\d+)P(\d+)", lambda m: f"(math.perm({m.group(1)},{m.group(2)}))", s)
        s = re.sub(r"(\d+)C(\d+)", lambda m: f"(math.comb({m.group(1)},{m.group(2)}))", s)
        s = re.sub(r"(\d+)!", lambda m: f"(math.factorial({m.group(1)}))", s)
        return eval(s, {"math": math, "random": random, "__builtins__": {}})

    def format_out(self, v):
        if self.disp_mode == "FIX":
            return f"{v:.{self.fix_digits}f}"
        if self.disp_mode == "SCI":
            return f"{v:.{self.fix_digits}e}"
        if isinstance(v, float) and v.is_integer():
            return str(int(v))
        return str(round(v, 10))

    def do_equal(self):
        if not self.power:
            return
        try:
            v = self.calc(self.expr)
            if any(x in self.expr for x in ("asin", "acos", "atan")):
                if self.mode == "DEG":
                    v = v * 180 / math.pi
                elif self.mode == "GRD":
                    v = v * 200 / math.pi
            self.ans = v
            self.output_label.text = self.format_out(v)
            self.history.append(self.expr)
            self.hist_idx = len(self.history) - 1
            self.cursor_pos = len(self.expr)
        except Exception:
            self.output_label.text = "Syntax ERROR"
        self.update_indicators()


# ============================================================
# QR CODE GENERATOR WIDGET (fed from KHADRID SUPER APP)
# ============================================================
class QRGeneratorWidget(BoxLayout):
    def __init__(self, **kw):
        super(QRGeneratorWidget, self).__init__(orientation="vertical", spacing=dp(6), padding=dp(4), **kw)
        self.current_theme = get_qr_theme()
        self.last_data = ""

        if not QR_OK:
            self.add_widget(AutoLabel(text="qrcode module not installed.\nIn Pydroid run: pip install qrcode[pil]"))
            return

        top = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(6))
        sp_theme = Spinner(text=self.current_theme, values=("Light", "Dark", "Green", "Blue"), size_hint_x=0.55)
        sp_theme.bind(text=lambda w, v: self.apply_theme(v))
        top.add_widget(sp_theme)
        self.theme_lbl = Label(text="Saved", color=get_text_color(), font_size=sp(12))
        top.add_widget(self.theme_lbl)
        self.add_widget(top)

        self.input_text = make_input(hint_text="Type here... Example: NAME: Daniel Wagura Wachira",
                                     multiline=True, size_hint_y=None, height=dp(82))
        self.add_widget(self.input_text)

        row = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(6))
        gen_btn = SButton(text="GENERATE QR")
        gen_btn.bind(on_release=lambda *_: self.make_qr())
        save_btn = SButton(text="SAVE AS IMAGE")
        save_btn.bind(on_release=lambda *_: self.save_qr_as_image())
        row.add_widget(gen_btn)
        row.add_widget(save_btn)
        self.add_widget(row)

        self.qr_image = Image(source="", size_hint_y=1)
        self.add_widget(self.qr_image)
        self.status = AutoLabel(text="Type something above, then press GENERATE QR.")
        self.add_widget(self.status)

    def _build_qr_img(self, data, box_size=10):
        qr = qrcode.QRCode(box_size=box_size, border=4)
        qr.add_data(data)
        qr.make(fit=True)
        palette = {
            "Dark": ("white", "black"),
            "Green": ("darkgreen", "white"),
            "Blue": ("darkblue", "white"),
        }
        fill_color, back_color = palette.get(self.current_theme, ("black", "white"))
        return qr.make_image(fill_color=fill_color, back_color=back_color)

    def make_qr(self):
        data = self.input_text.text.strip()
        if not data:
            self.status.text = "Please type something first!"
            return
        self.last_data = data
        img = self._build_qr_img(data, box_size=10)
        dl_dir = os.path.join(get_storage_path(), "Download")
        ensure_dir(dl_dir)
        path = os.path.join(dl_dir, "Khadrid_QR.png")
        img.save(path)
        self.qr_image.source = path
        self.qr_image.reload()
        self.status.text = "Done! Saved to %s" % path

    def save_qr_as_image(self):
        if not self.last_data:
            self.status.text = "Generate QR first, then Save as Image!"
            return
        try:
            img = self._build_qr_img(self.last_data, box_size=12)
            stamp = time.strftime("%Y%m%d_%H%M%S")
            qdir = _qr_folder()
            pic_path = os.path.join(qdir, f"Khadrid_QR_{stamp}.png")
            dl_dir = os.path.join(get_storage_path(), "Download")
            ensure_dir(dl_dir)
            dl_path = os.path.join(dl_dir, f"Khadrid_QR_{stamp}.png")
            img.save(pic_path)
            img.save(dl_path)
            self.qr_image.source = pic_path
            self.qr_image.reload()
            self.status.text = f"Saved: {pic_path}"
        except Exception as e:
            self.status.text = "Error: %s" % e

    def apply_theme(self, theme):
        self.current_theme = theme
        set_qr_theme(theme)
        self.theme_lbl.text = f"Theme: {theme}"
        if self.last_data:
            self.make_qr()


# ============================================================
# FREQUENCY DISPLAY & LIFE COUNTER (fed from KHADRID SUPER APP)
# ============================================================
class FrequencyDisplay(Widget):
    def __init__(self, **kwargs):
        super(FrequencyDisplay, self).__init__(**kwargs)
        self.bars = 32
        self.values = [0.1] * self.bars
        self.is_playing = False
        self.bass = self.mid = self.treble = 0.5
        self.volume = 0.7
        self._ev = Clock.schedule_interval(self.update_bars, 0.05)
        self.bind(size=self.draw, pos=self.draw)

    def stop_clock(self):
        if self._ev:
            self._ev.cancel()
            self._ev = None

    def update_bars(self, dt):
        for i in range(self.bars):
            eq_val = self.bass if i < 11 else (self.mid if i < 22 else self.treble)
            if self.is_playing:
                target = random.random() * eq_val * self.volume + 0.05
                self.values[i] = self.values[i] * 0.5 + target * 0.5
            else:
                self.values[i] = max(0.02, self.values[i] * 0.92)
        self.draw()

    def get_color(self, i):
        cname = str(SETTINGS.get("freq_theme", "Neon Green"))
        if cname == "Rainbow":
            hue = i / float(self.bars)
            return (hue, 1 - hue, 0.5, 1)
        return FREQ_THEMES.get(cname, (0, 1, 0.5, 1))

    def draw(self, *args):
        self.canvas.clear()
        ftype = str(SETTINGS.get("freq_type", "Bars"))
        with self.canvas:
            Color(0, 0, 0, 0.6)
            Rectangle(pos=self.pos, size=self.size)
            if ftype == "Bars":
                bar_w = self.width / float(self.bars)
                for i, val in enumerate(self.values):
                    Color(*self.get_color(i))
                    Rectangle(pos=(self.x + i * bar_w + 2, self.y), size=(max(2, bar_w - 4), max(5, val * self.height * 1.6)))
            elif ftype == "Wave":
                pts = []
                for i, val in enumerate(self.values):
                    pts.extend([self.x + (i / float(self.bars - 1)) * self.width, self.y + self.height / 2 + (val - 0.3) * self.height])
                Color(*self.get_color(0))
                Line(points=pts, width=2)
            elif ftype == "Spectrum":
                bar_w = self.width / float(self.bars)
                for i, val in enumerate(self.values):
                    h = max(4, val * self.height * 0.75)
                    Color(*self.get_color(i))
                    Rectangle(pos=(self.x + i * bar_w + 2, self.y + self.height / 2 - h), size=(max(2, bar_w - 4), h * 2))
            elif ftype == "Circle":
                cx, cy = self.x + self.width / 2.0, self.y + self.height / 2.0
                r = min(self.width, self.height) * 0.25
                for i, val in enumerate(self.values):
                    rad = math.radians((i / float(self.bars)) * 360.0)
                    Color(*self.get_color(i))
                    Line(points=[cx + math.cos(rad) * r, cy + math.sin(rad) * r, cx + math.cos(rad) * (r + val * self.height * 0.6), cy + math.sin(rad) * (r + val * self.height * 0.6)], width=2)
                Color(*self.get_color(0))
                Ellipse(pos=(cx - r, cy - r), size=(r * 2, r * 2))
            else:
                bar_w = self.width / float(self.bars)
                for i, val in enumerate(self.values):
                    x = self.x + i * bar_w + bar_w / 2.0
                    Color(*self.get_color(i))
                    Line(points=[x, self.y, x, self.y + max(5, val * self.height * 1.6)], width=1.5)


class LifeCounterWidget(BoxLayout):
    def __init__(self, **kw):
        super(LifeCounterWidget, self).__init__(orientation="vertical", spacing=dp(8), padding=dp(6), **kw)
        self.add_widget(AutoLabel(text="Khadrid Life Counter — How Long Have You Lived on Earth?", bold=True))
        sv, box = scroll_column(4)
        self.lbl_s = self._row(box, "Seconds:")
        self.lbl_m = self._row(box, "Minutes:")
        self.lbl_h = self._row(box, "Hours:")
        self.lbl_d = self._row(box, "Days:")
        self.lbl_mo = self._row(box, "Months:")
        self.lbl_y = self._row(box, "Years:")
        self.add_widget(sv)

        row = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(6))
        self.age_in = make_input(hint_text="Age in years, e.g. 18", input_filter="float", multiline=False)
        btn = SButton(text="CALCULATE", size_hint_x=0.4)
        btn.bind(on_release=self.calc)
        row.add_widget(self.age_in)
        row.add_widget(btn)
        self.add_widget(row)

    def _row(self, parent, title):
        r = BoxLayout(size_hint_y=None, height=dp(38))
        r.add_widget(Label(text=title, color=get_text_color(), bold=True, halign="left", valign="middle"))
        v = Label(text="---", color=accent_color(), bold=True, halign="right", valign="middle")
        r.add_widget(v)
        parent.add_widget(r)
        return v

    def calc(self, *a):
        try:
            raw = self.age_in.text.strip()
            if not raw:
                self.lbl_s.text = "Enter age first!"
                return
            age = float(raw.split()[0])
            self.lbl_s.text = f"{age * 31579200:,.0f}"
            self.lbl_m.text = f"{age * 526320:,.0f}"
            self.lbl_h.text = f"{age * 8772:,.0f}"
            self.lbl_d.text = f"{age * 365.5:,.1f}"
            self.lbl_mo.text = f"{age * 12:,.0f}"
            self.lbl_y.text = f"{age:,.1f}"
        except Exception:
            self.lbl_s.text = "Invalid number!"


# ============================================================
# ====================  MAIN APP  ============================
# ============================================================
def find_cover():
    names = ["1795329132692.jpg", "cover.jpg"]
    folders = [BASE_DIR, os.getcwd(), get_storage_path(), os.path.join(get_storage_path(), "Download"),
               os.path.join(get_storage_path(), "Pictures"), os.path.join(get_storage_path(), "DCIM"),
               os.path.join(get_storage_path(), "Documents")]
    for fo in folders:
        for n in names:
            p = os.path.join(fo, n)
            if os.path.isfile(p):
                return p
    bi = get_bg_image()
    return bi if bi and os.path.isfile(bi) else None


class KhadriPrimeApp(App):
    title = "KHADRI PRIME app"

    # ---------------- build / screens ----------------
    def build(self):
        Window.clearcolor = get_bg()
        Window.softinput_mode = "below_target"
        Window.bind(on_keyboard=self.on_key)
        self.sm = ScreenManager(transition=FadeTransition(duration=0.25))
        for n in ("cover", "lock", "loading", "main"):
            self.sm.add_widget(Screen(name=n))
        self.sound = None
        self.sound_pos = 0
        self.recorder = Recorder()
        self.display_label = None
        self.display_scroll = None
        self.input = None
        self.actions = {}
        self.show_cover()
        return self.sm

    def on_start(self):
        Clock.schedule_once(lambda dt: ask_permissions(), 0.5)

    def set_screen(self, name, widget):
        scr = self.sm.get_screen(name)
        scr.clear_widgets()
        scr.add_widget(widget)
        self.sm.current = name

    def on_key(self, window, key, *args):
        if key == 27:  # Android BACK
            self.go_back()
            return True
        return False

    # ---------------- cover page ----------------
    def show_cover(self):
        Window.clearcolor = get_bg()
        root = FloatLayout()
        cover = find_cover()
        if cover:
            root.add_widget(Image(source=cover, allow_stretch=True, keep_ratio=False,
                                  size_hint=(1, 1), pos_hint={"x": 0, "y": 0}))
        else:
            root.add_widget(Label(text="KHADRI PRIME", font_size=sp(34), bold=True, color=get_text_color(),
                                  pos_hint={"center_x": 0.5, "center_y": 0.6}))
            root.add_widget(Label(text="(put 1795329132692.jpg next to this file)", font_size=sp(12),
                                  color=get_text_color(), pos_hint={"center_x": 0.5, "center_y": 0.5}))
        btn = SButton(text="CONTINUE", size_hint=(None, None), size=(dp(200), dp(54)),
                      pos_hint={"center_x": 0.5, "y": 0.04})
        btn.bind(on_release=self.after_cover)
        root.add_widget(btn)
        root.opacity = 0
        self.set_screen("cover", root)
        Animation(opacity=1, duration=0.8).start(root)

    def after_cover(self, *a):
        if is_app_locked():
            self.show_lock()
        else:
            self.start_loading()

    # ---------------- lock screen ----------------
    def show_lock(self):
        sv, col = scroll_column(10)
        col.add_widget(Label(text="KHADRI PRIME - LOCKED", font_size=sp(20), bold=True, color=get_text_color(),
                             size_hint_y=None, height=dp(50)))
        self.lock_msg = Label(text="Enter your security to continue", color=get_text_color(),
                              size_hint_y=None, height=dp(30), font_size=fsize())
        col.add_widget(self.lock_msg)
        self.lock_pin = self.lock_pw = None
        if get_pin():
            self.lock_pin = make_input(hint_text="PIN", password=True, multiline=False, input_filter="int",
                                       size_hint_y=None, height=dp(48))
            col.add_widget(self.lock_pin)
        if get_password():
            self.lock_pw = make_input(hint_text="Password", password=True, multiline=False,
                                      size_hint_y=None, height=dp(48))
            col.add_widget(self.lock_pw)
        if get_pattern():
            col.add_widget(Label(text="Draw your pattern", color=get_text_color(), size_hint_y=None, height=dp(26)))
            pad = PatternPad(on_done=self.lock_pattern_done, size_hint_y=None, height=dp(280))
            col.add_widget(pad)
        un = SButton(text="UNLOCK", size_hint_y=None, height=dp(52))
        un.bind(on_release=self.try_unlock)
        ex = SButton(text="EXIT", size_hint_y=None, height=dp(48))
        ex.bind(on_release=lambda *_: self.stop())
        col.add_widget(un)
        col.add_widget(ex)
        root = BoxLayout(padding=dp(12))
        root.add_widget(sv)
        self.set_screen("lock", root)

    def lock_pattern_done(self, code):
        if not code:
            self.lock_msg.text = "Pattern too short (min 4 dots)"
            return
        if check_pattern_code(code):
            self.unlock_ok()
        else:
            self.lock_msg.text = "Wrong pattern. Try again."

    def try_unlock(self, *a):
        ok = False
        if self.lock_pin is not None and check_pin_code(self.lock_pin.text):
            ok = True
        if self.lock_pw is not None and check_password_code(self.lock_pw.text):
            ok = True
        if ok:
            self.unlock_ok()
        else:
            self.lock_msg.text = "Wrong PIN / password. Try again."

    def unlock_ok(self):
        self.start_loading()

    # ---------------- loading ----------------
    def start_loading(self):
        box = BoxLayout(orientation="vertical", padding=dp(30), spacing=dp(14))
        box.add_widget(Widget())
        box.add_widget(Label(text="KHADRI PRIME", font_size=sp(30), bold=True, color=get_text_color()))
        box.add_widget(Label(text="Loading PRIME-MIND AI...", font_size=fsize(), color=get_text_color()))
        pb = ProgressBar(max=100, value=0, size_hint_y=None, height=dp(20))
        pct = Label(text="0%", font_size=sp(22), color=get_text_color())
        box.add_widget(pb)
        box.add_widget(pct)
        box.add_widget(Widget())
        self.set_screen("loading", box)

        def step(dt):
            pb.value = min(100, pb.value + 2)
            pct.text = "%d%%" % int(pb.value)
            if pb.value >= 100:
                self.show_main()
                return False
            return True

        Clock.schedule_interval(step, 0.03)

    # ---------------- main screen ----------------
    def show_main(self):
        Window.clearcolor = get_bg()
        self.set_screen("main", self.build_main())
        self.refresh_display()

    def build_main(self):
        root = BoxLayout(orientation="vertical", padding=dp(8), spacing=dp(6))

        top = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(6))
        b_opt = SButton(text="OPTIONS", size_hint_x=0.34)
        b_opt.bind(on_release=lambda *_: self.open_options())
        b_close = SButton(text="CLOSE APP", size_hint_x=0.34)
        b_close.bind(on_release=lambda *_: self.stop())
        top.add_widget(b_opt)
        top.add_widget(Widget())
        top.add_widget(b_close)
        root.add_widget(top)

        # AI DISPLAY OUTPUT (rectangle)
        panel = Panel(orientation="vertical", size_hint_y=0.30, padding=dp(4))
        self.display_scroll = ScrollView()
        self.display_label = AutoLabel(text="")
        self.display_scroll.add_widget(self.display_label)
        panel.add_widget(self.display_scroll)
        root.add_widget(panel)

        # TYPE BOX + SEND
        row = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(6))
        self.input = make_input(hint_text="Type here.......", multiline=False)
        self.input.bind(on_text_validate=self.on_send)
        b_send = SButton(text="SEND", size_hint_x=None, width=dp(86))
        b_send.bind(on_release=self.on_send)
        row.add_widget(self.input)
        row.add_widget(b_send)
        root.add_widget(row)

        # CENTER BUTTONS
        grid = GridLayout(cols=3, rows=3, spacing=dp(6), size_hint_y=0.5)

        def mk(text, fn):
            b = SButton(text=text, font_size=sp(get_font_size() - 1))
            b.bind(on_release=lambda *_: fn())
            return b

        grid.add_widget(Widget())
        grid.add_widget(mk("CALCULATOR", self.open_calculator))
        grid.add_widget(Widget())
        grid.add_widget(mk("CONVERSATION\nMODE", self.open_conversation))
        grid.add_widget(mk("MULTIMEDIA", self.open_multimedia))
        grid.add_widget(mk("FILE\nBACKUP", self.open_backup))
        grid.add_widget(Widget())
        grid.add_widget(mk("QUICK OPEN", self.open_quick))
        grid.add_widget(Widget())
        root.add_widget(grid)

        # CONTROL BUTTONS
        ctl = BoxLayout(size_hint_y=None, height=dp(52), spacing=dp(6))
        for txt, fn in (("HOME", self.go_home), ("RECENT", self.go_recent), ("BACK", self.go_back)):
            b = SButton(text=txt)
            b.bind(on_release=lambda w, f=fn: f())
            ctl.add_widget(b)
        root.add_widget(ctl)

        self.actions = {
            "Options": self.open_options, "Calculator": self.open_calculator,
            "Conversation Mode": self.open_conversation, "Multimedia": self.open_multimedia,
            "File Backup": self.open_backup, "Quick Open": self.open_quick,
            "Settings": self.open_settings, "My Info": self.open_myinfo,
            "AI Details": self.open_ai_details, "About App": self.open_about, "Help": self.open_help,
        }
        return root

    # ---------------- chat ----------------
    def add_chat(self, you, reply):
        t = get_now_datetime()
        CHAT.append({"who": "you", "text": you, "t": t})
        CHAT.append({"who": "ai", "text": reply, "t": t})
        save_chat()

    def refresh_display(self):
        if not self.display_label:
            return
        if not CHAT:
            self.display_label.text = ("PRIME-MIND AI is ready (offline).\n"
                                       "Karibu! Type a message below. Andika ujumbe hapa chini.")
        else:
            lines = []
            for m in CHAT[-6:]:
                lines.append(("You: " if m["who"] == "you" else "PRIME-MIND: ") + m["text"])
            self.display_label.text = "\n\n".join(lines)
        Clock.schedule_once(lambda dt: setattr(self.display_scroll, "scroll_y", 0), 0.1)

    def ask_ai(self, msg):
        low = msg.strip().lower()
        if low in ("clear chat", "clear", "futa"):
            CHAT.clear()
            save_chat()
            return None
        reply = AI.respond(msg)
        self.add_chat(msg, reply)
        return reply

    def on_send(self, *a):
        msg = self.input.text.strip()
        if not msg:
            return
        self.input.text = ""
        self.ask_ai(msg)
        self.refresh_display()
        Clock.schedule_once(lambda dt: setattr(self.input, "focus", True), 0.1)

    # ---------------- control buttons ----------------
    def go_home(self):
        for p in list(POPUP_STACK):
            p.dismiss()
        if self.sm.current != "main":
            return
        self.refresh_display()

    def go_back(self):
        if POPUP_STACK:
            POPUP_STACK[-1].dismiss()
        elif self.display_label is not None and self.sm.current == "main":
            pass

    def go_recent(self):
        names = get_recent_list()
        sv, col = scroll_column()
        if not names:
            col.add_widget(AutoLabel(text="No recent items yet."))
        holder = {}
        for n in names:
            b = SButton(text=n, size_hint_y=None, height=dp(48))

            def _open(w, name=n):
                holder["p"].dismiss()
                fn = self.actions.get(name)
                if fn:
                    fn()

            b.bind(on_release=_open)
            col.add_widget(b)
        if names:
            cl = SButton(text="CLEAR RECENT", size_hint_y=None, height=dp(48))
            cl.bind(on_release=lambda *_: (clear_recent(), holder["p"].dismiss()))
            col.add_widget(cl)
        holder["p"] = open_popup("RECENT", sv, size_hint=(0.92, 0.7))

    def refresh_ui(self, reopen=None):
        for p in list(POPUP_STACK):
            p.dismiss()
        Window.clearcolor = get_bg()
        if self.sm.current == "main":
            self.set_screen("main", self.build_main())
            self.refresh_display()
        if reopen:
            Clock.schedule_once(lambda dt: reopen(), 0.2)

    # ---------------- OPTIONS ----------------
    def open_options(self):
        add_to_recent("Options")
        sv, col = scroll_column(8)
        items = [("SETTINGS", self.open_settings), ("MY INFO", self.open_myinfo),
                 ("AI DETAILS", self.open_ai_details), ("ABOUT APP", self.open_about),
                 ("HELP", self.open_help), ("RESTART APP", self.restart_app)]
        holder = {}
        for text, fn in items:
            b = SButton(text=text, size_hint_y=None, height=dp(56))
            b.bind(on_release=lambda w, f=fn: (holder["p"].dismiss(), f()))
            col.add_widget(b)
        holder["p"] = open_popup("OPTIONS", sv, size_hint=(0.9, 0.7))

    def restart_app(self):
        for p in list(POPUP_STACK):
            p.dismiss()
        self.stop_media()
        self.show_cover()

    # ---------------- SETTINGS ----------------
    def open_settings(self):
        add_to_recent("Settings")
        sv, col = scroll_column(8)
        for text, fn in (("BACKGROUND THEME", self.open_theme), ("BUTTON SETTINGS", self.open_button_settings),
                         ("PIN, PASSWORD & PATTERN", self.open_security), ("RESET APP", self.open_reset)):
            b = SButton(text=text, size_hint_y=None, height=dp(56))
            b.bind(on_release=lambda w, f=fn: f())
            col.add_widget(b)
        open_popup("SETTINGS", sv, size_hint=(0.92, 0.7))

    def swatches(self, col, title, colors, on_pick):
        col.add_widget(AutoLabel(text=title, bold=True))
        g = GridLayout(cols=min(7, len(colors)), size_hint_y=None, height=dp(46), spacing=dp(4))
        for name, c in colors:
            b = Button(background_normal="", background_color=c, text="")
            b.bind(on_release=lambda w, cc=c: on_pick(cc))
            g.add_widget(b)
        col.add_widget(g)

    def open_theme(self):
        sv, col = scroll_column(8)

        def pick(c):
            set_setting("bg_color", rgba_to_list(c))
            set_setting("bg_type", "color")
            self.refresh_ui(self.open_settings)

        self.swatches(col, "LUMINOUS COLOURS", RAINBOW, pick)
        self.swatches(col, "DARK COLOURS", [(n, dark_version(c)) for n, c in RAINBOW], pick)
        self.swatches(col, "PURE COLOURS (Black / White)", [("Black", (0, 0, 0, 1)), ("White", (1, 1, 1, 1))], pick)
        open_popup("BACKGROUND THEME", sv, size_hint=(0.94, 0.7))

    def open_button_settings(self):
        sv, col = scroll_column(8)

        def pick_btn(c):
            set_setting("btn_color", rgba_to_list(c))
            self.refresh_ui(self.open_settings)

        def pick_txt(c):
            set_setting("btn_text_color", rgba_to_list(c))
            self.refresh_ui(self.open_settings)

        base = RAINBOW + [("Black", (0, 0, 0, 1)), ("White", (1, 1, 1, 1))]
        self.swatches(col, "BUTTON COLOUR - Luminous", RAINBOW, pick_btn)
        self.swatches(col, "BUTTON COLOUR - Dark", [(n, dark_version(c)) for n, c in RAINBOW], pick_btn)
        self.swatches(col, "BUTTON COLOUR - Pure", [("Black", (0, 0, 0, 1)), ("White", (1, 1, 1, 1))], pick_btn)
        self.swatches(col, "BUTTON TEXT COLOUR", base[:7], pick_txt)
        self.swatches(col, "BUTTON TEXT COLOUR - Black / White", base[7:], pick_txt)

        col.add_widget(AutoLabel(text="BUTTON SHAPE", bold=True))
        sp_shape = Spinner(text=get_btn_shape(), values=("Rectangle", "Rounded"), size_hint_y=None, height=dp(44))
        sp_shape.bind(text=lambda w, v: (set_setting("btn_shape", v), self.refresh_ui(self.open_settings)))
        col.add_widget(sp_shape)
        col.add_widget(AutoLabel(text="TEXT SIZE", bold=True))
        sp_size = Spinner(text=str(get_font_size()), values=("12", "13", "14", "15", "16", "18"),
                          size_hint_y=None, height=dp(44))
        sp_size.bind(text=lambda w, v: (set_setting("font_size", safe_int(v, 14)), self.refresh_ui(self.open_settings)))
        col.add_widget(sp_size)
        open_popup("BUTTON SETTINGS", sv, size_hint=(0.94, 0.8))

    # ---------------- security ----------------
    def open_security(self):
        sv, col = scroll_column(8)
        status = AutoLabel(text="")
        col.add_widget(status)

        def upd():
            status.text = "PIN: %s   Password: %s   Pattern: %s" % (
                "SET" if get_pin() else "not set", "SET" if get_password() else "not set",
                "SET" if get_pattern() else "not set")

        def sync_lock():
            SETTINGS["app_lock"] = is_app_locked()
            save_settings()
            upd()

        upd()
        col.add_widget(AutoLabel(text="PIN (digits only, min 4)", bold=True))
        pin = make_input(hint_text="New PIN", password=True, multiline=False, input_filter="int",
                         size_hint_y=None, height=dp(46))
        col.add_widget(pin)

        def save_pin(*_):
            if len(pin.text) >= 4:
                set_setting("pin", pin.text)
                pin.text = ""
                sync_lock()
                status.text += "\nPIN saved."
            else:
                status.text += "\nPIN must be at least 4 digits."

        b = SButton(text="SAVE PIN", size_hint_y=None, height=dp(46))
        b.bind(on_release=save_pin)
        col.add_widget(b)

        col.add_widget(AutoLabel(text="PASSWORD (min 4 characters)", bold=True))
        pw = make_input(hint_text="New password", password=True, multiline=False, size_hint_y=None, height=dp(46))
        col.add_widget(pw)

        def save_pw(*_):
            if len(pw.text) >= 4:
                set_setting("password", pw.text)
                pw.text = ""
                sync_lock()
                status.text += "\nPassword saved."
            else:
                status.text += "\nPassword must be at least 4 characters."

        b = SButton(text="SAVE PASSWORD", size_hint_y=None, height=dp(46))
        b.bind(on_release=save_pw)
        col.add_widget(b)

        col.add_widget(AutoLabel(text="PATTERN: draw at least 4 dots, then draw it again to confirm", bold=True))
        state = {"first": ""}
        msg = AutoLabel(text="Draw pattern now")

        def pat_done(code):
            if not code:
                msg.text = "Too short - connect at least 4 dots."
                return
            if not state["first"]:
                state["first"] = code
                msg.text = "Draw the same pattern again to confirm."
                Clock.schedule_once(lambda dt: pad.clear_pattern(), 0.4)
            elif state["first"] == code:
                set_setting("pattern", code)
                state["first"] = ""
                msg.text = "Pattern saved!"
                sync_lock()
            else:
                state["first"] = ""
                msg.text = "Patterns did not match. Start again."
                Clock.schedule_once(lambda dt: pad.clear_pattern(), 0.4)

        pad = PatternPad(on_done=pat_done, size_hint_y=None, height=dp(260))
        col.add_widget(pad)
        col.add_widget(msg)

        rm = SButton(text="REMOVE ALL SECURITY", size_hint_y=None, height=dp(50))

        def remove_all(*_):
            SETTINGS["pin"] = ""
            SETTINGS["password"] = ""
            SETTINGS["pattern"] = ""
            SETTINGS["app_lock"] = False
            save_settings()
            upd()
            status.text += "\nAll security removed."

        rm.bind(on_release=remove_all)
        col.add_widget(rm)
        open_popup("PIN, PASSWORD & PATTERN", sv, size_hint=(0.95, 0.9))

    def open_reset(self):
        def do_reset():
            global SETTINGS
            SETTINGS.clear()
            SETTINGS.update(DEFAULT_SETTINGS)
            try:
                if os.path.exists(SETTINGS_FILE):
                    os.remove(SETTINGS_FILE)
                STORE.clear()
            except Exception:
                pass
            CHAT.clear()
            AI.learned = {}
            clear_recent()
            save_settings()
            self.restart_app()

        confirm_popup("RESET APP", "Reset ALL settings, security, chat history and learned facts?\n"
                                   "(Your backup files are NOT deleted.)", do_reset, "YES, RESET")

    # ---------------- info windows ----------------
    def open_myinfo(self):
        add_to_recent("My Info")
        sv, col = scroll_column()
        total, used, free = (0, 0, 0)
        try:
            total, used, free = shutil.disk_usage(get_storage_path())
        except Exception:
            pass
        txt = ("App: KHADRI PRIME app\nOwner name: %s\nDate/Time: %s\nPlatform: %s\nPython: %s\n"
               "Storage free: %.1f GB of %.1f GB\nApp folder:\n%s\nBackup folder:\n%s\n"
               "Security: %s\nChat messages saved: %d" % (
                   SETTINGS.get("owner_name") or "(not set)", get_now_datetime(), kv_platform,
                   pyplatform.python_version(), free / 1e9, total / 1e9, BASE_DIR, BACKUP_DIR,
                   "ON" if is_app_locked() else "OFF", len(CHAT)))
        col.add_widget(AutoLabel(text=txt))
        name = make_input(hint_text="Your name", text=SETTINGS.get("owner_name", ""), multiline=False,
                          size_hint_y=None, height=dp(46))
        col.add_widget(name)
        b = SButton(text="SAVE MY NAME", size_hint_y=None, height=dp(46))
        b.bind(on_release=lambda *_: set_setting("owner_name", name.text.strip()))
        col.add_widget(b)
        open_popup("MY INFO", sv, size_hint=(0.94, 0.8))

    def open_ai_details(self):
        add_to_recent("AI Details")
        info_popup("AI DETAILS", AI.details())

    def open_about(self):
        add_to_recent("About App")
        info_popup("ABOUT APP",
                   "KHADRI PRIME app  v1.0\n\nAn all-in-one offline phone assistant.\n\n"
                   "- PRIME-MIND AI (English + Swahili, offline)\n- Calculator (CASIO fx-82MS style + 2nd Edition)\n"
                   "- QR Code Generator (inside Conversation Mode)\n"
                   "- Multimedia: video, music + EQ/Freq, sound recorder, image viewer, life counter\n"
                   "- File Backup: upload / import + Khadrid Vault PIN\n"
                   "- Quick Open: phone, contacts, messages, files, settings, developer options, torch\n"
                   "- Security: PIN, password and pattern\n- Themes and button styles\n\n"
                   "Created by KHADRI.\nBuilt with Python + Kivy for Pydroid 3.")

    def open_help(self):
        add_to_recent("Help")
        info_popup("HELP",
                   "HOW TO USE\n\n"
                   "Type in the box and press SEND. PRIME-MIND answers in the display.\n\n"
                   "AI COMMANDS\n- translate hello  /  tafsiri habari\n- summarize <long text>  /  fupisha ...\n"
                   "- 12*(3+4)  or  calculate sqrt(81)\n- correct: helo how r yu\n"
                   "- teach: capital of mars = none yet\n- what time is it / leo ni tarehe gani\n- clear chat\n\n"
                   "BUTTONS\nOPTIONS: settings, info, help, restart\nCALCULATOR: fx-82MS classic & 2nd Edition S-V.P.A.M.\n"
                   "CONVERSATION MODE: full chat + QR Code Generator\nMULTIMEDIA: video, music + EQ, recorder, images, life counter\n"
                   "FILE BACKUP: upload/import + Khadrid Vault PIN\n"
                   "QUICK OPEN: phone, contacts, messages, files, settings, developer options, torch\n"
                   "HOME: close all windows   RECENT: reopen last used   BACK: close top window\n\n"
                   "SECURITY\nOPTIONS > SETTINGS > PIN, PASSWORD & PATTERN")

    # ---------------- CALCULATOR (Classic + 2nd Edition) ----------------
    def open_calculator(self):
        add_to_recent("Calculator")
        box = BoxLayout(orientation="vertical", spacing=dp(4))
        tabs = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(4))
        holder = {"casio": None}
        area = BoxLayout()

        def show_classic(*_):
            if holder["casio"]:
                holder["casio"].stop_clock()
                holder["casio"] = None
            area.clear_widgets()
            area.add_widget(CalculatorWidget())

        def show_2nd(*_):
            if holder["casio"]:
                holder["casio"].stop_clock()
                holder["casio"] = None
            area.clear_widgets()
            w = Casio2ndEdWidget()
            holder["casio"] = w
            area.add_widget(w)

        b1 = SButton(text="fx-82MS CLASSIC")
        b2 = SButton(text="2nd EDITION S-V.P.A.M.")
        b1.bind(on_release=show_classic)
        b2.bind(on_release=show_2nd)
        tabs.add_widget(b1)
        tabs.add_widget(b2)
        box.add_widget(tabs)
        box.add_widget(area)
        show_classic()

        def on_close():
            if holder["casio"]:
                holder["casio"].stop_clock()

        open_popup("CALCULATOR  (fx-82MS)", box, size_hint=(0.98, 0.96), on_close=on_close)

    # ---------------- CONVERSATION MODE (Chat + QR Generator) ----------------
    def open_conversation(self):
        add_to_recent("Conversation Mode")
        root = BoxLayout(orientation="vertical", spacing=dp(4))
        tabs = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(4))
        area = BoxLayout()

        def show_chat(*_):
            area.clear_widgets()
            box = BoxLayout(orientation="vertical", spacing=dp(6))
            sv, lst = scroll_column(8)
            box.add_widget(sv)

            def render():
                lst.clear_widgets()
                for m in CHAT[-80:]:
                    who = "You" if m["who"] == "you" else "PRIME-MIND"
                    col = get_text_color() if m["who"] == "you" else accent_color()
                    lst.add_widget(AutoLabel(text="%s:\n%s" % (who, m["text"]), color=col))
                Clock.schedule_once(lambda dt: setattr(sv, "scroll_y", 0), 0.1)

            render()
            row = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(6))
            ti = make_input(hint_text="Type here.......", multiline=False)

            def send(*_):
                msg = ti.text.strip()
                if not msg:
                    return
                ti.text = ""
                self.ask_ai(msg)
                render()
                self.refresh_display()
                Clock.schedule_once(lambda dt: setattr(ti, "focus", True), 0.1)

            ti.bind(on_text_validate=send)
            sb = SButton(text="SEND", size_hint_x=None, width=dp(80))
            sb.bind(on_release=send)
            cb = SButton(text="CLEAR", size_hint_x=None, width=dp(80))
            cb.bind(on_release=lambda *_: (CHAT.clear(), save_chat(), render(), self.refresh_display()))
            row.add_widget(ti)
            row.add_widget(sb)
            row.add_widget(cb)
            box.add_widget(row)
            area.add_widget(box)

        def show_qr(*_):
            area.clear_widgets()
            area.add_widget(QRGeneratorWidget())

        b_chat = SButton(text="CHAT (PRIME-MIND)")
        b_qr = SButton(text="QR GENERATOR")
        b_chat.bind(on_release=show_chat)
        b_qr.bind(on_release=show_qr)
        tabs.add_widget(b_chat)
        tabs.add_widget(b_qr)
        root.add_widget(tabs)
        root.add_widget(area)
        show_chat()
        open_popup("CONVERSATION MODE", root, size_hint=(0.98, 0.96))

    # ---------------- MULTIMEDIA ----------------
    def open_multimedia(self):
        add_to_recent("Multimedia")
        sv, col = scroll_column(8)
        items = [
            ("VIDEO PLAYER", self.video_player),
            ("MUSIC PLAYER", self.music_player),
            ("MUSIC PLAYER (EQ & FREQ)", self.khadrid_music_player),
            ("VIDEO PLAYER (SCANNER)", self.khadrid_video_player),
            ("SOUND RECORDER", self.sound_recorder),
            ("IMAGE VIEWER", self.image_viewer),
            ("IMAGE VIEWER (ZOOM)", self.khadrid_image_viewer),
            ("LIFE COUNTER", self.open_life_counter),
        ]
        for text, fn in items:
            b = SButton(text=text, size_hint_y=None, height=dp(54))
            b.bind(on_release=lambda w, f=fn: f())
            col.add_widget(b)
        open_popup("MULTIMEDIA", sv, size_hint=(0.92, 0.78))

    def stop_media(self):
        try:
            if self.sound:
                self.sound.stop()
                self.sound.unload()
        except Exception:
            pass
        self.sound = None

    def _make_video_player_widget(self, source="", state="stop", size_hint_y=1):
        try:
            vp = VideoPlayer(source=source, state=state, options={"allow_stretch": True}, size_hint_y=size_hint_y)
            if isinstance(vp, Widget):
                return vp
        except Exception:
            pass
        return None

    def video_player(self):
        def play(path):
            box = BoxLayout(orientation="vertical", spacing=dp(6))
            vp = self._make_video_player_widget(source=path, state="play", size_hint_y=1)
            if vp is not None:
                box.add_widget(vp)
            else:
                box.add_widget(AutoLabel(
                    text="Cannot play video inside Kivy on this build (video_ffmpeg/video_ffpyplayer ignored).\n"
                         "File: %s\nTip: open with an external player or check ffpyplayer support for Python 3.13." % path
                ))
                ob = SButton(text="OPEN EXTERNALLY", size_hint_y=None, height=dp(48))
                ob.bind(on_release=lambda *_: run_intent("android.intent.action.VIEW", uri="file://" + path, mime="video/*"))
                box.add_widget(ob)

            def stop():
                try:
                    if vp:
                        vp.state = "stop"
                        vp.unload()
                except Exception:
                    pass

            open_popup("VIDEO: " + get_file_name(path), box, size_hint=(0.98, 0.9), on_close=stop)

        pick_file("Choose a video", play, exts=(".mp4", ".mkv", ".avi", ".3gp", ".webm", ".mov", ".flv"))

    def khadrid_video_player(self):
        box = BoxLayout(orientation="vertical", spacing=dp(6), padding=dp(4))
        state = {"videos": [], "idx": 0, "repeat": "Off"}
        title_lbl = AutoLabel(text="Scanning videos...")
        box.add_widget(title_lbl)

        vid = self._make_video_player_widget(source="", state="stop", size_hint_y=0.52)
        if vid is not None:
            box.add_widget(vid)
        else:
            box.add_widget(Panel(
                orientation="vertical",
                size_hint_y=0.30,
                padding=dp(8),
                children=[AutoLabel(
                    text="Video provider is 'null' on this Pydroid build (ffpyplayer/ffmpeg not active).\n"
                         "Playlist scanning still works; tap any video below to open externally."
                )]
            ))

        seek = Slider(min=0, max=100, value=0, size_hint_y=None, height=dp(32))
        box.add_widget(seek)
        sv, lst = scroll_column(4)
        box.add_widget(sv)

        def play_idx(i):
            if not state["videos"]:
                return
            state["idx"] = i % len(state["videos"])
            p = state["videos"][state["idx"]]
            title_lbl.text = get_file_name(p)
            if vid is not None:
                try:
                    vid.source = p
                    vid.state = "play"
                except Exception as ex:
                    title_lbl.text = f"{get_file_name(p)} (error: {ex})"
            else:
                ok, msg = run_intent("android.intent.action.VIEW", uri="file://" + p, mime="video/*")
                if not ok:
                    title_lbl.text = f"{get_file_name(p)} - {msg}"

        def scan(*_):
            state["videos"] = scan_media_files((".mp4", ".mkv", ".3gp", ".avi", ".mov", ".webm"))
            lst.clear_widgets()
            title_lbl.text = f"Found {len(state['videos'])} videos" if state["videos"] else "No videos found"
            for i, p in enumerate(state["videos"]):
                b = SButton(text=get_file_name(p), size_hint_y=None, height=dp(42))
                b.bind(on_release=lambda w, idx=i: play_idx(idx))
                lst.add_widget(b)

        def rep(*_):
            order = ["Off", "One", "All"]
            state["repeat"] = order[(order.index(state["repeat"]) + 1) % 3]
            title_lbl.text = "Repeat: " + state["repeat"]

        row = GridLayout(cols=5, size_hint_y=None, height=dp(46), spacing=dp(4))
        for t, fn in (
            ("SCAN", scan),
            ("PREV", lambda: play_idx(state["idx"] - 1)),
            ("PLAY", lambda: setattr(vid, "state", "play") if vid is not None else play_idx(state["idx"])),
            ("STOP", lambda: setattr(vid, "state", "stop") if vid is not None else None),
            ("NEXT", lambda: play_idx(state["idx"] + 1)),
        ):
            b = SButton(text=t, font_size=sp(11))
            b.bind(on_release=lambda w, f=fn: f())
            row.add_widget(b)
        box.add_widget(row)
        rb = SButton(text="REPEAT MODE", size_hint_y=None, height=dp(40))
        rb.bind(on_release=rep)
        box.add_widget(rb)

        def tick(dt):
            if vid is not None:
                try:
                    dur = getattr(vid, "duration", 0) or 0
                    pos = getattr(vid, "position", 0) or 0
                    if dur > 0:
                        seek.max = dur
                        seek.value = pos
                        if pos >= dur - 0.5:
                            if state["repeat"] == "One":
                                vid.seek(0)
                                vid.state = "play"
                            elif state["repeat"] == "All":
                                play_idx(state["idx"] + 1)
                except Exception:
                    pass

        ev = Clock.schedule_interval(tick, 0.5)
        Clock.schedule_once(lambda dt: scan(), 0.2)

        def closed():
            ev.cancel()
            if vid is not None:
                try:
                    vid.state = "stop"
                    vid.unload()
                except Exception:
                    pass

        open_popup("VIDEO KHADRID PLAYER", box, size_hint=(0.98, 0.94), on_close=closed)

    def music_player(self):
        box = BoxLayout(orientation="vertical", spacing=dp(8), padding=dp(6))
        name = AutoLabel(text="No song selected")
        timer = Label(text="00:00", color=get_text_color(), size_hint_y=None, height=dp(30), font_size=sp(18))
        box.add_widget(name)
        box.add_widget(timer)

        def tick(dt):
            if self.sound:
                try:
                    p = int(self.sound.get_pos())
                    timer.text = "%02d:%02d" % (p // 60, p % 60)
                except Exception:
                    pass

        def load(path):
            self.stop_media()
            s = SoundLoader.load(path)
            if not s:
                name.text = "Cannot play this file."
                return
            self.sound = s
            self.sound_pos = 0
            name.text = "Now: " + get_file_name(path)
            s.volume = vol.value
            s.play()
            add_to_recent("Multimedia")

        def choose(*_):
            pick_file("Choose a song", load, exts=(".mp3", ".wav", ".ogg", ".m4a", ".flac", ".aac", ".3gp"))

        def play(*_):
            if self.sound:
                self.sound.play()
                if self.sound_pos:
                    self.sound.seek(self.sound_pos)
            else:
                choose()

        def pause(*_):
            if self.sound:
                try:
                    self.sound_pos = self.sound.get_pos()
                    self.sound.stop()
                except Exception:
                    pass

        def stop(*_):
            if self.sound:
                self.sound.stop()
                self.sound_pos = 0
                timer.text = "00:00"

        for text, fn in (("CHOOSE SONG", choose), ("PLAY", play), ("PAUSE", pause), ("STOP", stop)):
            b = SButton(text=text, size_hint_y=None, height=dp(52))
            b.bind(on_release=fn)
            box.add_widget(b)
        box.add_widget(Label(text="Volume", color=get_text_color(), size_hint_y=None, height=dp(24)))
        vol = Slider(min=0, max=1, value=0.8, size_hint_y=None, height=dp(40))
        vol.bind(value=lambda w, v: setattr(self.sound, "volume", v) if self.sound else None)
        box.add_widget(vol)
        box.add_widget(Widget())
        ev = Clock.schedule_interval(tick, 0.5)

        def closed():
            ev.cancel()
            self.stop_media()

        open_popup("MUSIC PLAYER", box, size_hint=(0.94, 0.85), on_close=closed)

    def khadrid_music_player(self):
        box = BoxLayout(orientation="vertical", spacing=dp(6), padding=dp(4))
        state = {"playlist": [], "idx": 0, "playing": False, "repeat": "Off", "vol": 0.7}
        song_lbl = AutoLabel(text="Scanning songs...")
        box.add_widget(song_lbl)

        freq = FrequencyDisplay(size_hint_y=0.28)
        box.add_widget(freq)

        prog_row = BoxLayout(size_hint_y=None, height=dp(32), spacing=dp(6))
        t_lbl = Label(text="00:00", color=get_text_color(), size_hint_x=0.2)
        prog = Slider(min=0, max=100, value=0)
        d_lbl = Label(text="00:00", color=get_text_color(), size_hint_x=0.2)
        prog_row.add_widget(t_lbl)
        prog_row.add_widget(prog)
        prog_row.add_widget(d_lbl)
        box.add_widget(prog_row)

        eq_row = BoxLayout(size_hint_y=None, height=dp(110), spacing=dp(6))
        for name, attr in (("BASS", "bass"), ("MID", "mid"), ("TREBLE", "treble")):
            cbox = BoxLayout(orientation="vertical")
            sl = Slider(min=0, max=1, value=0.5, orientation="vertical")
            sl.bind(value=lambda w, v, a=attr: setattr(freq, a, v))
            cbox.add_widget(sl)
            cbox.add_widget(Label(text=name, color=get_text_color(), font_size=sp(10), size_hint_y=None, height=dp(18)))
            eq_row.add_widget(cbox)
        vol_sl = Slider(min=0, max=1, value=0.7, orientation="vertical")
        vol_sl.bind(value=lambda w, v: (state.__setitem__("vol", v), setattr(freq, "volume", v),
                                        setattr(self.sound, "volume", v) if self.sound else None))
        vcol = BoxLayout(orientation="vertical")
        vcol.add_widget(vol_sl)
        vcol.add_widget(Label(text="VOL", color=get_text_color(), font_size=sp(10), size_hint_y=None, height=dp(18)))
        eq_row.add_widget(vcol)
        box.add_widget(eq_row)

        sv, lst = scroll_column(4)
        box.add_widget(sv)

        def play_idx(i=None):
            if not state["playlist"]:
                scan()
                return
            if i is not None:
                state["idx"] = i % len(state["playlist"])
            self.stop_media()
            p = state["playlist"][state["idx"]]
            s = SoundLoader.load(p)
            if s:
                self.sound = s
                s.volume = state["vol"]
                s.play()
                state["playing"] = True
                freq.is_playing = True
                song_lbl.text = get_file_name(p)
                prog.max = s.length if s.length else 100
                d_lbl.text = f"{int(s.length)}s" if s.length else "00:00"
            else:
                song_lbl.text = "Cannot play: " + get_file_name(p)

        def scan(*_):
            state["playlist"] = scan_media_files((".mp3", ".wav", ".ogg", ".m4a", ".flac", ".aac"))
            lst.clear_widgets()
            song_lbl.text = f"Found {len(state['playlist'])} songs" if state["playlist"] else "No music files found"
            for i, p in enumerate(state["playlist"]):
                b = SButton(text=get_file_name(p), size_hint_y=None, height=dp(40))
                b.bind(on_release=lambda w, idx=i: play_idx(idx))
                lst.add_widget(b)

        def rep(*_):
            order = ["Off", "One", "All"]
            state["repeat"] = order[(order.index(state["repeat"]) + 1) % 3]
            song_lbl.text = "Repeat: " + state["repeat"]

        ctl = GridLayout(cols=5, size_hint_y=None, height=dp(44), spacing=dp(4))
        for t, fn in (
            ("PREV", lambda: play_idx(state["idx"] - 1)),
            ("PLAY", lambda: play_idx()),
            ("PAUSE", lambda: (self.sound.stop() if self.sound else None, setattr(freq, "is_playing", False))),
            ("REP", rep),
            ("NEXT", lambda: play_idx(state["idx"] + 1)),
        ):
            b = SButton(text=t, font_size=sp(10))
            b.bind(on_release=lambda w, f=fn: f())
            ctl.add_widget(b)
        box.add_widget(ctl)

        trow = BoxLayout(size_hint_y=None, height=dp(38), spacing=dp(6))
        sp_col = Spinner(text=str(SETTINGS.get("freq_theme", "Neon Green")), values=list(FREQ_THEMES.keys()))
        sp_col.bind(text=lambda w, v: set_setting("freq_theme", v))
        sp_typ = Spinner(text=str(SETTINGS.get("freq_type", "Bars")), values=FREQ_TYPES)
        sp_typ.bind(text=lambda w, v: set_setting("freq_type", v))
        trow.add_widget(sp_col)
        trow.add_widget(sp_typ)
        box.add_widget(trow)

        def tick(dt):
            if self.sound and freq.is_playing:
                try:
                    pos = self.sound.get_pos()
                    prog.value = pos
                    t_lbl.text = f"{int(pos // 60):02d}:{int(pos % 60):02d}"
                    if self.sound.length and pos >= self.sound.length - 0.5:
                        if state["repeat"] == "One":
                            play_idx()
                        elif state["repeat"] == "All":
                            play_idx(state["idx"] + 1)
                except Exception:
                    pass

        ev = Clock.schedule_interval(tick, 0.5)
        Clock.schedule_once(lambda dt: scan(), 0.2)

        def closed():
            ev.cancel()
            freq.stop_clock()
            self.stop_media()

        open_popup("MUSIC KHADRID PLAYER", box, size_hint=(0.98, 0.95), on_close=closed)

    def sound_recorder(self):
        box = BoxLayout(orientation="vertical", spacing=dp(8), padding=dp(6))
        status = AutoLabel(text="Ready. Recordings are saved in:\n%s" % REC_DIR)
        box.add_widget(status)
        state = {"rec": False}
        b_rec = SButton(text="START RECORDING", size_hint_y=None, height=dp(60))

        def toggle(*_):
            if not state["rec"]:
                ok, msg = self.recorder.start()
                status.text = msg
                if ok:
                    state["rec"] = True
                    b_rec.text = "STOP RECORDING"
            else:
                ok, msg = self.recorder.stop()
                status.text = msg
                state["rec"] = False
                b_rec.text = "START RECORDING"
                refresh()

        b_rec.bind(on_release=toggle)
        box.add_widget(b_rec)
        box.add_widget(AutoLabel(text="Your recordings (tap to play):", bold=True))
        sv, lst = scroll_column(4)
        box.add_widget(sv)

        def play(path):
            self.stop_media()
            s = SoundLoader.load(path)
            if s:
                self.sound = s
                s.play()
                status.text = "Playing " + get_file_name(path)
            else:
                status.text = "Cannot play this recording inside the app."

        def refresh():
            lst.clear_widgets()
            for f in reversed(list_folder(REC_DIR)):
                p = os.path.join(REC_DIR, f)
                b = SButton(text="%s  (%s)" % (f, get_file_size(p)), size_hint_y=None, height=dp(44))
                b.bind(on_release=lambda w, pp=p: play(pp))
                lst.add_widget(b)

        refresh()

        def closed():
            if state["rec"]:
                self.recorder.stop()
            self.stop_media()

        open_popup("SOUND RECORDER", box, size_hint=(0.94, 0.85), on_close=closed)

    def image_viewer(self):
        exts = (".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp")

        def show(path):
            folder = os.path.dirname(path)
            imgs = [os.path.join(folder, f) for f in list_folder(folder) if f.lower().endswith(exts)]
            idx = {"i": imgs.index(path) if path in imgs else 0}
            box = BoxLayout(orientation="vertical", spacing=dp(6))
            im = Image(source=imgs[idx["i"]] if imgs else path, allow_stretch=True, keep_ratio=True)
            cap = Label(text="", size_hint_y=None, height=dp(26), color=get_text_color(), font_size=sp(12))
            box.add_widget(im)
            box.add_widget(cap)
            row = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(6))

            def goto(step):
                if not imgs:
                    return
                idx["i"] = (idx["i"] + step) % len(imgs)
                im.source = imgs[idx["i"]]
                im.reload()
                cap.text = "%d/%d  %s" % (idx["i"] + 1, len(imgs), get_file_name(imgs[idx["i"]]))

            pv = SButton(text="< PREV")
            nx = SButton(text="NEXT >")
            pv.bind(on_release=lambda *_: goto(-1))
            nx.bind(on_release=lambda *_: goto(1))
            row.add_widget(pv)
            row.add_widget(nx)
            box.add_widget(row)
            goto(0)
            open_popup("IMAGE VIEWER", box, size_hint=(0.98, 0.92))

        pick_file("Choose an image", show, exts=exts)

    def khadrid_image_viewer(self):
        box = BoxLayout(orientation="vertical", spacing=dp(6), padding=dp(4))
        state = {"imgs": [], "idx": 0, "zoom": 1.0}
        lbl = AutoLabel(text="Scanning images...")
        box.add_widget(lbl)
        im = Image(source="", allow_stretch=True, keep_ratio=True, size_hint_y=0.72)
        box.add_widget(im)

        def show_i(i):
            if not state["imgs"]:
                return
            state["idx"] = i % len(state["imgs"])
            p = state["imgs"][state["idx"]]
            im.source = p
            im.reload()
            lbl.text = f"{state['idx'] + 1}/{len(state['imgs'])} - {get_file_name(p)}"

        def scan(*_):
            state["imgs"] = scan_media_files((".png", ".jpg", ".jpeg", ".webp", ".gif"))
            if state["imgs"]:
                show_i(0)
            else:
                lbl.text = "No images found"

        def set_z(z):
            state["zoom"] = max(0.6, min(2.5, z))
            im.size_hint = (state["zoom"], 0.72 * state["zoom"])

        row = GridLayout(cols=6, size_hint_y=None, height=dp(46), spacing=dp(4))
        for t, fn in (
            ("SCAN", scan),
            ("PREV", lambda: show_i(state["idx"] - 1)),
            ("Z+", lambda: set_z(state["zoom"] + 0.25)),
            ("Z-", lambda: set_z(state["zoom"] - 0.25)),
            ("1:1", lambda: set_z(1.0)),
            ("NEXT", lambda: show_i(state["idx"] + 1)),
        ):
            b = SButton(text=t, font_size=sp(10))
            b.bind(on_release=lambda w, f=fn: f())
            row.add_widget(b)
        box.add_widget(row)
        Clock.schedule_once(lambda dt: scan(), 0.2)
        open_popup("IMAGE KHADRID VIEWER", box, size_hint=(0.98, 0.92))

    def open_life_counter(self):
        add_to_recent("Multimedia")
        open_popup("KHADRID LIFE COUNTER", LifeCounterWidget(), size_hint=(0.95, 0.85))

    # ---------------- FILE BACKUP (+ Khadrid Vault) ----------------
    def open_backup(self):
        add_to_recent("File Backup")
        box = BoxLayout(orientation="vertical", spacing=dp(8), padding=dp(4))
        status = AutoLabel(text="")
        box.add_widget(status)
        sv, lst = scroll_column(4)

        def refresh():
            files = list_folder(BACKUP_DIR)
            status.text = "Files stored permanently in the app: %d\n%s" % (len(files), BACKUP_DIR)
            lst.clear_widgets()
            for f in files:
                lst.add_widget(AutoLabel(text="- %s  (%s)" % (f, get_file_size(os.path.join(BACKUP_DIR, f)))))

        def upload(*_):
            def done(paths):
                n = 0
                for p in paths:
                    try:
                        shutil.copy2(p, unique_path(BACKUP_DIR, get_file_name(p)))
                        n += 1
                    except Exception as ex:
                        print("copy error", ex)
                refresh()
                status.text = "Uploaded %d file(s) into the app.\n" % n + status.text

            pick_file("UPLOAD: choose files from phone", done, multiselect=True)

        def import_files(*_):
            self.import_dialog(refresh)

        b1 = SButton(text="UPLOAD FILES  (phone -> app)", size_hint_y=None, height=dp(52))
        b2 = SButton(text="IMPORT FILES  (app -> phone)", size_hint_y=None, height=dp(52))
        b3 = SButton(text="KHADRID VAULT  (Music/Video/Pic/Files + PIN)", size_hint_y=None, height=dp(52))
        b1.bind(on_release=upload)
        b2.bind(on_release=import_files)
        b3.bind(on_release=lambda *_: self.open_khadrid_vault())
        box.add_widget(b1)
        box.add_widget(b2)
        box.add_widget(b3)
        box.add_widget(sv)
        refresh()
        open_popup("FILE BACKUP", box, size_hint=(0.96, 0.92))

    def open_khadrid_vault(self):
        pin = get_vault_pin()
        if not pin:
            box = BoxLayout(orientation="vertical", spacing=dp(8), padding=dp(8))
            box.add_widget(AutoLabel(text="Set PIN / Password for Khadrid Vault (min 4 chars):"))
            p1 = make_input(hint_text="New PIN", password=True, multiline=False, size_hint_y=None, height=dp(46))
            p2 = make_input(hint_text="Confirm PIN", password=True, multiline=False, size_hint_y=None, height=dp(46))
            msg = AutoLabel(text="")
            holder = {}
            b = SButton(text="SAVE PIN & OPEN VAULT", size_hint_y=None, height=dp(50))

            def save_v(*_):
                if len(p1.text.strip()) < 4:
                    msg.text = "PIN must be at least 4 characters!"
                    return
                if p1.text.strip() != p2.text.strip():
                    msg.text = "PINs do not match!"
                    return
                set_vault_pin(p1.text.strip())
                holder["p"].dismiss()
                self._show_vault_main()

            b.bind(on_release=save_v)
            box.add_widget(p1)
            box.add_widget(p2)
            box.add_widget(msg)
            box.add_widget(b)
            holder["p"] = open_popup("SET VAULT PIN", box, size_hint=(0.92, 0.65))
            return

        box = BoxLayout(orientation="vertical", spacing=dp(8), padding=dp(8))
        box.add_widget(AutoLabel(text="Enter Khadrid Vault PIN:"))
        pi = make_input(hint_text="PIN", password=True, multiline=False, size_hint_y=None, height=dp(48))
        msg = AutoLabel(text="")
        holder = {}
        b = SButton(text="UNLOCK VAULT", size_hint_y=None, height=dp(50))

        def check_v(*_):
            if pi.text == get_vault_pin():
                holder["p"].dismiss()
                self._show_vault_main()
            else:
                msg.text = "Wrong PIN!"

        b.bind(on_release=check_v)
        box.add_widget(pi)
        box.add_widget(msg)
        box.add_widget(b)
        holder["p"] = open_popup("KHADRID VAULT LOCK", box, size_hint=(0.9, 0.52))

    def _show_vault_main(self):
        vroot = _vault_root()
        cats = {c: ensure_dir(os.path.join(vroot, c)) for c in ("Music", "Video", "Picture", "Files")}
        state = {"cat": "Music", "sel": None}
        box = BoxLayout(orientation="vertical", spacing=dp(6), padding=dp(4))
        tabs = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(4))
        info = AutoLabel(text="")
        sv, lst = scroll_column(4)

        def refresh():
            d = cats[state["cat"]]
            files = [f for f in list_folder(d) if f != ".nomedia"]
            info.text = f"{state['cat']}: {len(files)} files\n{d}"
            lst.clear_widgets()
            for f in files:
                p = os.path.join(d, f)
                r = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(4))
                nb = SButton(text=f)
                nb.bind(on_release=lambda w, pp=p: (state.__setitem__("sel", pp), setattr(info, "text", "Selected: " + get_file_name(pp))))
                ob = SButton(text="OPEN", size_hint_x=0.22)
                ob.bind(on_release=lambda w, pp=p: webbrowser.open("file://" + pp))
                db = SButton(text="DEL", size_hint_x=0.18)
                db.bind(on_release=lambda w, pp=p: (os.remove(pp), refresh()))
                r.add_widget(nb)
                r.add_widget(ob)
                r.add_widget(db)
                lst.add_widget(r)

        for c in ("Music", "Video", "Picture", "Files"):
            b = SButton(text=c, font_size=sp(11))
            b.bind(on_release=lambda w, cat=c: (state.__setitem__("cat", cat), state.__setitem__("sel", None), refresh()))
            tabs.add_widget(b)
        box.add_widget(tabs)
        box.add_widget(info)
        box.add_widget(sv)

        def up_done(paths):
            d = cats[state["cat"]]
            for p in paths:
                shutil.copy2(p, unique_path(d, get_file_name(p)))
            refresh()

        def imp_sel(*_):
            if not state["sel"]:
                info.text = "Tap a file first to import."
                return
            dest_dir = ensure_dir(os.path.join(get_storage_path(), "Download", "KhadridImport"))
            shutil.copy2(state["sel"], unique_path(dest_dir, get_file_name(state["sel"])))
            info.text = "Imported to: " + dest_dir

        bot = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(6))
        bu = SButton(text="UPLOAD")
        bu.bind(on_release=lambda *_: pick_file("Upload to Vault", up_done, multiselect=True))
        bi = SButton(text="IMPORT")
        bi.bind(on_release=imp_sel)
        bot.add_widget(bu)
        bot.add_widget(bi)
        box.add_widget(bot)
        refresh()
        open_popup("KHADRID VAULT", box, size_hint=(0.98, 0.94))

    def import_dialog(self, after=None):
        files = list_folder(BACKUP_DIR)
        export_dir = os.path.join(get_storage_path(), "Download", "KHADRI_PRIME_IMPORTED")
        box = BoxLayout(orientation="vertical", spacing=dp(6))
        box.add_widget(AutoLabel(text="Select files to copy back to your phone:\n%s" % export_dir))
        sv, lst = scroll_column(4)
        box.add_widget(sv)
        checks = []
        if not files:
            lst.add_widget(AutoLabel(text="No files in the app backup yet."))
        for f in files:
            r = BoxLayout(size_hint_y=None, height=dp(42))
            cb = CheckBox(size_hint_x=None, width=dp(44))
            r.add_widget(cb)
            r.add_widget(AutoLabel(text=f, size_hint_y=1, valign="middle"))
            lst.add_widget(r)
            checks.append((cb, f))
        msg = AutoLabel(text="")
        box.add_widget(msg)
        holder = {}

        def do_import(*_):
            n = 0
            for cb, f in checks:
                if cb.active:
                    try:
                        shutil.copy2(os.path.join(BACKUP_DIR, f), unique_path(export_dir, f))
                        n += 1
                    except Exception as ex:
                        msg.text = "Error: %s" % ex
                        return
            msg.text = "Imported %d file(s) to:\n%s" % (n, export_dir)

        def sel_all(*_):
            for cb, f in checks:
                cb.active = True

        row = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(6))
        a = SButton(text="SELECT ALL")
        i = SButton(text="IMPORT")
        a.bind(on_release=sel_all)
        i.bind(on_release=do_import)
        row.add_widget(a)
        row.add_widget(i)
        box.add_widget(row)
        holder["p"] = open_popup("IMPORT FILES", box, size_hint=(0.96, 0.9))

    # ---------------- QUICK OPEN ----------------
    def open_quick(self):
        add_to_recent("Quick Open")
        box = BoxLayout(orientation="vertical", spacing=dp(6))
        status = AutoLabel(text="Tap an item to open it.")
        box.add_widget(status)
        sv, col = scroll_column(6)
        box.add_widget(sv)

        def run(action, **kw):
            ok, msg = run_intent(action, **kw)
            status.text = msg

        items = [
            ("PHONE", lambda: run("android.intent.action.DIAL")),
            ("CONTACT", lambda: run("android.intent.action.MAIN", category="android.intent.category.APP_CONTACTS")),
            ("MESSAGES", lambda: run("android.intent.action.MAIN", category="android.intent.category.APP_MESSAGING")),
            ("FILE", lambda: run("android.intent.action.GET_CONTENT", mime="*/*", category="android.intent.category.OPENABLE")),
            ("SETTINGS", lambda: run("android.settings.SETTINGS")),
            ("DEVELOPER OPTION", lambda: run("android.settings.APPLICATION_DEVELOPMENT_SETTINGS")),
        ]
        for text, fn in items:
            b = SButton(text=text, size_hint_y=None, height=dp(52))
            b.bind(on_release=lambda w, f=fn: f())
            col.add_widget(b)
        tb = SButton(text="TORCH (OFF)" if not TORCH_STATE["on"] else "TORCH (ON)", size_hint_y=None, height=dp(52))

        def torch(*_):
            ok, msg = set_torch(not TORCH_STATE["on"])
            status.text = msg
            tb.text = "TORCH (ON)" if TORCH_STATE["on"] else "TORCH (OFF)"

        tb.bind(on_release=torch)
        col.add_widget(tb)
        open_popup("QUICK OPEN", box, size_hint=(0.92, 0.9))


if __name__ == "__main__":
    KhadriPrimeApp().run()