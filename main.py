import datetime
import json
import os
import random
import threading
import webbrowser

try:
    import requests
except Exception:
    requests = None

try:
    import wikipedia
    wikipedia.set_lang("ar")
except Exception:
    wikipedia = None

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput

DATA_FILE = "reze_brain_max.json"
# ضع مفتاح OpenWeather في متغير البيئة OPENWEATHER_API_KEY قبل البناء/التشغيل.
API_KEY = os.environ.get("OPENWEATHER_API_KEY", "")


def load_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {
        "tasks": [], "points": 0, "links": [], "password": None,
        "first_date": str(datetime.date.today()), "reze_name": "ريزي",
        "workout_done": False, "last_workout_date": str(datetime.date.today()),
        "level": 1, "exp": 0, "last_seen": str(datetime.date.today())
    }


data = load_data()
tasks = data.get("tasks", [])
points = data.get("points", 0)
links = data.get("links", [])
password = data.get("password")
first_date = data.get("first_date", str(datetime.date.today()))
reze_name = data.get("reze_name", "ريزي")
level = data.get("level", 1)
exp = data.get("exp", 0)
workout_done = data.get("workout_done", False)
last_workout_date = data.get("last_workout_date", str(datetime.date.today()))
last_seen = data.get("last_seen", str(datetime.date.today()))


def save_all():
    current_data = {
        "tasks": tasks, "points": points, "links": links,
        "password": password, "first_date": first_date,
        "reze_name": reze_name, "workout_done": workout_done,
        "last_workout_date": last_workout_date, "level": level,
        "exp": exp, "last_seen": str(datetime.date.today())
    }
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(current_data, f, ensure_ascii=False, indent=4)


def get_detailed_time():
    now = datetime.datetime.now()
    days_ar = ["الإثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد"]
    return now.strftime(f"{days_ar[now.weekday()]} | %Y-%m-%d | %I:%M %p")


class RezeCore:
    """منطق ريزي الأصلي، مع استبدال input/print بواجهات تطبيق."""
    def __init__(self, app):
        self.app = app

    def speak(self, text):
        emojis = ["✨", "🌸", "🔥", "💪", "⚔️", "🍭", "🌟", "💠", "🎀"]
        self.app.add_message(f"[{reze_name} {random.choice(emojis)}]", text)

    def ask(self, command):
        command = command.lower().strip()
        if not command:
            return

        if "يوتيوب" in command:
            self.speak("جاري فتح يوتيوب.. شاهد شيئاً مفيداً! 🎥")
            webbrowser.open("https://youtube.com")
        elif "فيسبوك" in command:
            self.speak("فتح فيسبوك.. لا تطل البقاء هناك 💙")
            webbrowser.open("https://facebook.com")
        elif "واتساب" in command:
            self.speak("فتح واتساب ويب.. 📱")
            webbrowser.open("https://web.whatsapp.com")
        elif "انستا" in command or "إنستا" in command:
            self.speak("فتح إنستغرام.. 📸")
            webbrowser.open("https://instagram.com")
        elif "الساعة" in command or "التاريخ" in command:
            self.speak(f"الوقت الآن: {get_detailed_time()} ⏰")
        elif "احسب" in command or "حاسبة" in command:
            self.show_calculator()
        elif "لعبة" in command or "نلعب" in command:
            self.show_games()
        elif "تم التمرين" in command or "خلصت التمرين" in command:
            self.complete_workout()
        elif "المهمة اليومية" in command:
            status = "✅ مكتملة" if workout_done else "❌ غير مكتملة"
            self.speak(f"QUEST INFO - LVL {level}\n100 Push-ups\n100 Sit-ups\n100 Squats\nالحالة: {status}")
        elif "ابحث عن" in command:
            self.search_wikipedia(command.replace("ابحث عن", "").strip())
        elif "الجو" in command:
            self.get_weather()
        elif "حفظ رابط" in command:
            r = command.replace("حفظ رابط", "").strip()
            if r:
                links.append(r)
                self.speak("تم إضافة الرابط للأرشيف بنجاح 🔗✨")
                save_all()
            else:
                self.speak("أرسل الرابط بعد أمر حفظ رابط.")
        elif "الروابط" in command:
            if not links:
                self.speak("لا توجد روابط محفوظة 🥺")
            else:
                self.speak("الروابط المحفوظة:\n" + "\n".join(f"{i}. {x}" for i, x in enumerate(links, 1)))
        elif "إضافة مهمة" in command:
            t = command.replace("إضافة مهمة", "").strip()
            if t:
                tasks.append(t)
                self.speak(f"سجلت لك مهمة: {t} ✅")
                save_all()
            else:
                self.speak("اكتب المهمة بعد أمر إضافة مهمة.")
        elif "المهام" in command:
            if not tasks:
                self.speak("قائمتك نظيفة، أحسنت! 🌟")
            else:
                self.speak("مهامك:\n" + "\n".join(f"{i}. {t} 📋" for i, t in enumerate(tasks, 1)))
        elif "ذاكرت" in command:
            global points
            points += 20
            self.speak(f"كفووو! نقاطك تزداد: {points} 🏆")
            save_all()
            self.app.refresh_status()
        elif "متجر" in command:
            self.show_shop()
        elif "خروج" in command:
            save_all()
            self.speak("إلى اللقاء يا بطل.. لا تنسَ تمارينك! 👋⚔️")
            self.app.stop()
        else:
            self.speak(random.choice([
                "لم أفهم، هل يمكنك التوضيح؟ 🥺",
                "ركز معي، ماذا تريد بالضبط؟ ✨",
                "أنا هنا دائماً لمساعدتك! 🌸"
            ]))

    def complete_workout(self):
        global workout_done, points, exp, level
        if not workout_done:
            workout_done = True
            points += 50
            exp += 100
            if exp >= 300:
                level += 1
                exp = 0
                self.speak(f"LEVEL UP! أنت الآن في المستوى {level}.. قوتك تزداد! ⚔️🔥")
            self.speak("أحسنت يا بطل! تم تسجيل تمرين اليوم (100 ضغط/بطن/سكواد) ✅")
        else:
            self.speak("لقد قمت بمهمتك اليومية بالفعل، لا ترهق نفسك 🌸")
        save_all()
        self.app.refresh_status()

    def search_wikipedia(self, q):
        self.speak(f"جاري البحث في الموسوعة عن: {q}.. 🔎")
        if wikipedia is None:
            self.speak("مكتبة ويكيبيديا غير متاحة في هذه النسخة.")
            return
        def worker():
            try:
                summary = wikipedia.summary(q, sentences=3)
                Clock.schedule_once(lambda dt: self.app.add_message("📚 ويكيبيديا", summary), 0)
            except Exception:
                Clock.schedule_once(lambda dt: self.speak("لم أجد نتائج دقيقة، جرّب أمراً مختلفاً."), 0)
        threading.Thread(target=worker, daemon=True).start()

    def get_weather(self):
        if not API_KEY or requests is None:
            self.speak("الطقس يحتاج مفتاح OpenWeather في إعدادات التطبيق واتصالاً بالإنترنت. 🌤️")
            return
        def worker():
            try:
                url = "https://api.openweathermap.org/data/2.5/weather"
                res = requests.get(url, params={
                    "q": "Algiers", "appid": API_KEY, "units": "metric", "lang": "ar"
                }, timeout=10).json()
                msg = f"حالة الطقس: {res['weather'][0]['description']}، درجة الحرارة: {res['main']['temp']}°C 🌤️"
            except Exception:
                msg = "لا يمكنني الوصول لحالة الطقس حالياً، تأكد من اتصالك 🥺"
            Clock.schedule_once(lambda dt: self.speak(msg), 0)
        threading.Thread(target=worker, daemon=True).start()

    def popup(self, title, content, size=(0.9, 0.55)):
        p = Popup(title=title, content=content, size_hint=size)
        p.open()
        return p

    def show_calculator(self):
        box = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(8))
        inp = TextInput(hint_text="مثال: 50 * 2 + 10", multiline=False, size_hint_y=None, height=dp(48))
        result = Label(text="", halign="right", valign="middle")
        btn = Button(text="احسب", size_hint_y=None, height=dp(48))
        box.add_widget(inp); box.add_widget(result); box.add_widget(btn)
        p = self.popup("🧮 الحاسبة", box)
        def calc(_):
            expr = inp.text.strip()
            allowed = "0123456789+-*/(). "
            if not expr or not all(c in allowed for c in expr):
                result.text = "استخدم أرقام وعلامات حسابية فقط."
                return
            try:
                result.text = f"النتيجة: {eval(expr, {'__builtins__': {}}, {})} ✨"
            except Exception as e:
                result.text = f"خطأ: {e}"
        btn.bind(on_release=calc)

    def show_games(self):
        box = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(8))
        info = Label(text="اختر اللعبة:")
        b1 = Button(text="✊✌️✋ حجر ورقة مقص", size_hint_y=None, height=dp(50))
        b2 = Button(text="🔢 تخمين الرقم", size_hint_y=None, height=dp(50))
        box.add_widget(info); box.add_widget(b1); box.add_widget(b2)
        p = self.popup("🎮 ألعاب ريزي", box)
        b1.bind(on_release=lambda *_: (p.dismiss(), self.rps_popup()))
        b2.bind(on_release=lambda *_: (p.dismiss(), self.guess_popup()))

    def rps_popup(self):
        box = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(8))
        info = Label(text="اختر حجر أو ورقة أو مقص")
        for choice in ["حجر", "ورقة", "مقص"]:
            b = Button(text=choice, size_hint_y=None, height=dp(48))
            box.add_widget(b)
            b.bind(on_release=lambda btn, c=choice: self.rps_result(c, info))
        self.popup("✊ لعبة", box)

    def rps_result(self, user, info):
        global points
        options = ["حجر", "ورقة", "مقص"]
        cpu = random.choice(options)
        if user == cpu:
            info.text = f"أنا اخترت {cpu}. تعادل! 🤝"
        elif (user == "حجر" and cpu == "مقص") or (user == "ورقة" and cpu == "حجر") or (user == "مقص" and cpu == "ورقة"):
            points += 5; info.text = f"أنا اخترت {cpu}. فزت! +5 نقاط 🌟"
        else:
            info.text = f"أنا اخترت {cpu}. هزمتك! 💅🔥"
        save_all(); self.app.refresh_status()

    def guess_popup(self):
        secret = random.randint(1, 30)
        attempts = {"n": 0}
        box = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(8))
        info = Label(text="خمن رقمي من 1 إلى 30 — 3 محاولات")
        inp = TextInput(hint_text="رقم", input_filter="int", multiline=False, size_hint_y=None, height=dp(48))
        btn = Button(text="تخمين", size_hint_y=None, height=dp(48))
        box.add_widget(info); box.add_widget(inp); box.add_widget(btn)
        self.popup("🔢 تخمين الرقم", box)
        def guess(_):
            try: g = int(inp.text)
            except ValueError: info.text = "أرقام فقط!"; return
            attempts["n"] += 1
            if g == secret:
                global points
                points += 10; info.text = f"مذهل! الرقم {secret}. +10 نقاط ✨"; save_all(); self.app.refresh_status(); btn.disabled = True
            elif attempts["n"] >= 3:
                info.text = f"انتهت المحاولات! الرقم كان {secret} 💀"; btn.disabled = True
            else:
                info.text = "أكبر شوي.." if g < secret else "أصغر شوي.."
        btn.bind(on_release=guess)

    def show_shop(self):
        box = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(8))
        info = Label(text=f"نقاطك: {points}\nاختر مكافأة:")
        buttons = [
            ("1️⃣ تغيير الاسم (50)", 1), ("2️⃣ إلغاء عقوبة أمس (70)", 2),
            ("3️⃣ نكتة (10)", 3), ("4️⃣ حقيقة علمية (15)", 4)
        ]
        box.add_widget(info)
        p = self.popup("🛒 متجر ريزي", box)
        for text, choice in buttons:
            b = Button(text=text, size_hint_y=None, height=dp(48))
            box.add_widget(b)
            b.bind(on_release=lambda _, c=choice: self.shop_choice(c, info, p))

    def shop_choice(self, choice, info, popup):
        global points, reze_name, workout_done
        if choice == 1:
            if points < 50: info.text = "لا تملك نقاطاً كافية."
            else:
                content = BoxLayout(orientation="vertical", padding=dp(10), spacing=dp(8))
                inp = TextInput(hint_text="الاسم الجديد", multiline=False, size_hint_y=None, height=dp(48))
                b = Button(text="تغيير", size_hint_y=None, height=dp(48)); content.add_widget(inp); content.add_widget(b)
                pp = self.popup("اسم ريزي", content)
                def rename(_):
                    global reze_name, points
                    if inp.text.strip():
                        reze_name = inp.text.strip(); points -= 50; save_all(); self.app.refresh_status(); pp.dismiss(); popup.dismiss(); self.speak("تم التغيير بنجاح 🥰")
                b.bind(on_release=rename)
                return
        elif choice == 2:
            if points >= 70: points -= 70; workout_done = True; info.text = "تم إلغاء العقوبة 😉"; save_all()
            else: info.text = "لا تملك نقاطاً كافية."
        elif choice == 3:
            if points >= 10: points -= 10; info.text = "مرة واحد مبرمج عطوه حبة دواء، قالهم وين السيريال نمبر؟ 😂"; save_all()
            else: info.text = "لا تملك نقاطاً كافية."
        elif choice == 4:
            if points >= 15: points -= 15; info.text = "هل تعلم أن الأخطبوط لديه 3 قلوب؟ 🐙"; save_all()
            else: info.text = "لا تملك نقاطاً كافية."
        self.app.refresh_status()


class RezeApp(App):
    def build(self):
        self.title = "ريزي - المساعد الرقمي"
        Window.softinput_mode = "below_target"
        root = BoxLayout(orientation="vertical", padding=dp(8), spacing=dp(6))

        header = BoxLayout(size_hint_y=None, height=dp(58), spacing=dp(8))
        title = Label(text="🌸 ريزي", font_size="24sp", bold=True, halign="right")
        self.status = Label(text="", font_size="13sp", halign="left")
        header.add_widget(title); header.add_widget(self.status)
        root.add_widget(header)

        self.scroll = ScrollView(do_scroll_x=False)
        self.messages = BoxLayout(orientation="vertical", size_hint_y=None, spacing=dp(8), padding=dp(8))
        self.messages.bind(minimum_height=self.messages.setter("height"))
        self.scroll.add_widget(self.messages)
        root.add_widget(self.scroll)

        bottom = BoxLayout(size_hint_y=None, height=dp(54), spacing=dp(6))
        self.input = TextInput(hint_text="اكتب أمرك لريزي...", multiline=False, font_size="17sp")
        send = Button(text="إرسال ✨", size_hint_x=None, width=dp(100))
        bottom.add_widget(self.input); bottom.add_widget(send)
        root.add_widget(bottom)
        send.bind(on_release=lambda *_: self.send_command())
        self.input.bind(on_text_validate=lambda *_: self.send_command())

        self.core = RezeCore(self)
        self.refresh_status()
        self.add_message("🌸 ريزي", "مرحباً! أنا ريزي. كيف يمكنني مساعدتك اليوم؟ ✨")
        self.login_if_needed()
        Clock.schedule_interval(self.background_check, 3600)
        return root

    def refresh_status(self):
        self.status.text = f"LVL {level}  •  ⭐ {points}  •  XP {exp}/300"

    def add_message(self, who, text):
        label = Label(text=f"{who}:\n{text}", size_hint_y=None, text_size=(Window.width - dp(30), None), halign="right", valign="top", padding=(dp(8), dp(8)))
        label.bind(texture_size=lambda inst, val: setattr(inst, "height", val[1] + dp(16)))
        self.messages.add_widget(label)
        Clock.schedule_once(lambda dt: setattr(self.scroll, "scroll_y", 0), 0.05)

    def send_command(self):
        command = self.input.text.strip()
        if not command: return
        self.add_message("أنت", command)
        self.input.text = ""
        self.core.ask(command)

    def login_if_needed(self):
        # النسخة الأولى تحفظ كلمة السر كما يفعل المشروع الأصلي.
        if not password:
            self.show_password_setup()
        else:
            self.show_password_login()

    def show_password_setup(self):
        box = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(8))
        inp = TextInput(password=True, hint_text="كلمة السر", multiline=False, size_hint_y=None, height=dp(48))
        b = Button(text="حفظ", size_hint_y=None, height=dp(48)); box.add_widget(Label(text="لنقم بتعيين كلمة سر أولاً:")); box.add_widget(inp); box.add_widget(b)
        p = Popup(title="🔐 كلمة السر", content=box, size_hint=(0.88, 0.45), auto_dismiss=False); p.open()
        def save_pass(_):
            global password
            if inp.text:
                password = inp.text; save_all(); p.dismiss(); self.welcome()
        b.bind(on_release=save_pass)

    def show_password_login(self):
        box = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(8))
        inp = TextInput(password=True, hint_text="كلمة السر", multiline=False, size_hint_y=None, height=dp(48))
        msg = Label(text="أدخل كلمة السر للدخول")
        b = Button(text="دخول", size_hint_y=None, height=dp(48)); box.add_widget(msg); box.add_widget(inp); box.add_widget(b)
        p = Popup(title="🔐 تسجيل الدخول", content=box, size_hint=(0.88, 0.45), auto_dismiss=False); p.open()
        def check(_):
            if inp.text == password:
                p.dismiss(); self.welcome()
            else: msg.text = "كلمة سر خاطئة! 🛑"
        b.bind(on_release=check)

    def welcome(self):
        global workout_done, last_workout_date, points
        today = str(datetime.date.today())
        if last_workout_date != today:
            if not workout_done: points -= 60
            workout_done = False
            last_workout_date = today
            save_all()
        days = (datetime.date.today() - datetime.date.fromisoformat(first_date)).days
        self.refresh_status()
        self.core.speak(f"مرحباً! يومنا الـ {days} معاً. المستوى: {level} | النقاط: {points}")

    def background_check(self, _dt):
        hour = datetime.datetime.now().hour
        if 0 <= hour <= 5:
            self.core.speak("الساعة الآن متأخرة جداً.. السهر يضر جسمك وعقلك، اذهب للنوم 😴🌙")
        elif not workout_done:
            self.core.speak("تذكير: لم تسجل إنهاء مهمة اليوم. 💀🔥")
        else:
            self.core.speak("أنت بطل، حافظ على شرب الماء 💧✨")


if __name__ == "__main__":
    RezeApp().run()
