# -*- coding: utf-8 -*-
from __future__ import annotations

import json
import logging
import math
import random
import sys
import threading
from datetime import date, datetime, timedelta
from pathlib import Path

import tkinter as tk
from tkinter import ttk, messagebox, filedialog, colorchooser
from tkinter.scrolledtext import ScrolledText

try:
    import winsound
except ImportError:
    winsound = None

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
STORE = DATA / "habits.json"
LOGFILE = DATA / "app.log"
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

try:
    from src.habit_cli import setup_logging
except Exception:
    def setup_logging(log_file: Path, verbose: bool = False) -> logging.Logger:
        """Настраивает логгер: консоль + файл, уровень зависит от verbose."""
        log_file = Path(log_file)
        log_file.parent.mkdir(parents=True, exist_ok=True)
        lg = logging.getLogger("habit_cli")
        lg.setLevel(logging.DEBUG)
        lg.handlers.clear()
        fmt = logging.Formatter("[%(asctime)s] [%(levelname)s] %(message)s",
                                datefmt="%Y-%m-%d %H:%M:%S")
        con = logging.StreamHandler()
        con.setLevel(logging.DEBUG if verbose else logging.INFO)
        con.setFormatter(fmt)
        fil = logging.FileHandler(log_file, mode="a", encoding="utf-8")
        fil.setLevel(logging.DEBUG)
        fil.setFormatter(fmt)
        lg.addHandler(con)
        lg.addHandler(fil)
        lg.propagate = False
        return lg

# ═══════════════════════════════════════════════════════════════ палитры
THEMES = {
    "Новогодняя ночь": {
        "bg": "#060B22", "sky1": "#04081A", "sky2": "#16205A",
        "panel": "#111A44", "panel2": "#18235A", "line": "#2C3B7E",
        "text": "#F2F6FF", "muted": "#9EB0DC", "field": "#0A1130",
        "gold": "#FFD37A", "red": "#FF4D6D", "green": "#2FD98A",
        "ice": "#6FD3FF", "violet": "#B79BFF", "amber": "#FFB43D",
        "danger": "#FF6B81", "star": "#FFF3C4", "snow": "#FFFFFF",
        "tree": "#0E7A4E", "trunk": "#4A2E1E", "drift": "#E8F1FF",
        "on_gold": "#0A1030",
    },
    "Морозное утро": {
        "bg": "#E7EFFB", "sky1": "#B6D2F2", "sky2": "#EDF5FF",
        "panel": "#FFFFFF", "panel2": "#F1F6FF", "line": "#C0D4EF",
        "text": "#12214A", "muted": "#5A6C99", "field": "#F5F9FF",
        "gold": "#A96C10", "red": "#D62246", "green": "#0E8F5A",
        "ice": "#1D7FC4", "violet": "#6B4FD0", "amber": "#B96D0C",
        "danger": "#C81E3C", "star": "#FFCE55", "snow": "#FFFFFF",
        "tree": "#0E7A4E", "trunk": "#6B4326", "drift": "#FFFFFF",
        "on_gold": "#FFFFFF",
    },
    "Мятная ёлка": {
        "bg": "#04140F", "sky1": "#02100B", "sky2": "#0C3527",
        "panel": "#0C2A20", "panel2": "#123A2C", "line": "#1E5B44",
        "text": "#EAF7F0", "muted": "#93BFA9", "field": "#061D16",
        "gold": "#FFD37A", "red": "#FF5C7A", "green": "#3BE39B",
        "ice": "#7FE3FF", "violet": "#C0A6FF", "amber": "#FFC061",
        "danger": "#FF7A8C", "star": "#FFF0B8", "snow": "#FFFFFF",
        "tree": "#12805A", "trunk": "#4A2E1E", "drift": "#E6FBF1",
        "on_gold": "#04140F",
    },
    "Мандариновый вечер": {
        "bg": "#1A0A06", "sky1": "#160705", "sky2": "#4A1B0C",
        "panel": "#2A1109", "panel2": "#3A180D", "line": "#6B2E14",
        "text": "#FFF3E6", "muted": "#D3A98C", "field": "#200D07",
        "gold": "#FFC24D", "red": "#FF5A45", "green": "#57D98A",
        "ice": "#7FD8FF", "violet": "#D79BFF", "amber": "#FF9A2E",
        "danger": "#FF7A63", "star": "#FFE9A8", "snow": "#FFF6EA",
        "tree": "#1C8A55", "trunk": "#5A3218", "drift": "#FFE9D2",
        "on_gold": "#2A1109",
    },
}

BASE_CATEGORIES = ["здоровье", "спорт", "учёба", "творчество", "дом",
                   "отдых", "близкие", "добрые дела", "продуктивность", "финансы"]
CATEGORY_HUES = ["green", "ice", "violet", "red", "gold",
                 "amber", "ice", "green", "violet", "red"]
MONTHS_RU = ["января", "февраля", "марта", "апреля", "мая", "июня", "июля",
             "августа", "сентября", "октября", "ноября", "декабря"]

# ═══════════════════════════════════════════════════ новогодние привычки
PRESETS = [
    ("Зарядка у ёлки", "здоровье", 7, "10 минут, пока греется чайник",
     "Тело просыпается раньше, чем гирлянда."),
    ("Прогулка по снегу", "спорт", 6, "6000 шагов по украшенным дворам",
     "Мороз щиплет щёки — значит, ты живёшь, а не листаешь ленту."),
    ("Какао без телефона", "отдых", 4, "Вечер, кружка, тишина",
     "Праздник — это не спешка. Это вкус, который ты успела заметить."),
    ("Открытка близким", "творчество", 3, "Одна открытка или письмо в день",
     "Тёплые слова греют дольше, чем батареи."),
    ("Winter-книга", "учёба", 5, "20 страниц под пледом",
     "Двадцать страниц сегодня — три книги к весне."),
    ("Гирлянда добрых дел", "добрые дела", 7, "Одно доброе дело каждый день",
     "Один огонёк не осветит двор. Но их будет тридцать."),
    ("Разобрать один ящик", "дом", 3, "Маленькая зона — большой порядок",
     "Порядок начинается не с генеральной уборки, а с одного ящика."),
    ("Письмо себе в будущий год", "творчество", 1, "Что я хочу помнить об этом декабре",
     "Напиши себе — будущая ты скажет спасибо."),
    ("Итоги года: 3 пункта", "учёба", 2, "Чем я горжусь в этом году",
     "Ты сделала больше, чем помнишь. Запиши, пока не забылось."),
    ("Не покупать лишнего", "финансы", 5, "Пауза 24 часа перед покупкой",
     "Самый щедрый подарок себе — не потратить на ерунду."),
    ("Сон до 23:30", "здоровье", 6, "Телефон уходит из спальни",
     "Ранний сон — тихая магия, которая работает каждый день."),
    ("Вода 2 литра", "здоровье", 7, "Бутылка всегда на столе",
     "Снежинки состоят из воды. Ты — тоже. Пополняй запас."),
    ("План на завтра", "продуктивность", 6, "Три задачи, не тридцать",
     "Три пункта на завтра сильнее, чем тридцать «когда-нибудь»."),
    ("Звонок родителям", "близкие", 4, "Пять минут голосом, не текстом",
     "Гирлянды гаснут, а голос в трубке остаётся."),
    ("15 минут тишины", "отдых", 5, "Без музыки, без ленты, без дел",
     "Тишина — это тоже подарок. Разреши себе его открыть."),
    ("Пять новых слов", "учёба", 5, "Иностранное слово в контексте",
     "Пять слов в день — сто восемьдесят к весне."),
]

# ═══════════════════════════════════════════════════ мотивационные фразы
PHRASES = [
    "Маленький шаг сегодня — большая привычка к весне.",
    "Гирлянда зажигается по одному огоньку. Так и привычки.",
    "Не нужно идеально. Нужно снова.",
    "Декабрь короткий, а ты упрямая. Отличное сочетание.",
    "Ёлка не вырастает за ночь, но растёт каждый год.",
    "Один отмеченный день — уже победа над «начну с понедельника».",
    "Снег падает тихо, но покрывает всё. Так работают маленькие действия.",
    "Не обязательно успеть всё до 31 декабря. Достаточно идти.",
    "Пропустила день? Просто вернись — серия подождёт.",
    "Праздник придёт в любом случае. Пусть придёт к тебе в форме.",
    "Ты не ленивая. Ты уставшая. Отдохни и вернись завтра.",
    "Привычка — это подарок, который ты каждый день делаешь себе.",
    "Самое волшебное в декабре — то, что ты не бросила.",
    "Мандарин чистят по дольке. Дела — по одному.",
    "Сегодняшний день не повторится. Отметь его чем-то хорошим.",
    "Дедлайн года — не приговор, а ориентир.",
    "Пять минут считаются. Правда считаются.",
    "Ты уже начала. Это самая трудная часть, и она позади.",
    "Снежинки не соревнуются, кто красивее. Они просто падают.",
    "Хорошая привычка — тихая. Она не кричит, она накапливается.",
    "Сравнивай себя с собой вчерашней, а не с чужим итогом года.",
    "Зима учит терпению. Ты учишься быстрее.",
    "Одно «сделала» весит больше десяти «надо бы».",
    "Пусть в списке дел будет что-то только для радости.",
    "Праздничное настроение собирается из мелочей, как гирлянда.",
    "Ты не обязана быть продуктивной каждый день. Но можешь быть доброй к себе.",
    "Каждый отмеченный квадратик — маленький фонарик в декабре.",
    "Начать заново можно в любой день, не только 1 января.",
    "Тёплый плед и пять страниц — тоже прогресс.",
    "Сила привычки в том, что она не требует вдохновения.",
    "Ты строишь не идеальный год, а свою нормальную жизнь.",
    "Делай так, чтобы завтрашней тебе было легче.",
    "Дисциплина — это форма заботы, а не наказания.",
    "Пусть этот декабрь запомнится не суетой, а твоими шагами.",
    "Список итогов года пишется не только достижениями, но и тем, что ты выдержала.",
    "Зажги сегодня хотя бы один шар на своей ёлке.",
]


def mix(c1: str, c2: str, t: float) -> str:
    """Смешивает два hex-цвета в пропорции t."""
    a = tuple(int(c1[i:i + 2], 16) for i in (1, 3, 5))
    b = tuple(int(c2[i:i + 2], 16) for i in (1, 3, 5))
    return "#%02x%02x%02x" % tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def today() -> date:
    return date.today()


def iso(d: date) -> str:
    return d.isoformat()


def new_year() -> datetime:
    n = datetime.now()
    return datetime(n.year + 1, 1, 1)


def plural(n: int, one: str, few: str, many: str) -> str:
    n = abs(n) % 100
    d = n % 10
    if 10 < n < 20:
        return many
    if d == 1:
        return one
    if 2 <= d <= 4:
        return few
    return many


def streak_of(days) -> int:
    s = set(days)
    start = today()
    if iso(start) not in s:
        start -= timedelta(days=1)
        if iso(start) not in s:
            return 0
    n = 0
    while iso(start) in s:
        n += 1
        start -= timedelta(days=1)
    return n


def best_streak(days) -> int:
    ds = sorted({date.fromisoformat(d) for d in days})
    best = cur = 0
    prev = None
    for d in ds:
        cur = cur + 1 if prev and (d - prev).days == 1 else 1
        best = max(best, cur)
        prev = d
    return best


def week_count(days) -> int:
    s = set(days)
    return sum(1 for i in range(7) if iso(today() - timedelta(days=i)) in s)


def normalize(raw: dict) -> dict:
    """Приводит запись к внутренней модели, в том числе из формата CLI."""
    days = raw.get("days")
    if not isinstance(days, list):
        days = []
        st = max(0, int(raw.get("streak", 0) or 0))
        for i in range(st):
            days.append(iso(today() - timedelta(days=i)))
        if not raw.get("done_today") and days and days[0] == iso(today()):
            days = days[1:]
    clean = []
    for d in days:
        try:
            clean.append(iso(date.fromisoformat(str(d))))
        except ValueError:
            continue
    return {
        "id": raw.get("id") or f"h{random.randrange(10 ** 8, 10 ** 9)}",
        "name": str(raw.get("name", "Без названия"))[:48],
        "category": str(raw.get("category", "здоровье")).strip().lower()[:24],
        "color": raw.get("color") or "",
        "target": max(1, min(7, int(raw.get("target", 5) or 5))),
        "note": str(raw.get("note", ""))[:160],
        "phrase": str(raw.get("phrase", ""))[:180],
        "days": sorted(set(clean)),
        "created": raw.get("created") or iso(today()),
    }


class Jingle:
    """Короткие звоночки, привязанные к видимым событиям."""

    def __init__(self, enabled=True):
        self.enabled = bool(enabled) and winsound is not None
        self._lock = threading.Lock()

    def _play(self, notes):
        if not self.enabled or winsound is None:
            return

        def run():
            with self._lock:
                for freq, ms in notes:
                    try:
                        winsound.Beep(freq, ms)
                    except RuntimeError:
                        return
        threading.Thread(target=run, daemon=True).start()

    def done(self):
        self._play([(880, 60), (1175, 60), (1568, 100)])

    def undo(self):
        self._play([(740, 55), (523, 85)])

    def remove(self):
        self._play([(392, 65), (262, 100)])

    def bells(self):
        self._play([(1047, 80), (1047, 80), (1047, 130),
                    (1319, 80), (1047, 80), (1568, 160)])


class GuiLog(logging.Handler):
    """Дублирует записи логгера в панель «Журнал»."""

    def __init__(self, sink):
        super().__init__(level=logging.DEBUG)
        self.sink = sink

    def emit(self, record):
        try:
            self.sink(record.levelname, self.format(record))
        except Exception:
            pass


class HabitDialog(tk.Toplevel):
    """Создание и редактирование привычки, включая личную мотивационную фразу."""

    def __init__(self, app, habit=None):
        super().__init__(app)
        self.app = app
        self.c = app.c
        self.result = None
        self.color = (habit or {}).get("color") or app.cat_color(
            (habit or {}).get("category", BASE_CATEGORIES[0]))
        self.configure(bg=self.c["panel"])
        self.title("Своя привычка" if not habit else "Изменить привычку")
        self.resizable(False, False)
        self.transient(app)
        self.grab_set()
        f = app.f

        head = tk.Frame(self, bg=self.c["panel"])
        head.pack(fill="x", padx=22, pady=(18, 4))
        tk.Label(head, text="🎄" if not habit else "✏", bg=self.c["panel"],
                 fg=self.c["gold"], font=("Segoe UI Emoji", f(20))).pack(side="left")
        box = tk.Frame(head, bg=self.c["panel"])
        box.pack(side="left", padx=10)
        tk.Label(box, text="Новая привычка" if not habit else "Правка привычки",
                 bg=self.c["panel"], fg=self.c["text"],
                 font=("Segoe UI", f(15), "bold")).pack(anchor="w")
        tk.Label(box, text="Заполните сами — сохраняется автоматически",
                 bg=self.c["panel"], fg=self.c["muted"],
                 font=("Segoe UI", f(9))).pack(anchor="w")

        form = tk.Frame(self, bg=self.c["panel"])
        form.pack(fill="both", expand=True, padx=22, pady=6)

        def lab(text, row):
            tk.Label(form, text=text, bg=self.c["panel"], fg=self.c["muted"],
                     font=("Segoe UI", f(8), "bold")).grid(
                row=row, column=0, sticky="nw", pady=(9, 0), padx=(0, 12))

        def entry(row, value=""):
            e = tk.Entry(form, width=34, bg=self.c["field"], fg=self.c["text"],
                         insertbackground=self.c["gold"], relief="flat",
                         font=("Segoe UI", f(11)), highlightthickness=1,
                         highlightbackground=self.c["line"], highlightcolor=self.c["gold"])
            e.grid(row=row, column=1, sticky="w", pady=(9, 0), ipady=5)
            e.insert(0, value)
            return e

        lab("НАЗВАНИЕ", 0)
        self.e_name = entry(0, (habit or {}).get("name", ""))
        lab("КАТЕГОРИЯ", 1)
        self.e_cat = ttk.Combobox(form, values=app.categories(), width=31,
                                  font=("Segoe UI", f(10)))
        self.e_cat.grid(row=1, column=1, sticky="w", pady=(9, 0))
        self.e_cat.set((habit or {}).get("category", BASE_CATEGORIES[0]))
        lab("ЦЕЛЬ, ДНЕЙ В НЕДЕЛЮ", 2)
        self.s_target = tk.Spinbox(form, from_=1, to=7, width=6, bg=self.c["field"],
                                   fg=self.c["text"], relief="flat",
                                   buttonbackground=self.c["panel2"],
                                   font=("Segoe UI", f(11)), highlightthickness=1,
                                   highlightbackground=self.c["line"])
        self.s_target.grid(row=2, column=1, sticky="w", pady=(9, 0), ipady=4)
        self.s_target.delete(0, "end")
        self.s_target.insert(0, str((habit or {}).get("target", 5)))
        lab("ЦВЕТ", 3)
        crow = tk.Frame(form, bg=self.c["panel"])
        crow.grid(row=3, column=1, sticky="w", pady=(9, 0))
        self.swatch = tk.Label(crow, text="    ", bg=self.color, relief="flat",
                               cursor="hand2")
        self.swatch.pack(side="left")
        self.swatch.bind("<Button-1>", self.pick_color)
        app.button(crow, "Палитра…", self.pick_color, small=True).pack(side="left", padx=8)
        lab("ЗАМЕТКА", 4)
        self.e_note = entry(4, (habit or {}).get("note", ""))
        lab("ЛИЧНАЯ ФРАЗА", 5)
        self.e_phrase = entry(5, (habit or {}).get("phrase", ""))
        tk.Label(form, text="покажется при выполнении", bg=self.c["panel"],
                 fg=self.c["muted"], font=("Segoe UI", f(8))).grid(
            row=6, column=1, sticky="w")

        self.v_today = tk.BooleanVar(
            value=bool(habit and iso(today()) in habit["days"]))
        tk.Checkbutton(form, text="Отметить выполнение сегодня", variable=self.v_today,
                       bg=self.c["panel"], fg=self.c["text"], selectcolor=self.c["field"],
                       activebackground=self.c["panel"], activeforeground=self.c["gold"],
                       font=("Segoe UI", f(10))).grid(row=7, column=1, sticky="w", pady=(12, 0))

        self.err = tk.Label(self, text="", bg=self.c["panel"], fg=self.c["danger"],
                            font=("Segoe UI", f(9)))
        self.err.pack(anchor="w", padx=22)
        bar = tk.Frame(self, bg=self.c["panel"])
        bar.pack(fill="x", padx=22, pady=16)
        app.button(bar, "Отмена", self.destroy).pack(side="right")
        app.button(bar, "Сохранить", self.save, primary=True).pack(side="right", padx=8)

        self.bind("<Return>", lambda e: self.save())
        self.bind("<Escape>", lambda e: self.destroy())
        self.e_name.focus_set()
        self.update_idletasks()
        x = app.winfo_rootx() + max(30, (app.winfo_width() - self.winfo_width()) // 2)
        y = app.winfo_rooty() + 110
        self.geometry(f"+{x}+{max(y, 20)}")

    def pick_color(self, _=None):
        _rgb, hexv = colorchooser.askcolor(color=self.color, parent=self,
                                           title="Цвет привычки")
        if hexv:
            self.color = hexv
            self.swatch.configure(bg=hexv)

    def save(self):
        name = self.e_name.get().strip()
        if not name:
            self.err.configure(text="Введите название — например «Зарядка у ёлки».")
            self.e_name.focus_set()
            return
        try:
            target = int(self.s_target.get())
        except ValueError:
            target = 5
        self.result = {
            "name": name,
            "category": (self.e_cat.get() or "здоровье").strip().lower()[:24],
            "target": max(1, min(7, target)),
            "note": self.e_note.get().strip(),
            "phrase": self.e_phrase.get().strip(),
            "color": self.color,
            "done_today": bool(self.v_today.get()),
        }
        self.destroy()


class PresetDialog(tk.Toplevel):
    """Выбор готовых новогодних привычек галочками."""

    def __init__(self, app):
        super().__init__(app)
        self.app = app
        self.c = app.c
        self.result = []
        self.vars = []
        self.configure(bg=self.c["panel"])
        self.title("Новогодние привычки")
        self.geometry(f"{app.f(620)}x{app.f(620)}")
        self.minsize(app.f(520), app.f(460))
        self.transient(app)
        self.grab_set()
        f = app.f

        head = tk.Frame(self, bg=self.c["panel"])
        head.pack(fill="x", padx=20, pady=(18, 6))
        tk.Label(head, text="🎄 Новогодние привычки", bg=self.c["panel"],
                 fg=self.c["text"], font=("Segoe UI", f(16), "bold")).pack(anchor="w")
        tk.Label(head, text="Отметьте галочками то, что хотите вести в декабре.\n"
                            "Потом всё можно переименовать и настроить под себя.",
                 bg=self.c["panel"], fg=self.c["muted"], justify="left",
                 font=("Segoe UI", f(10))).pack(anchor="w", pady=(4, 0))

        tools = tk.Frame(self, bg=self.c["panel"])
        tools.pack(fill="x", padx=20, pady=8)
        app.button(tools, "Выбрать все", self.select_all, small=True).pack(side="left")
        app.button(tools, "Снять все", self.select_none, small=True).pack(side="left", padx=6)
        self.counter = tk.Label(tools, text="", bg=self.c["panel"], fg=self.c["gold"],
                                font=("Consolas", f(10)))
        self.counter.pack(side="right")

        wrap = tk.Frame(self, bg=self.c["panel"])
        wrap.pack(fill="both", expand=True, padx=20)
        cv = tk.Canvas(wrap, bg=self.c["field"], highlightthickness=0)
        sb = ttk.Scrollbar(wrap, orient="vertical", command=cv.yview,
                           style="Fest.Vertical.TScrollbar")
        cv.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        cv.pack(side="left", fill="both", expand=True)
        inner = tk.Frame(cv, bg=self.c["field"])
        wid = cv.create_window((0, 0), window=inner, anchor="nw")
        inner.bind("<Configure>", lambda e: cv.configure(scrollregion=cv.bbox("all")))
        cv.bind("<Configure>", lambda e: cv.itemconfigure(wid, width=e.width))
        cv.bind_all("<MouseWheel>",
                    lambda e: cv.yview_scroll(int(-e.delta / 120) * 2, "units"))

        existing = {h["name"].lower() for h in app.habits}
        for i, (name, cat, target, note, phrase) in enumerate(PRESETS):
            row = tk.Frame(inner, bg=self.c["field"])
            row.pack(fill="x", padx=10, pady=4)
            var = tk.BooleanVar(value=False)
            self.vars.append((var, i))
            color = app.cat_color(cat)
            tk.Label(row, text="●", bg=self.c["field"], fg=color,
                     font=("Segoe UI", f(11))).pack(side="left", padx=(2, 6))
            cb = tk.Checkbutton(row, variable=var, bg=self.c["field"],
                                selectcolor=self.c["panel"], activebackground=self.c["field"],
                                command=self.update_counter)
            cb.pack(side="left")
            txt = tk.Frame(row, bg=self.c["field"])
            txt.pack(side="left", fill="x", expand=True)
            title = name + ("   (уже добавлена)" if name.lower() in existing else "")
            tk.Label(txt, text=title, bg=self.c["field"], fg=self.c["text"],
                     font=("Segoe UI", f(11), "bold")).pack(anchor="w")
            tk.Label(txt, text=f"{cat} · цель {target}/нед · {note}",
                     bg=self.c["field"], fg=self.c["muted"],
                     font=("Segoe UI", f(9))).pack(anchor="w")
            tk.Label(txt, text="❝ " + phrase, bg=self.c["field"], fg=color,
                     font=("Segoe UI", f(9), "italic")).pack(anchor="w")

        bar = tk.Frame(self, bg=self.c["panel"])
        bar.pack(fill="x", padx=20, pady=16)
        app.button(bar, "Отмена", self.destroy).pack(side="right")
        app.button(bar, "Добавить выбранные", self.apply, primary=True).pack(side="right", padx=8)
        self.bind("<Escape>", lambda e: self.destroy())
        self.update_counter()
        self.update_idletasks()
        self.geometry(f"+{app.winfo_rootx() + 220}+{max(app.winfo_rooty() + 60, 20)}")

    def update_counter(self):
        n = sum(1 for v, _ in self.vars if v.get())
        self.counter.configure(text=f"выбрано: {n}")

    def select_all(self):
        for v, _ in self.vars:
            v.set(True)
        self.update_counter()

    def select_none(self):
        for v, _ in self.vars:
            v.set(False)
        self.update_counter()

    def apply(self):
        self.result = [PRESETS[i] for v, i in self.vars if v.get()]
        self.destroy()


class PhraseDialog(tk.Toplevel):
    """Добавление собственной мотивационной фразы."""

    def __init__(self, app):
        super().__init__(app)
        self.app = app
        self.c = app.c
        self.result = None
        self.configure(bg=self.c["panel"])
        self.title("Своя мотивационная фраза")
        self.resizable(False, False)
        self.transient(app)
        self.grab_set()
        f = app.f
        tk.Label(self, text="❝ Своя фраза", bg=self.c["panel"], fg=self.c["text"],
                 font=("Segoe UI", f(15), "bold")).pack(anchor="w", padx=22, pady=(18, 2))
        tk.Label(self, text="Она попадёт в общую ротацию и будет появляться в шапке.",
                 bg=self.c["panel"], fg=self.c["muted"],
                 font=("Segoe UI", f(9))).pack(anchor="w", padx=22)
        self.txt = tk.Text(self, width=44, height=4, bg=self.c["field"], fg=self.c["text"],
                           relief="flat", insertbackground=self.c["gold"], wrap="word",
                           font=("Segoe UI", f(11)), highlightthickness=1,
                           highlightbackground=self.c["line"], highlightcolor=self.c["gold"])
        self.txt.pack(padx=22, pady=12)
        self.txt.focus_set()
        self.err = tk.Label(self, text="", bg=self.c["panel"], fg=self.c["danger"],
                            font=("Segoe UI", f(9)))
        self.err.pack(anchor="w", padx=22)
        bar = tk.Frame(self, bg=self.c["panel"])
        bar.pack(fill="x", padx=22, pady=(4, 18))
        app.button(bar, "Отмена", self.destroy).pack(side="right")
        app.button(bar, "Добавить", self.save, primary=True).pack(side="right", padx=8)
        self.bind("<Escape>", lambda e: self.destroy())
        self.update_idletasks()
        self.geometry(f"+{app.winfo_rootx() + 320}+{app.winfo_rooty() + 220}")

    def save(self):
        text = " ".join(self.txt.get("1.0", "end").split())
        if len(text) < 5:
            self.err.configure(text="Фраза слишком короткая.")
            return
        self.result = text[:180]
        self.destroy()


class Welcome(tk.Toplevel):
    """Первый запуск: новогодний набор, чистый лист или пример."""

    def __init__(self, app):
        super().__init__(app)
        self.app = app
        self.c = app.c
        self.choice = "presets"
        self.configure(bg=self.c["panel"])
        self.title("С Новым годом!")
        self.resizable(False, False)
        self.transient(app)
        self.grab_set()
        f = app.f
        tk.Label(self, text="🎄", bg=self.c["panel"], fg=self.c["green"],
                 font=("Segoe UI Emoji", 42)).pack(pady=(22, 0))
        tk.Label(self, text="Новогодний трекер привычек", bg=self.c["panel"],
                 fg=self.c["text"], font=("Segoe UI", f(17), "bold")).pack(padx=34)
        tk.Label(self, text="❝ " + PHRASES[0], bg=self.c["panel"], fg=self.c["gold"],
                 font=("Segoe UI", f(11), "italic")).pack(padx=34, pady=(6, 10))
        tk.Label(self, text="С чего начнём? Всё можно менять и удалять позже.",
                 bg=self.c["panel"], fg=self.c["muted"],
                 font=("Segoe UI", f(10))).pack(padx=34, pady=(0, 16))
        bar = tk.Frame(self, bg=self.c["panel"])
        bar.pack(padx=26, pady=(0, 24))
        app.button(bar, "🎄 Выбрать новогодние", lambda: self.pick("presets"),
                   primary=True).pack(side="left", padx=5)
        app.button(bar, "✨ Чистый лист", lambda: self.pick("empty")).pack(side="left", padx=5)
        app.button(bar, "Пример", lambda: self.pick("demo")).pack(side="left", padx=5)
        self.bind("<Escape>", lambda e: self.pick("empty"))
        self.update_idletasks()
        self.geometry(f"+{app.winfo_rootx() + 260}+{max(app.winfo_rooty() + 170, 30)}")

    def pick(self, value):
        self.choice = value
        self.destroy()


class NewYearHabits(tk.Tk):
    """Главное окно: привычки, мотивация, ёлка дня, аналитика и журнал."""

    def __init__(self):
        super().__init__()
        self.title("🎄 Новогодний трекер привычек")
        self.geometry("1380x940")
        self.minsize(1120, 700)

        self.habits = []
        self.phrases = [{"text": t, "custom": False} for t in PHRASES]
        self.views = []
        self.undo_stack = []
        self.prefs = {"theme": "Новогодняя ночь", "scale": 100, "snow": 90,
                      "speed": 1.0, "wind": 0.35, "flake": 2.6, "garland": True,
                      "blink": 1.0, "glow": True, "motion": True, "sound": True,
                      "phrase_every": 18}
        self.filters = {"q": "", "cat": "все", "state": "все", "sort": "свой порядок"}
        self.visible = []
        self.selected_id = None
        self.current_phrase = random.choice(PHRASES)
        self._loop = None
        self._snow = []
        self._snow_items = []
        self._bulbs = []
        self._stars = []
        self._tick_n = 0
        self._drag_iid = None
        self._phrase_flash = 0

        self.logger = setup_logging(LOGFILE, verbose=False)
        self.gui_log = GuiLog(self._log_sink)
        self.gui_log.setFormatter(logging.Formatter(
            "[%(asctime)s] [%(levelname)s] %(message)s", datefmt="%H:%M:%S"))
        self.logger.addHandler(self.gui_log)
        self.sound = Jingle(self.prefs["sound"])

        self.c = THEMES[self.prefs["theme"]]
        self.load()
        self.c = THEMES.get(self.prefs["theme"], THEMES["Новогодняя ночь"])
        self.build()
        self.logger.info(f"Загружено привычек: {len(self.habits)}, фраз: {len(self.phrases)}")
        self.protocol("WM_DELETE_WINDOW", self.on_close)

    # ─────────────────────────────────────────────────────────── утилиты
    def f(self, size):
        return max(8, round(size * self.prefs["scale"] / 100))

    def categories(self):
        cats = list(BASE_CATEGORIES)
        for h in self.habits:
            if h["category"] not in cats:
                cats.append(h["category"])
        return cats

    def cat_color(self, category):
        cats = self.categories()
        if category in cats:
            return self.c[CATEGORY_HUES[cats.index(category) % len(CATEGORY_HUES)]]
        return self.c["ice"]

    def habit_color(self, h):
        return h.get("color") or self.cat_color(h["category"])

    def button(self, parent, text, cmd, primary=False, danger=False, small=False):
        c = self.c
        if primary:
            bg, fg = c["gold"], c["on_gold"]
        elif danger:
            bg, fg = mix(c["panel"], c["danger"], .16), c["danger"]
        else:
            bg, fg = c["panel2"], c["text"]
        hover = c["amber"] if primary else c["line"]
        b = tk.Button(parent, text=text, command=cmd, bg=bg, fg=fg, relief="flat",
                      padx=10 if small else 15, pady=4 if small else 8, bd=0,
                      cursor="hand2",
                      font=("Segoe UI", self.f(9 if small else 10),
                            "bold" if primary else "normal"),
                      activebackground=hover, activeforeground=fg)
        b.bind("<Enter>", lambda e: b.configure(bg=hover))
        b.bind("<Leave>", lambda e: b.configure(bg=bg))
        return b

    def card(self, parent):
        return tk.Frame(parent, bg=self.c["panel"], highlightthickness=1,
                        highlightbackground=self.c["line"])

    # ─────────────────────────────────────────────────────────── данные
    def load(self):
        DATA.mkdir(parents=True, exist_ok=True)
        first = not STORE.exists()
        if not first:
            try:
                raw = json.loads(STORE.read_text(encoding="utf-8"))
                self.habits = [normalize(h) for h in raw.get("habits", [])]
                self.views = raw.get("views", [])
                saved = raw.get("phrases", [])
                if saved:
                    self.phrases = [{"text": p["text"], "custom": bool(p.get("custom"))}
                                    for p in saved if p.get("text")]
                self.prefs.update(raw.get("prefs", {}))
                self.filters.update(raw.get("filters", {}))
            except (ValueError, OSError, AttributeError) as exc:
                self.logger.error(f"Не удалось прочитать данные: {exc}")
        if first:
            self.update_idletasks()
            dlg = Welcome(self)
            self.wait_window(dlg)
            if dlg.choice == "presets":
                self.habits = []
                self.save()
                self.c = THEMES.get(self.prefs["theme"], THEMES["Новогодняя ночь"])
                self.build()
                self.open_presets()
            elif dlg.choice == "demo":
                self.habits = [normalize({"name": n, "category": c, "target": t,
                                          "note": note, "phrase": ph,
                                          "streak": random.randint(0, 6),
                                          "done_today": random.random() < .5})
                               for n, c, t, note, ph in PRESETS[:6]]
                self.logger.info("Загружен пример: 6 новогодних привычек")
            else:
                self.habits = []
                self.logger.info("Создан пустой список — заполняется вручную")
            self.save()

    def save(self):
        try:
            DATA.mkdir(parents=True, exist_ok=True)
            STORE.write_text(json.dumps(
                {"habits": self.habits, "phrases": self.phrases, "views": self.views,
                 "prefs": self.prefs, "filters": self.filters},
                ensure_ascii=False, indent=2), encoding="utf-8")
        except OSError as exc:
            self.logger.error(f"Ошибка записи: {exc}")

    # ─────────────────────────────────────────────────────────── разметка
    def build(self):
        for w in self.winfo_children():
            w.destroy()
        self.c = THEMES.get(self.prefs["theme"], THEMES["Новогодняя ночь"])
        self.configure(bg=self.c["bg"])
        self._snow = []
        self._snow_items = []
        self._bulbs = []
        self._burst = []
        self._stars = []
        self.styles()
        self.build_hero()
        self.build_body()
        self.render()
        self.start_loop()

    def styles(self):
        s = ttk.Style(self)
        try:
            s.theme_use("clam")
        except tk.TclError:
            pass
        c = self.c
        s.configure("Treeview", background=c["panel"], fieldbackground=c["panel"],
                    foreground=c["text"], rowheight=self.f(30), borderwidth=0,
                    font=("Segoe UI", self.f(10)))
        s.configure("Treeview.Heading", background=c["panel2"], foreground=c["gold"],
                    font=("Segoe UI", self.f(9), "bold"), relief="flat", padding=7)
        s.map("Treeview.Heading", background=[("active", c["line"])])
        s.map("Treeview", background=[("selected", c["line"])],
              foreground=[("selected", c["text"])])
        s.configure("TCombobox", fieldbackground=c["field"], background=c["panel2"],
                    foreground=c["text"], arrowcolor=c["gold"], bordercolor=c["line"],
                    lightcolor=c["field"], darkcolor=c["field"], padding=5)
        s.map("TCombobox", fieldbackground=[("readonly", c["field"])],
              foreground=[("readonly", c["text"])], bordercolor=[("focus", c["gold"])])
        self.option_add("*TCombobox*Listbox.background", c["field"])
        self.option_add("*TCombobox*Listbox.foreground", c["text"])
        self.option_add("*TCombobox*Listbox.selectBackground", c["line"])
        self.option_add("*TCombobox*Listbox.selectForeground", c["text"])
        self.option_add("*TCombobox*Listbox.font", ("Segoe UI", self.f(10)))
        s.configure("TNotebook", background=c["bg"], borderwidth=0, tabmargins=(0, 0, 0, 0))
        s.configure("TNotebook.Tab", background=c["panel"], foreground=c["muted"],
                    padding=(self.f(13), self.f(8)), borderwidth=0,
                    font=("Segoe UI", self.f(9), "bold"))
        s.map("TNotebook.Tab", background=[("selected", c["panel2"])],
              foreground=[("selected", c["gold"])])
        s.configure("TCheckbutton", background=c["panel2"], foreground=c["text"],
                    font=("Segoe UI", self.f(9)))
        s.map("TCheckbutton", background=[("active", c["panel2"])],
              foreground=[("active", c["gold"])])
        s.configure("Fest.Vertical.TScrollbar", gripcount=0, width=12,
                    background=c["gold"], troughcolor=c["field"], bordercolor=c["field"],
                    lightcolor=c["gold"], darkcolor=c["gold"], arrowcolor=c["ice"],
                    relief="flat")
        s.map("Fest.Vertical.TScrollbar",
              background=[("active", c["amber"]), ("pressed", c["amber"])])

    def build_hero(self):
        self.hero = tk.Canvas(self, height=self.f(214), bg=self.c["sky1"],
                              highlightthickness=0, bd=0)
        self.hero.pack(fill="x", side="top")
        self.hero.bind("<Configure>", lambda e: self.safe_static())
        acts = tk.Frame(self.hero, bg=self.c["sky2"])
        self.sound_btn = self.button(acts, "🔔 Звук вкл", self.toggle_sound, small=True)
        self.sound_btn.pack(side="right", padx=3)
        self.button(acts, "＋ Своя привычка", self.add_habit, primary=True,
                    small=True).pack(side="right", padx=3)
        self.button(acts, "🎄 Новогодние привычки", self.open_presets,
                    small=True).pack(side="right", padx=3)
        self.hero_acts = self.hero.create_window(0, 0, anchor="ne", window=acts)
        self.draw_static()

    def safe_static(self):
        try:
            self.draw_static()
        except tk.TclError:
            pass

    def draw_static(self):
        cv = self.hero
        w = max(cv.winfo_width(), 960)
        h = self.f(214)
        cv.configure(height=h)
        cv.delete("all")
        self._snow = []
        self._snow_items = []
        self._bulbs = []
        self._burst = []
        self._stars = []
        c = self.c
        for i in range(h):
            cv.create_rectangle(0, i, w, i + 1, outline="",
                                fill=mix(c["sky1"], c["sky2"], i / max(1, h - 1)))
        rnd = random.Random(2027)
        for _ in range(72):
            x, y = rnd.uniform(0, w), rnd.uniform(6, h * .6)
            r = rnd.uniform(.6, 1.8)
            item = cv.create_oval(x - r, y - r, x + r, y + r, outline="", fill=c["star"])
            self._stars.append((item, rnd.uniform(0, math.tau)))
        mx, my = w - 118, 62
        if self.prefs["glow"]:
            for rr, tt in ((48, .10), (35, .17), (26, .28)):
                cv.create_oval(mx - rr, my - rr, mx + rr, my + rr, outline="",
                               fill=mix(c["sky2"], c["star"], tt))
        cv.create_oval(mx - 19, my - 19, mx + 19, my + 19, outline="", fill=c["star"])
        cv.create_oval(mx - 10, my - 25, mx + 26, my + 12, outline="",
                       fill=mix(c["sky1"], c["sky2"], .55))
        for tx, sc in ((70, 1.0), (152, .7), (w - 250, .85), (w - 330, .58)):
            self.tree_shape(cv, tx, h - 14, sc)
        cv.create_rectangle(0, h - 14, w, h, outline="", fill=c["drift"])
        for i in range(10):
            x = i * w / 9
            cv.create_oval(x - 70, h - 28, x + 70, h + 22, outline="", fill=c["drift"])
        pts, bulbs = [], []
        n = 26
        for i in range(n + 1):
            x = 20 + i * (w - 40) / n
            y = 22 + 15 * math.sin(i / n * math.pi * 3)
            pts.extend([x, y])
            bulbs.append((x, y + 7))
        cv.create_line(*pts, fill=mix(c["line"], c["text"], .25), width=2, smooth=True)
        for x, y in bulbs:
            if self.prefs["glow"]:
                cv.create_oval(x - 7, y - 7, x + 7, y + 7, outline="",
                               fill=mix(c["sky2"], c["gold"], .12))
            self._bulbs.append(cv.create_oval(x - 3.6, y - 3.6, x + 3.6, y + 3.6,
                                              outline="", fill=c["gold"], tags="bulb"))
        cv.create_text(28, h - 112, anchor="w", text="❄  НОВОГОДНИЙ ЧЕЛЛЕНДЖ",
                       fill=c["ice"], font=("Segoe UI", self.f(9), "bold"))
        cv.create_text(26, h - 84, anchor="w", text="Трекер привычек",
                       fill=c["text"], font=("Segoe UI", self.f(25), "bold"))
        self.hero_phrase = cv.create_text(
            28, h - 46, anchor="w", text="❝ " + self.current_phrase, fill=c["gold"],
            font=("Segoe UI", self.f(12), "italic"), width=max(320, w - 420))
        cv.create_text(28, h - 16, anchor="w",
                       text="Отмечайте дни · собирайте серию · зажигайте ёлку",
                       fill=c["muted"], font=("Segoe UI", self.f(9)))
        cv.create_text(w - 26, h - 112, anchor="e", text="ДО НОВОГО ГОДА",
                       fill=c["muted"], font=("Segoe UI", self.f(9), "bold"))
        self.cd_item = cv.create_text(w - 26, h - 82, anchor="e", text="", fill=c["gold"],
                                      font=("Consolas", self.f(21), "bold"))
        cv.create_text(w - 26, h - 54, anchor="e", text=f"встречаем {new_year().year} ✨",
                       fill=c["ice"], font=("Segoe UI", self.f(10)))
        cv.coords(self.hero_acts, w - 18, 18)
        self.set_snow_count(self.prefs["snow"])
        self.update_countdown()

    def tree_shape(self, cv, x, base, scale):
        c = self.c
        hgt = 74 * scale
        cv.create_rectangle(x - 4 * scale, base - 10 * scale, x + 4 * scale, base,
                            outline="", fill=c["trunk"])
        for k in range(3):
            top = base - hgt + k * hgt * .26
            wide = (16 + k * 11) * scale
            cv.create_polygon(x, top, x - wide, top + hgt * .42, x + wide, top + hgt * .42,
                              outline="", fill=mix(c["tree"], c["sky1"], .18 * k))

    def set_snow_count(self, count):
        try:
            cv = self.hero
        except AttributeError:
            return
        w = max(cv.winfo_width(), 960)
        h = self.f(214)
        count = int(count)
        while len(self._snow) > count:
            self._snow.pop()
            cv.delete(self._snow_items.pop())
        while len(self._snow) < count:
            self._snow.append({"x": random.uniform(0, w), "y": random.uniform(0, h),
                               "r": random.uniform(.6, 1.0), "v": random.uniform(.35, 1.25),
                               "p": random.uniform(0, math.tau)})
            self._snow_items.append(cv.create_oval(0, 0, 0, 0, outline="",
                                                   fill=self.c["snow"], tags="snow"))

    def build_body(self):
        wrap = tk.Frame(self, bg=self.c["bg"])
        wrap.pack(fill="both", expand=True)
        self.body_cv = tk.Canvas(wrap, bg=self.c["bg"], highlightthickness=0)
        sb = ttk.Scrollbar(wrap, orient="vertical", command=self.body_cv.yview,
                           style="Fest.Vertical.TScrollbar")
        self.body_cv.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self.body_cv.pack(side="left", fill="both", expand=True)
        self.body = tk.Frame(self.body_cv, bg=self.c["bg"])
        self.body_id = self.body_cv.create_window((0, 0), window=self.body, anchor="nw")
        self.body.bind("<Configure>", lambda e: self.body_cv.configure(
            scrollregion=self.body_cv.bbox("all")))
        self.body_cv.bind("<Configure>", lambda e: self.body_cv.itemconfigure(
            self.body_id, width=e.width))
        self.bind_all("<MouseWheel>", self._wheel)
        self.bind_all("<Button-4>", lambda e: self.body_cv.yview_scroll(-3, "units"))
        self.bind_all("<Button-5>", lambda e: self.body_cv.yview_scroll(3, "units"))
        pad = self.f(18)
        self.build_stats(pad)
        self.build_motto(pad)
        self.build_toolbar(pad)
        self.build_decor(pad)
        self.build_views(pad)
        self.build_content(pad)
        self.build_status()
        self.bind_keys()

    def _wheel(self, event):
        try:
            w = self.winfo_containing(event.x_root, event.y_root)
        except KeyError:
            w = None
        while w is not None:
            if isinstance(w, (ScrolledText, ttk.Treeview, tk.Listbox)):
                return
            w = getattr(w, "master", None)
        self.body_cv.yview_scroll(int(-event.delta / 120) * 2, "units")

    def build_stats(self, pad):
        row = tk.Frame(self.body, bg=self.c["bg"])
        row.pack(fill="x", padx=pad, pady=(self.f(14), 0))
        self.stat_vars = {}
        specs = [("total", "ПРИВЫЧЕК", "gold"), ("today", "СЕГОДНЯ", "green"),
                 ("streak", "СРЕДНЯЯ СЕРИЯ", "amber"), ("week", "ЦЕЛЬ НЕДЕЛИ", "ice"),
                 ("best", "РЕКОРД", "red"), ("left", "ДНЕЙ ДО НГ", "violet")]
        for i, (key, label, hue) in enumerate(specs):
            card = self.card(row)
            card.grid(row=0, column=i, sticky="nsew",
                      padx=(0 if i == 0 else self.f(10), 0))
            row.columnconfigure(i, weight=1)
            tk.Frame(card, bg=self.c[hue], height=3).pack(fill="x")
            tk.Label(card, text=label, bg=self.c["panel"], fg=self.c["muted"],
                     font=("Segoe UI", self.f(8), "bold")).pack(anchor="w", padx=12,
                                                                pady=(9, 0))
            v = tk.StringVar(value="0")
            tk.Label(card, textvariable=v, bg=self.c["panel"], fg=self.c[hue],
                     font=("Consolas", self.f(21), "bold")).pack(anchor="w", padx=12)
            s = tk.StringVar(value="")
            tk.Label(card, textvariable=s, bg=self.c["panel"], fg=self.c["muted"],
                     font=("Segoe UI", self.f(8))).pack(anchor="w", padx=12, pady=(0, 10))
            self.stat_vars[key] = (v, s)

    def build_motto(self, pad):
        card = tk.Frame(self.body, bg=self.c["panel"], highlightthickness=1,
                        highlightbackground=self.c["gold"])
        card.pack(fill="x", padx=pad, pady=(self.f(12), 0))
        tk.Frame(card, bg=self.c["gold"], width=4).pack(side="left", fill="y")
        inner = tk.Frame(card, bg=self.c["panel"])
        inner.pack(side="left", fill="both", expand=True, padx=self.f(14), pady=self.f(11))
        tk.Label(inner, text="❝ МОТИВАЦИЯ ДНЯ", bg=self.c["panel"], fg=self.c["muted"],
                 font=("Segoe UI", self.f(8), "bold")).pack(anchor="w")
        self.motto = tk.Label(inner, text=self.current_phrase, bg=self.c["panel"],
                              fg=self.c["gold"], font=("Segoe UI", self.f(13), "italic"),
                              justify="left", wraplength=self.f(760), anchor="w")
        self.motto.pack(anchor="w", pady=(3, 0))
        self.motto_src = tk.Label(inner, text="", bg=self.c["panel"], fg=self.c["muted"],
                                  font=("Segoe UI", self.f(8)))
        self.motto_src.pack(anchor="w")
        tools = tk.Frame(card, bg=self.c["panel"])
        tools.pack(side="right", padx=self.f(14))
        self.button(tools, "🎲 Другая фраза", self.next_phrase, small=True).pack(pady=2, fill="x")
        self.button(tools, "＋ Своя фраза", self.add_phrase, small=True).pack(pady=2, fill="x")
        row2 = tk.Frame(tools, bg=self.c["panel"])
        row2.pack(pady=2, fill="x")
        self.button(row2, "📋 Копировать", self.copy_phrase, small=True).pack(side="left")
        self.button(row2, "🗑 Убрать", self.drop_phrase, small=True,
                    danger=True).pack(side="left", padx=(6, 0))

    def build_toolbar(self, pad):
        bar = self.card(self.body)
        bar.pack(fill="x", padx=pad, pady=(self.f(12), 0))
        inner = tk.Frame(bar, bg=self.c["panel"])
        inner.pack(fill="x", padx=self.f(12), pady=self.f(10))

        def lab(t):
            tk.Label(inner, text=t, bg=self.c["panel"], fg=self.c["muted"],
                     font=("Segoe UI", self.f(8), "bold")).pack(side="left", padx=(0, 6))

        lab("ПОИСК")
        self.e_q = tk.Entry(inner, width=17, bg=self.c["field"], fg=self.c["text"],
                            relief="flat", insertbackground=self.c["gold"],
                            font=("Segoe UI", self.f(10)), highlightthickness=1,
                            highlightbackground=self.c["line"], highlightcolor=self.c["gold"])
        self.e_q.pack(side="left", ipady=4, padx=(0, 12))
        self.e_q.insert(0, self.filters["q"])
        self.e_q.bind("<KeyRelease>", lambda e: self.set_filter("q", self.e_q.get()))
        lab("КАТЕГОРИЯ")
        self.cb_cat = ttk.Combobox(inner, values=["все"] + self.categories(), width=13,
                                   state="readonly", font=("Segoe UI", self.f(9)))
        self.cb_cat.set(self.filters["cat"] if self.filters["cat"] in
                        ["все"] + self.categories() else "все")
        self.cb_cat.pack(side="left", padx=(0, 12))
        self.cb_cat.bind("<<ComboboxSelected>>",
                         lambda e: self.set_filter("cat", self.cb_cat.get()))
        lab("СТАТУС")
        self.cb_state = ttk.Combobox(inner, values=["все", "выполнено сегодня", "не отмечено"],
                                     width=16, state="readonly", font=("Segoe UI", self.f(9)))
        self.cb_state.set(self.filters["state"])
        self.cb_state.pack(side="left", padx=(0, 12))
        self.cb_state.bind("<<ComboboxSelected>>",
                           lambda e: self.set_filter("state", self.cb_state.get()))
        lab("СОРТИРОВКА")
        self.cb_sort = ttk.Combobox(inner, values=["свой порядок", "серия ↓", "имя А→Я",
                                                   "неделя ↓", "категория"], width=13,
                                    state="readonly", font=("Segoe UI", self.f(9)))
        self.cb_sort.set(self.filters["sort"])
        self.cb_sort.pack(side="left")
        self.cb_sort.bind("<<ComboboxSelected>>",
                          lambda e: self.set_filter("sort", self.cb_sort.get()))
        self.button(inner, "＋ Своя привычка", self.add_habit, primary=True).pack(side="right")
        self.button(inner, "Сброс", self.reset_filters, small=True).pack(side="right", padx=8)
        self.button(inner, "Сохранить вид", self.save_view, small=True).pack(side="right")

    def build_decor(self, pad):
        panel = self.card(self.body)
        panel.pack(fill="x", padx=pad, pady=(self.f(12), 0))
        head = tk.Frame(panel, bg=self.c["panel"])
        head.pack(fill="x", padx=self.f(12), pady=(self.f(9), 0))
        tk.Label(head, text="🎁 ОФОРМЛЕНИЕ И МОТИВАЦИЯ — меняется сразу",
                 bg=self.c["panel"], fg=self.c["gold"],
                 font=("Segoe UI", self.f(9), "bold")).pack(side="left")
        self.button(head, "❔ Как пользоваться", self.show_help, small=True).pack(side="right")
        self.button(head, "Случайный наряд", self.randomize, small=True).pack(side="right", padx=6)
        self.button(head, "Сброс", self.reset_decor, small=True).pack(side="right")
        self.button(head, "Экспорт JSON", self.export_json, small=True).pack(side="right", padx=6)
        self.button(head, "Импорт", self.import_json, small=True).pack(side="right")

        grid = tk.Frame(panel, bg=self.c["panel"])
        grid.pack(fill="x", padx=self.f(12), pady=self.f(8))

        def slider(col, row, key, label, lo, hi, res, fmt):
            box = tk.Frame(grid, bg=self.c["panel"])
            box.grid(row=row, column=col, sticky="ew", padx=(0, self.f(16)), pady=3)
            grid.columnconfigure(col, weight=1)
            top = tk.Frame(box, bg=self.c["panel"])
            top.pack(fill="x")
            tk.Label(top, text=label, bg=self.c["panel"], fg=self.c["muted"],
                     font=("Segoe UI", self.f(8), "bold")).pack(side="left")
            val = tk.Label(top, text=fmt.format(self.prefs[key]), bg=self.c["panel"],
                           fg=self.c["ice"], font=("Consolas", self.f(9)))
            val.pack(side="right")
            sc = tk.Scale(box, from_=lo, to=hi, resolution=res, orient="horizontal",
                          showvalue=False, bg=self.c["panel"], troughcolor=self.c["field"],
                          activebackground=self.c["gold"], highlightthickness=0,
                          sliderrelief="flat", bd=0, length=self.f(148), width=10)
            sc.set(self.prefs[key])
            sc.pack(fill="x")

            def move(v, k=key, l=val, f=fmt):
                self.prefs[k] = float(v)
                l.configure(text=f.format(float(v)))
                self.apply_live(k)
            sc.configure(command=move)

        slider(0, 0, "snow", "СНЕГ, ХЛОПЬЯ", 0, 220, 5, "{:.0f}")
        slider(1, 0, "speed", "СКОРОСТЬ", 0.2, 3.0, .1, "{:.1f}×")
        slider(2, 0, "wind", "ВЕТЕР", -2.0, 2.0, .1, "{:+.1f}")
        slider(3, 0, "flake", "РАЗМЕР ХЛОПЬЕВ", 1.0, 5.0, .2, "{:.1f}")
        slider(0, 1, "blink", "МИГАНИЕ ГИРЛЯНДЫ", 0.0, 3.0, .1, "{:.1f}×")
        slider(1, 1, "phrase_every", "СМЕНА ФРАЗЫ, СЕК", 5, 60, 1, "{:.0f}")
        slider(2, 1, "scale", "МАСШТАБ", 85, 130, 5, "{:.0f}%")

        tg = tk.Frame(grid, bg=self.c["panel"])
        tg.grid(row=1, column=3, sticky="w", pady=3)
        self.v_garland = tk.BooleanVar(value=self.prefs["garland"])
        self.v_glow = tk.BooleanVar(value=self.prefs["glow"])
        self.v_motion = tk.BooleanVar(value=self.prefs["motion"])
        for var, text, key in ((self.v_garland, "Гирлянда", "garland"),
                               (self.v_glow, "Свечение", "glow"),
                               (self.v_motion, "Анимация", "motion")):
            ttk.Checkbutton(tg, text=text, variable=var,
                            command=lambda k=key, v=var: self.set_pref(k, v.get())
                            ).pack(anchor="w")
        trow = tk.Frame(grid, bg=self.c["panel"])
        trow.grid(row=2, column=0, columnspan=4, sticky="w", pady=(6, 0))
        tk.Label(trow, text="ТЕМА", bg=self.c["panel"], fg=self.c["muted"],
                 font=("Segoe UI", self.f(8), "bold")).pack(side="left", padx=(0, 6))
        self.cb_theme = ttk.Combobox(trow, values=list(THEMES), width=20, state="readonly",
                                     font=("Segoe UI", self.f(9)))
        self.cb_theme.set(self.prefs["theme"])
        self.cb_theme.pack(side="left")
        self.cb_theme.bind("<<ComboboxSelected>>",
                           lambda e: self.set_pref("theme", self.cb_theme.get()))
        self.v_sound = tk.BooleanVar(value=self.prefs["sound"])
        ttk.Checkbutton(trow, text="Звук", variable=self.v_sound,
                        command=lambda: self.set_pref("sound", self.v_sound.get())
                        ).pack(side="left", padx=14)
        self.button(trow, "🎄 Новогодние привычки", self.open_presets,
                    small=True).pack(side="left", padx=6)
        self.button(trow, "＋ Своя фраза", self.add_phrase, small=True).pack(side="left")

    def build_views(self, pad):
        row = tk.Frame(self.body, bg=self.c["bg"])
        row.pack(fill="x", padx=pad, pady=(self.f(10), 0))
        tk.Label(row, text="СОХРАНЁННЫЕ ВИДЫ:", bg=self.c["bg"], fg=self.c["muted"],
                 font=("Segoe UI", self.f(8), "bold")).pack(side="left", padx=(0, 8))
        self.views_row = tk.Frame(row, bg=self.c["bg"])
        self.views_row.pack(side="left", fill="x", expand=True)

    def build_content(self, pad):
        wrap = tk.Frame(self.body, bg=self.c["bg"])
        wrap.pack(fill="both", expand=True, padx=pad, pady=(self.f(12), self.f(16)))
        wrap.columnconfigure(0, weight=3)
        wrap.columnconfigure(1, weight=2, minsize=self.f(430))
        wrap.rowconfigure(0, weight=1)

        left = tk.Frame(wrap, bg=self.c["bg"])
        left.grid(row=0, column=0, sticky="nsew", padx=(0, self.f(12)))
        left.rowconfigure(0, weight=1)
        left.columnconfigure(0, weight=1)
        tc = self.card(left)
        tc.grid(row=0, column=0, sticky="nsew")
        self.tree = ttk.Treeview(tc, columns=("mark", "name", "cat", "streak", "week", "pct"),
                                 show="headings", selectmode="extended", height=12)
        for key, text, width, anchor in (("mark", "❄", self.f(44), "center"),
                                         ("name", "Привычка", self.f(220), "w"),
                                         ("cat", "Категория", self.f(110), "w"),
                                         ("streak", "Серия", self.f(70), "center"),
                                         ("week", "Неделя", self.f(84), "center"),
                                         ("pct", "30 дней", self.f(80), "center")):
            self.tree.heading(key, text=text)
            self.tree.column(key, width=width, anchor=anchor, stretch=(key == "name"))
        tsb = ttk.Scrollbar(tc, orient="vertical", command=self.tree.yview,
                            style="Fest.Vertical.TScrollbar")
        self.tree.configure(yscrollcommand=tsb.set)
        self.tree.pack(side="left", fill="both", expand=True,
                       padx=(self.f(8), 0), pady=self.f(8))
        tsb.pack(side="right", fill="y", pady=self.f(8), padx=(0, self.f(8)))
        self.tree.tag_configure("odd", background=self.c["panel"])
        self.tree.tag_configure("even", background=mix(self.c["panel"], self.c["panel2"], .7))
        self.tree.bind("<<TreeviewSelect>>", self.on_select)
        self.tree.bind("<Double-1>", lambda e: self.edit_habit())
        self.tree.bind("<ButtonPress-1>", self.drag_start, add="+")
        self.tree.bind("<B1-Motion>", self.drag_move)
        self.tree.bind("<ButtonRelease-1>", self.drag_end)

        self.empty = tk.Frame(tc, bg=self.c["panel"])
        tk.Label(self.empty, text="🎄", bg=self.c["panel"], fg=self.c["green"],
                 font=("Segoe UI Emoji", self.f(34))).pack(pady=(self.f(28), 4))
        tk.Label(self.empty, text="Здесь будут ваши новогодние привычки",
                 bg=self.c["panel"], fg=self.c["text"],
                 font=("Segoe UI", self.f(14), "bold")).pack()
        self.empty_phrase = tk.Label(self.empty, text="❝ " + self.current_phrase,
                                     bg=self.c["panel"], fg=self.c["gold"],
                                     font=("Segoe UI", self.f(11), "italic"),
                                     wraplength=self.f(420), justify="center")
        self.empty_phrase.pack(pady=(8, 14))
        er = tk.Frame(self.empty, bg=self.c["panel"])
        er.pack(pady=(0, self.f(28)))
        self.button(er, "🎄 Выбрать новогодние", self.open_presets,
                    primary=True).pack(side="left", padx=5)
        self.button(er, "＋ Своя привычка", self.add_habit).pack(side="left", padx=5)

        acts = tk.Frame(left, bg=self.c["bg"])
        acts.grid(row=1, column=0, sticky="ew", pady=(self.f(10), 0))
        self.button(acts, "✓ Отметить сегодня", self.toggle_today,
                    primary=True).pack(side="left")
        self.button(acts, "Изменить", self.edit_habit).pack(side="left", padx=6)
        self.button(acts, "Удалить", self.delete_habits, danger=True).pack(side="left")
        self.button(acts, "↺ Вернуть", self.undo_delete).pack(side="left", padx=6)
        self.button(acts, "Новый день", self.roll_day).pack(side="right")

        self.nb = ttk.Notebook(wrap)
        self.nb.grid(row=0, column=1, sticky="nsew")
        self.tab_tree = tk.Frame(self.nb, bg=self.c["panel"])
        self.tab_card = tk.Frame(self.nb, bg=self.c["panel"])
        self.tab_chart = tk.Frame(self.nb, bg=self.c["panel"])
        self.tab_log = tk.Frame(self.nb, bg=self.c["panel"])
        self.nb.add(self.tab_tree, text="Ёлка дня")
        self.nb.add(self.tab_card, text="Карточка")
        self.nb.add(self.tab_chart, text="Аналитика")
        self.nb.add(self.tab_log, text="Журнал")
        self.build_tree_tab()
        self.build_card_tab()
        self.build_chart_tab()
        self.build_log_tab()

    def build_tree_tab(self):
        t = self.tab_tree
        tk.Label(t, text="ЁЛКА ДНЯ", bg=self.c["panel"], fg=self.c["gold"],
                 font=("Segoe UI", self.f(9), "bold")).pack(anchor="w", padx=self.f(16),
                                                            pady=(self.f(14), 0))
        self.tree_status = tk.Label(t, text="", bg=self.c["panel"], fg=self.c["muted"],
                                    justify="left", font=("Segoe UI", self.f(10)))
        self.tree_status.pack(anchor="w", padx=self.f(16))
        self.tree_phrase = tk.Label(t, text="", bg=self.c["panel"], fg=self.c["gold"],
                                    justify="left", wraplength=self.f(380),
                                    font=("Segoe UI", self.f(10), "italic"))
        self.tree_phrase.pack(anchor="w", padx=self.f(16), pady=(4, 0))
        self.xmas = tk.Canvas(t, bg=self.c["panel"], highlightthickness=0, height=self.f(300))
        self.xmas.pack(fill="both", expand=True, padx=self.f(12), pady=self.f(10))
        self.xmas.bind("<Configure>", lambda e: self.safe_xmas())

    def build_card_tab(self):
        t = self.tab_card
        self.card_title = tk.Label(t, text="Выберите привычку", bg=self.c["panel"],
                                   fg=self.c["text"], font=("Segoe UI", self.f(15), "bold"),
                                   wraplength=self.f(380), justify="left")
        self.card_title.pack(anchor="w", padx=self.f(16), pady=(self.f(14), 2))
        self.card_cat = tk.Label(t, text="", bg=self.c["panel"], fg=self.c["ice"],
                                 font=("Segoe UI", self.f(9), "bold"))
        self.card_cat.pack(anchor="w", padx=self.f(16))
        self.card_info = tk.Label(t, text="Двойной клик по строке — редактирование.\n"
                                          "Квадратики ниже — отметки за 30 дней.",
                                  bg=self.c["panel"], fg=self.c["muted"], justify="left",
                                  font=("Consolas", self.f(9)), wraplength=self.f(380))
        self.card_info.pack(anchor="w", padx=self.f(16), pady=self.f(10))
        self.card_phrase = tk.Label(t, text="", bg=self.c["panel"], fg=self.c["gold"],
                                    justify="left", wraplength=self.f(380),
                                    font=("Segoe UI", self.f(11), "italic"))
        self.card_phrase.pack(anchor="w", padx=self.f(16), pady=(0, 8))
        tk.Label(t, text="ОТМЕТКИ ЗА 30 ДНЕЙ — НАЖМИТЕ НА ДЕНЬ", bg=self.c["panel"],
                 fg=self.c["muted"], font=("Segoe UI", self.f(8), "bold")).pack(
            anchor="w", padx=self.f(16))
        self.daygrid = tk.Frame(t, bg=self.c["panel"])
        self.daygrid.pack(anchor="w", padx=self.f(16), pady=(6, 10))
        bar = tk.Frame(t, bg=self.c["panel"])
        bar.pack(fill="x", padx=self.f(16), pady=(0, self.f(14)))
        self.button(bar, "Изменить", self.edit_habit, small=True).pack(side="left")
        self.button(bar, "Удалить", self.delete_habits, small=True,
                    danger=True).pack(side="left", padx=6)
        self.button(bar, "Очистить отметки", self.clear_days, small=True).pack(side="left")

    def build_chart_tab(self):
        t = self.tab_chart
        tk.Label(t, text="АНАЛИТИКА", bg=self.c["panel"], fg=self.c["gold"],
                 font=("Segoe UI", self.f(9), "bold")).pack(anchor="w", padx=self.f(16),
                                                            pady=(self.f(14), 0))
        self.chart = tk.Canvas(t, bg=self.c["panel"], highlightthickness=0, height=self.f(380))
        self.chart.pack(fill="both", expand=True, padx=self.f(12), pady=self.f(10))
        self.chart.bind("<Configure>", lambda e: self.safe_chart())

    def build_log_tab(self):
        t = self.tab_log
        top = tk.Frame(t, bg=self.c["panel"])
        top.pack(fill="x", padx=self.f(12), pady=(self.f(12), 6))
        tk.Label(top, text="data/app.log", bg=self.c["panel"], fg=self.c["muted"],
                 font=("Consolas", self.f(9))).pack(side="left")
        self.v_verbose = tk.BooleanVar(value=False)
        ttk.Checkbutton(top, text="--verbose", variable=self.v_verbose,
                        command=self.toggle_verbose).pack(side="right")
        self.button(top, "Очистить", self.clear_log, small=True).pack(side="right", padx=8)
        self.logbox = ScrolledText(t, bg=self.c["field"], fg=self.c["text"], relief="flat",
                                   font=("Consolas", self.f(9)), wrap="word", height=16,
                                   insertbackground=self.c["gold"])
        self.logbox.pack(fill="both", expand=True, padx=self.f(12), pady=(0, self.f(12)))
        self.logbox.configure(state="disabled")
        for lvl, hue in (("DEBUG", "violet"), ("INFO", "green"),
                         ("WARNING", "amber"), ("ERROR", "danger")):
            self.logbox.tag_configure(lvl, foreground=self.c[hue])

    def build_status(self):
        bar = tk.Frame(self, bg=self.c["panel2"], height=self.f(30))
        bar.pack(fill="x", side="bottom")
        bar.pack_propagate(False)
        self.status = tk.StringVar(value="Готово")
        tk.Label(bar, textvariable=self.status, bg=self.c["panel2"], fg=self.c["text"],
                 font=("Segoe UI", self.f(9))).pack(side="left", padx=self.f(16))
        tk.Label(bar, text="Ctrl+N — своя привычка · Ctrl+P — новогодние · Пробел — отметить · "
                           "Del — удалить · Ctrl+Z — вернуть · Ctrl+M — новая фраза",
                 bg=self.c["panel2"], fg=self.c["muted"],
                 font=("Segoe UI", self.f(8))).pack(side="right", padx=self.f(16))

    def bind_keys(self):
        self.bind("<Control-n>", lambda e: self.add_habit())
        self.bind("<Control-N>", lambda e: self.add_habit())
        self.bind("<Control-p>", lambda e: self.open_presets())
        self.bind("<Control-P>", lambda e: self.open_presets())
        self.bind("<Control-m>", lambda e: self.next_phrase())
        self.bind("<Control-M>", lambda e: self.next_phrase())
        self.bind("<Control-z>", lambda e: self.undo_delete())
        self.bind("<Control-s>", lambda e: self.save())
        self.bind("<F5>", lambda e: self.render())
        self.bind("<Delete>", lambda e: self.delete_habits())
        self.bind("<space>", self.space_mark)

    def space_mark(self, _):
        if isinstance(self.focus_get(), (tk.Entry, tk.Spinbox, ScrolledText, tk.Scale, tk.Text)):
            return
        self.toggle_today()
        return "break"

    # ─────────────────────────────────────────────────────────── анимация
    def start_loop(self):
        if self._loop:
            try:
                self.after_cancel(self._loop)
            except ValueError:
                pass
        self._loop = self.after(33, self.tick)

    def tick(self):
        self._tick_n += 1
        try:
            self.animate()
        except tk.TclError:
            return
        self._loop = self.after(33, self.tick)

    def animate(self):
        cv = self.hero
        w = max(cv.winfo_width(), 960)
        h = self.f(214)
        c = self.c
        if self.prefs["motion"]:
            for flake, item in zip(self._snow, self._snow_items):
                flake["p"] += .03
                flake["y"] += flake["v"] * self.prefs["speed"] * 1.9
                flake["x"] += self.prefs["wind"] * .9 + math.sin(flake["p"]) * .35
                if flake["y"] > h + 4:
                    flake["y"] = -4
                    flake["x"] = random.uniform(0, w)
                if flake["x"] < -6:
                    flake["x"] = w + 4
                if flake["x"] > w + 6:
                    flake["x"] = -4
                r = self.prefs["flake"] * flake["r"]
                cv.coords(item, flake["x"] - r, flake["y"] - r, flake["x"] + r, flake["y"] + r)
        palette = [c["gold"], c["red"], c["green"], c["ice"], c["violet"], c["amber"]]
        for i, bulb in enumerate(self._bulbs):
            if not self.prefs["garland"]:
                cv.itemconfigure(bulb, fill=mix(c["line"], c["panel"], .4))
                continue
            phase = self._tick_n * .06 * max(.05, self.prefs["blink"]) + i * .7
            k = (math.sin(phase) + 1) / 2
            hue = palette[i % len(palette)]
            cv.itemconfigure(bulb, fill=mix(mix(c["sky2"], hue, .35), hue, k))
        if self._tick_n % 3 == 0:
            for item, phase in self._stars:
                k = (math.sin(self._tick_n * .04 + phase) + 1) / 2
                cv.itemconfigure(item, fill=mix(c["sky2"], c["star"], .35 + .65 * k))
        if self._burst:
            cv.delete("burst")
            alive = []
            for p in self._burst:
                p["vy"] += .16
                p["x"] += p["vx"]
                p["y"] += p["vy"]
                p["life"] -= .02
                if p["life"] > 0 and p["y"] < h + 10:
                    alive.append(p)
                    r = p["r"] * p["life"]
                    cv.create_oval(p["x"] - r, p["y"] - r, p["x"] + r, p["y"] + r,
                                   outline="", fill=p["col"], tags="burst")
            self._burst = alive
        if self._phrase_flash > 0:
            self._phrase_flash -= 1
            k = self._phrase_flash / 24
            cv.itemconfigure(self.hero_phrase, fill=mix(c["gold"], c["snow"], k))
        frames = max(5, int(self.prefs["phrase_every"])) * 30
        if self._tick_n % frames == 0:
            self.next_phrase(auto=True)
        if self._tick_n % 15 == 0:
            self.update_countdown()

    def update_countdown(self):
        delta = new_year() - datetime.now()
        d = max(0, delta.days)
        hrs, rem = divmod(max(0, delta.seconds), 3600)
        mins, secs = divmod(rem, 60)
        try:
            self.hero.itemconfigure(self.cd_item,
                                    text=f"{d} {plural(d, 'день', 'дня', 'дней')} "
                                         f"{hrs:02d}:{mins:02d}:{secs:02d}")
        except (tk.TclError, AttributeError):
            pass

    def celebrate(self, color):
        if not self.prefs["motion"]:
            return
        w = max(self.hero.winfo_width(), 960)
        h = self.f(214)
        for _ in range(40):
            a = random.uniform(0, math.tau)
            sp = random.uniform(1.6, 6.4)
            self._burst.append({"x": w * .5 + random.uniform(-110, 110), "y": h * .6,
                                "vx": math.cos(a) * sp, "vy": math.sin(a) * sp - 2.6,
                                "r": random.uniform(2, 4.8), "life": 1.0,
                                "col": random.choice([color, self.c["gold"], self.c["snow"],
                                                      self.c["red"], self.c["green"]])})

    # ─────────────────────────────────────────────────────────── мотивация
    def phrase_pool(self):
        return [p["text"] for p in self.phrases] or PHRASES

    def next_phrase(self, auto=False, force=None):
        pool = self.phrase_pool()
        text = force or random.choice([p for p in pool if p != self.current_phrase] or pool)
        self.current_phrase = text
        self._phrase_flash = 24
        try:
            self.hero.itemconfigure(self.hero_phrase, text="❝ " + text)
            self.motto.configure(text=text, fg=self.c["gold"])
            custom = any(p["text"] == text and p["custom"] for p in self.phrases)
            self.motto_src.configure(text=("ваша фраза" if custom else "новогодняя мудрость")
                                          + f" · всего фраз: {len(pool)}")
            self.empty_phrase.configure(text="❝ " + text)
        except (tk.TclError, AttributeError):
            pass
        if not auto:
            self.logger.debug("Новая мотивационная фраза выбрана вручную")
            self.save()

    def add_phrase(self):
        dlg = PhraseDialog(self)
        self.wait_window(dlg)
        if not dlg.result:
            return
        self.phrases.append({"text": dlg.result, "custom": True})
        self.logger.info("Добавлена своя мотивационная фраза")
        self.next_phrase(force=dlg.result)
        self.save()
        self.status.set("Своя фраза добавлена в ротацию")

    def drop_phrase(self):
        for i, p in enumerate(self.phrases):
            if p["text"] == self.current_phrase:
                if not p["custom"]:
                    self.status.set("Убирать можно только свои фразы")
                    return
                self.phrases.pop(i)
                self.logger.warning("Удалена своя мотивационная фраза")
                self.next_phrase()
                self.save()
                return
        self.status.set("Фраза не найдена в списке")

    def copy_phrase(self):
        self.clipboard_clear()
        self.clipboard_append(self.current_phrase)
        self.status.set("Фраза скопирована в буфер обмена")

    # ─────────────────────────────────────────────────────────── фильтры
    def set_filter(self, key, value):
        self.filters[key] = value
        self.render()
        self.save()

    def reset_filters(self):
        self.filters = {"q": "", "cat": "все", "state": "все", "sort": "свой порядок"}
        self.e_q.delete(0, "end")
        self.cb_cat.set("все")
        self.cb_state.set("все")
        self.cb_sort.set("свой порядок")
        self.logger.debug("Фильтры сброшены")
        self.render()
        self.save()

    def compute_visible(self):
        q = self.filters["q"].strip().lower()
        cat, state = self.filters["cat"], self.filters["state"]
        out = []
        for h in self.habits:
            if q and q not in h["name"].lower() and q not in h["note"].lower() \
                    and q not in h["category"].lower() and q not in h["phrase"].lower():
                continue
            if cat != "все" and h["category"] != cat:
                continue
            done = iso(today()) in h["days"]
            if state == "выполнено сегодня" and not done:
                continue
            if state == "не отмечено" and done:
                continue
            out.append(h)
        mode = self.filters["sort"]
        if mode == "серия ↓":
            out.sort(key=lambda h: -streak_of(h["days"]))
        elif mode == "имя А→Я":
            out.sort(key=lambda h: h["name"].lower())
        elif mode == "неделя ↓":
            out.sort(key=lambda h: -week_count(h["days"]) / h["target"])
        elif mode == "категория":
            out.sort(key=lambda h: (h["category"], h["name"].lower()))
        return out

    # ─────────────────────────────────────────────────────────── рендер
    def render(self):
        self.visible = self.compute_visible()
        self.tree.delete(*self.tree.get_children())
        if not self.visible:
            self.tree.pack_forget()
            self.empty.pack(fill="both", expand=True)
        else:
            self.empty.pack_forget()
            self.tree.pack(side="left", fill="both", expand=True,
                           padx=(self.f(8), 0), pady=self.f(8))
        for i, h in enumerate(self.visible):
            done = iso(today()) in h["days"]
            last30 = sum(1 for k in range(30) if iso(today() - timedelta(days=k)) in h["days"])
            tag = "c" + h["id"]
            self.tree.tag_configure(tag, foreground=self.habit_color(h))
            self.tree.insert("", "end", iid=h["id"],
                             tags=("odd" if i % 2 else "even", tag),
                             values=("❄" if done else "·", h["name"], h["category"],
                                     f"{streak_of(h['days'])} дн",
                                     f"{week_count(h['days'])}/{h['target']}",
                                     f"{round(last30 / 30 * 100)}%"))
        if self.selected_id and self.selected_id in [h["id"] for h in self.visible]:
            self.tree.selection_set(self.selected_id)
        self.render_stats()
        self.render_views()
        self.render_card()
        self.safe_xmas()
        self.safe_chart()
        self.status.set(f"Показано {len(self.visible)} из {len(self.habits)} · "
                        f"данные: data/habits.json")

    def render_stats(self):
        n = len(self.habits)
        done = sum(1 for h in self.habits if iso(today()) in h["days"])
        streaks = [streak_of(h["days"]) for h in self.habits]
        avg = sum(streaks) / n if n else 0.0
        best = max((best_streak(h["days"]) for h in self.habits), default=0)
        wk = sum(week_count(h["days"]) for h in self.habits)
        goal = sum(h["target"] for h in self.habits)
        left = max(0, (new_year() - datetime.now()).days)
        data = {"total": (str(n), f"категорий: {len({h['category'] for h in self.habits})}"),
                "today": (f"{done}/{n}" if n else "0", "отмечено сегодня"),
                "streak": (f"{avg:.1f}", "дней подряд в среднем"),
                "week": (f"{wk}/{goal}" if goal else "0", "отметок к цели недели"),
                "best": (str(best), "лучшая серия за всё время"),
                "left": (str(left), plural(left, "день до праздника",
                                           "дня до праздника", "дней до праздника"))}
        for key, (value, sub) in data.items():
            v, s = self.stat_vars[key]
            v.set(value)
            s.set(sub)

    def render_views(self):
        for w in self.views_row.winfo_children():
            w.destroy()
        if not self.views:
            tk.Label(self.views_row, text="пока нет — настройте фильтры и нажмите "
                                          "«Сохранить вид»", bg=self.c["bg"],
                     fg=self.c["muted"], font=("Segoe UI", self.f(8))).pack(side="left")
            return
        for v in self.views:
            chip = tk.Frame(self.views_row, bg=self.c["panel"], highlightthickness=1,
                            highlightbackground=self.c["line"])
            chip.pack(side="left", padx=(0, 6))
            tk.Button(chip, text="▸ " + v["name"], bg=self.c["panel"], fg=self.c["ice"],
                      relief="flat", cursor="hand2", padx=8, pady=3,
                      font=("Segoe UI", self.f(8), "bold"),
                      activebackground=self.c["line"], activeforeground=self.c["text"],
                      command=lambda vv=v: self.apply_view(vv)).pack(side="left")
            tk.Button(chip, text="×", bg=self.c["panel"], fg=self.c["muted"], relief="flat",
                      cursor="hand2", padx=6, pady=3, font=("Segoe UI", self.f(8)),
                      activebackground=self.c["danger"], activeforeground="#ffffff",
                      command=lambda vv=v: self.drop_view(vv)).pack(side="left")

    def render_card(self):
        h = self.current()
        if not h:
            self.card_title.configure(text="Выберите привычку")
            self.card_cat.configure(text="")
            self.card_phrase.configure(text="")
            self.card_info.configure(text="Двойной клик по строке — редактирование.\n"
                                          "Квадратики ниже — отметки за 30 дней.")
            for w in self.daygrid.winfo_children():
                w.destroy()
            return
        color = self.habit_color(h)
        self.card_title.configure(text=h["name"])
        self.card_cat.configure(
            text=f"{h['category'].upper()} · цель {h['target']} "
                 f"{plural(h['target'], 'день', 'дня', 'дней')} в неделю", fg=color)
        last30 = sum(1 for k in range(30) if iso(today() - timedelta(days=k)) in h["days"])
        self.card_info.configure(
            text=f"серия:      {streak_of(h['days'])} дн\n"
                 f"рекорд:     {best_streak(h['days'])} дн\n"
                 f"неделя:     {week_count(h['days'])} из {h['target']}\n"
                 f"30 дней:    {last30} отметок ({round(last30 / 30 * 100)}%)\n"
                 f"всего:      {len(h['days'])} отметок\n"
                 f"заметка:    {h['note'] or '—'}")
        self.card_phrase.configure(text="❝ " + (h["phrase"] or self.current_phrase))
        for w in self.daygrid.winfo_children():
            w.destroy()
        for k in range(29, -1, -1):
            d = today() - timedelta(days=k)
            on = iso(d) in h["days"]
            row, col = divmod(29 - k, 10)
            b = tk.Button(self.daygrid, text=str(d.day), width=3,
                          bg=color if on else self.c["field"],
                          fg=self.c["on_gold"] if on else self.c["muted"],
                          relief="flat", cursor="hand2",
                          font=("Consolas", self.f(8), "bold" if on else "normal"),
                          activebackground=self.c["gold"], activeforeground=self.c["on_gold"],
                          command=lambda dd=d: self.toggle_day(dd))
            b.grid(row=row, column=col, padx=2, pady=2)
            if d == today():
                b.configure(highlightthickness=2, highlightbackground=self.c["gold"])

    def safe_xmas(self):
        try:
            self.draw_xmas()
        except (tk.TclError, AttributeError):
            pass

    def draw_xmas(self):
        cv = self.xmas
        cv.delete("all")
        w = max(cv.winfo_width(), 320)
        h = max(cv.winfo_height(), self.f(280))
        c = self.c
        cx, base = w / 2, h - 24
        cv.create_rectangle(0, h - 16, w, h, outline="", fill=c["drift"])
        cv.create_rectangle(cx - 12, base - 16, cx + 12, base, outline="", fill=c["trunk"])
        tiers, height = 4, h - 70
        for k in range(tiers):
            top = 40 + k * height / tiers * .72
            wide = 34 + k * (w * .16)
            cv.create_polygon(cx, top, cx - wide, top + height / tiers,
                              cx + wide, top + height / tiers, outline="",
                              fill=mix(c["tree"], c["panel"], .1 * k))
        done = [x for x in self.habits if iso(today()) in x["days"]]
        total = len(self.habits)
        spots = []
        for k in range(tiers):
            top = 40 + k * height / tiers * .72
            bottom = top + height / tiers
            wide = 34 + k * (w * .16)
            count = 3 + k * 2
            for i in range(count):
                t = (i + 1) / (count + 1)
                spots.append((cx - wide * .78 + t * wide * 1.56,
                              top + (bottom - top) * .72))
        for i, (x, y) in enumerate(spots):
            if i < len(done):
                col = self.habit_color(done[i])
                if self.prefs["glow"]:
                    cv.create_oval(x - 11, y - 11, x + 11, y + 11, outline="",
                                   fill=mix(c["panel"], col, .22))
                cv.create_oval(x - 6, y - 6, x + 6, y + 6, outline="", fill=col)
                cv.create_oval(x - 2.4, y - 3.6, x + .6, y - .6, outline="",
                               fill=mix(col, "#ffffff", .6))
            else:
                cv.create_oval(x - 5, y - 5, x + 5, y + 5, outline=c["line"],
                               fill=mix(c["panel"], c["line"], .5))
        all_done = total > 0 and len(done) == total
        star = c["gold"] if all_done else mix(c["panel"], c["muted"], .5)
        sx, sy, r = cx, 32, 13
        pts = []
        for i in range(10):
            ang = -math.pi / 2 + i * math.pi / 5
            rr = r if i % 2 == 0 else r * .45
            pts.extend([sx + math.cos(ang) * rr, sy + math.sin(ang) * rr])
        if all_done and self.prefs["glow"]:
            cv.create_oval(sx - 24, sy - 24, sx + 24, sy + 24, outline="",
                           fill=mix(c["panel"], c["gold"], .18))
        cv.create_polygon(*pts, outline="", fill=star)
        if not total:
            self.tree_status.configure(text="Добавьте привычки — и ёлка начнёт загоражаться\n"
                                            "за каждую отметку сегодняшнего дня.")
            self.tree_phrase.configure(text="❝ " + self.current_phrase)
        else:
            self.tree_status.configure(
                text=f"Сегодня зажжено {len(done)} из {total} "
                     f"{plural(total, 'шара', 'шаров', 'шаров')}.")
            self.tree_phrase.configure(
                text="❝ Звезда горит — все привычки закрыты!" if all_done
                else "❝ " + self.current_phrase)

    def safe_chart(self):
        try:
            self.draw_chart()
        except (tk.TclError, AttributeError):
            pass

    def draw_chart(self):
        cv = self.chart
        cv.delete("all")
        w = max(cv.winfo_width(), 340)
        c = self.c
        if not self.habits:
            cv.create_text(w / 2, 60, text="Нет данных — добавьте привычки",
                           fill=c["muted"], font=("Segoe UI", self.f(11)))
            return
        groups = {}
        for h in self.habits:
            groups[h["category"]] = groups.get(h["category"], 0) + 1
        y = 16
        cv.create_text(12, y, anchor="w", text="ПРИВЫЧЕК ПО КАТЕГОРИЯМ", fill=c["muted"],
                       font=("Segoe UI", self.f(8), "bold"))
        y += 18
        total = max(1, sum(groups.values()))
        bar_w = w - 150
        stipples = ["", "gray25", "gray50", "gray12", "gray75", ""]
        for i, (name, count) in enumerate(sorted(groups.items(), key=lambda kv: -kv[1])):
            col = self.cat_color(name)
            cv.create_text(12, y + 9, anchor="w", text=name[:14], fill=c["text"],
                           font=("Segoe UI", self.f(9)))
            cv.create_rectangle(112, y + 2, 112 + bar_w, y + 18, fill=c["field"], outline="")
            cv.create_rectangle(112, y + 2, 112 + bar_w * count / total, y + 18,
                                fill=col, outline="", stipple=stipples[i % len(stipples)])
            cv.create_text(w - 10, y + 10, anchor="e", text=str(count), fill=col,
                           font=("Consolas", self.f(10), "bold"))
            y += 25
        y += 12
        cv.create_text(12, y, anchor="w", text="ТОП СЕРИЙ", fill=c["muted"],
                       font=("Segoe UI", self.f(8), "bold"))
        y += 18
        top = sorted(self.habits, key=lambda h: -streak_of(h["days"]))[:5]
        mx = max(1, max(streak_of(h["days"]) for h in top))
        for h in top:
            col, st = self.habit_color(h), streak_of(h["days"])
            cv.create_text(12, y + 9, anchor="w", text=h["name"][:15], fill=c["text"],
                           font=("Segoe UI", self.f(9)))
            cv.create_rectangle(112, y + 2, 112 + bar_w, y + 18, fill=c["field"], outline="")
            cv.create_rectangle(112, y + 2, 112 + bar_w * st / mx, y + 18, fill=col, outline="")
            cv.create_text(w - 10, y + 10, anchor="e", text=f"{st} дн", fill=col,
                           font=("Consolas", self.f(9), "bold"))
            y += 25
        y += 12
        cv.create_text(12, y, anchor="w", text="ОТМЕТКИ ЗА 14 ДНЕЙ", fill=c["muted"],
                       font=("Segoe UI", self.f(8), "bold"))
        y += 16
        counts = [sum(1 for h in self.habits if iso(today() - timedelta(days=k)) in h["days"])
                  for k in range(13, -1, -1)]
        mx = max(1, max(counts))
        bw = (w - 24) / 14
        base = y + 96
        for i, value in enumerate(counts):
            bh = max(3, value / mx * 84)
            x = 12 + i * bw
            col = c["gold"] if i == 13 else (c["green"] if value == len(self.habits) else c["ice"])
            cv.create_rectangle(x + 2, base - bh, x + bw - 4, base, fill=col, outline="")
            cv.create_text(x + bw / 2, base - bh - 8, text=str(value), fill=c["muted"],
                           font=("Consolas", self.f(8)))
            cv.create_text(x + bw / 2, base + 10,
                           text="сег" if i == 13 else str((today() - timedelta(days=13 - i)).day),
                           fill=c["gold"] if i == 13 else c["muted"],
                           font=("Consolas", self.f(8)))

    # ─────────────────────────────────────────────────────────── действия
    def current(self):
        if self.selected_id:
            for h in self.habits:
                if h["id"] == self.selected_id:
                    return h
        sel = self.tree.selection()
        if sel:
            for h in self.habits:
                if h["id"] == sel[0]:
                    return h
        return None

    def selected_many(self):
        ids = set(self.tree.selection())
        return [h for h in self.habits if h["id"] in ids]

    def on_select(self, _=None):
        sel = self.tree.selection()
        if sel:
            self.selected_id = sel[0]
            self.render_card()
            self.nb.select(self.tab_card)

    def open_presets(self):
        dlg = PresetDialog(self)
        self.wait_window(dlg)
        self.bind_all("<MouseWheel>", self._wheel)
        if not dlg.result:
            return
        added = 0
        for name, cat, target, note, phrase in dlg.result:
            h = normalize({"name": name, "category": cat, "target": target,
                           "note": note, "phrase": phrase, "days": []})
            h["color"] = self.cat_color(cat)
            self.habits.append(h)
            added += 1
        self.logger.info(f"Добавлено новогодних привычек: {added}")
        self.save()
        self.refresh_categories()
        self.render()
        self.next_phrase(force="Гирлянда зажигается по одному огоньку. Так и привычки.")
        self.status.set(f"Добавлено привычек: {added} — настройте их под себя")

    def add_habit(self):
        dlg = HabitDialog(self)
        self.wait_window(dlg)
        if not dlg.result:
            return
        r = dlg.result
        h = normalize({"name": r["name"], "category": r["category"], "target": r["target"],
                       "note": r["note"], "phrase": r["phrase"], "color": r["color"],
                       "days": []})
        if r["done_today"]:
            h["days"].append(iso(today()))
        self.habits.insert(0, h)
        self.selected_id = h["id"]
        self.logger.info(f"Добавлена привычка «{h['name']}» ({h['category']})")
        self.save()
        self.refresh_categories()
        self.render()
        if r["done_today"]:
            self.celebrate(self.habit_color(h))
            self.sound.done()
        self.next_phrase(force=h["phrase"] or None)
        self.status.set(f"Добавлено: {h['name']}")

    def edit_habit(self):
        h = self.current()
        if not h:
            self.status.set("Выберите привычку в таблице")
            return
        dlg = HabitDialog(self, h)
        self.wait_window(dlg)
        if not dlg.result:
            return
        r = dlg.result
        old = h["name"]
        h.update({"name": r["name"], "category": r["category"], "target": r["target"],
                  "note": r["note"], "phrase": r["phrase"], "color": r["color"]})
        if r["done_today"] and iso(today()) not in h["days"]:
            h["days"].append(iso(today()))
        if not r["done_today"] and iso(today()) in h["days"]:
            h["days"].remove(iso(today()))
        h["days"] = sorted(set(h["days"]))
        self.logger.info(f"Привычка «{old}» изменена")
        self.save()
        self.refresh_categories()
        self.render()

    def toggle_today(self):
        items = self.selected_many() or ([self.current()] if self.current() else [])
        if not items:
            self.status.set("Сначала выберите привычку")
            return
        marked, phrase = 0, None
        for h in items:
            if iso(today()) in h["days"]:
                h["days"].remove(iso(today()))
                self.logger.warning(f"Снята отметка «{h['name']}»")
            else:
                h["days"].append(iso(today()))
                marked += 1
                phrase = h["phrase"] or phrase
                self.logger.info(f"Отмечена «{h['name']}» — серия {streak_of(h['days'])} дн")
            h["days"] = sorted(set(h["days"]))
        self.save()
        self.render()
        if marked:
            self.celebrate(self.habit_color(items[0]))
            self.sound.done()
            self.next_phrase(force=phrase)
            if self.habits and all(iso(today()) in h["days"] for h in self.habits):
                self.sound.bells()
                self.next_phrase(force="Звезда на ёлке зажглась. Ты закрыла весь день.")
                self.status.set("Все привычки на сегодня закрыты — звезда горит! ✨")
            else:
                self.status.set("❝ " + self.current_phrase)

    def toggle_day(self, d):
        h = self.current()
        if not h:
            return
        key = iso(d)
        if key in h["days"]:
            h["days"].remove(key)
            self.logger.debug(f"{h['name']}: снята отметка {d.day} {MONTHS_RU[d.month - 1]}")
        else:
            h["days"].append(key)
            self.logger.info(f"{h['name']}: отметка {d.day} {MONTHS_RU[d.month - 1]}")
            if d == today():
                self.celebrate(self.habit_color(h))
                self.sound.done()
                self.next_phrase(force=h["phrase"] or None)
        h["days"] = sorted(set(h["days"]))
        self.save()
        self.render()

    def clear_days(self):
        h = self.current()
        if not h:
            return
        if not messagebox.askyesno("Очистить отметки",
                                   f"Удалить все отметки привычки «{h['name']}»?"):
            return
        self.undo_stack = [(self.habits.index(h), json.loads(json.dumps(h)))]
        h["days"] = []
        self.logger.warning(f"Очищены отметки «{h['name']}»")
        self.save()
        self.render()
        self.status.set("Отметки очищены — Ctrl+Z вернёт прежние")

    def delete_habits(self):
        items = self.selected_many() or ([self.current()] if self.current() else [])
        if not items:
            return
        names = ", ".join(h["name"] for h in items[:3])
        more = f" и ещё {len(items) - 3}" if len(items) > 3 else ""
        if not messagebox.askyesno("Удалить", f"Удалить: {names}{more}?"):
            return
        self.undo_stack = []
        for h in items:
            self.undo_stack.append((self.habits.index(h), json.loads(json.dumps(h))))
            self.habits.remove(h)
        self.selected_id = None
        self.logger.warning(f"Удалено привычек: {len(items)}")
        self.sound.remove()
        self.save()
        self.refresh_categories()
        self.render()
        self.status.set(f"Удалено: {len(items)} · «↺ Вернуть» или Ctrl+Z")

    def undo_delete(self):
        if not self.undo_stack:
            self.status.set("Нечего возвращать")
            return
        for idx, h in sorted(self.undo_stack, key=lambda p: p[0]):
            self.habits.insert(min(idx, len(self.habits)), h)
        count = len(self.undo_stack)
        self.undo_stack = []
        self.logger.info(f"Восстановлено привычек: {count}")
        self.sound.undo()
        self.save()
        self.refresh_categories()
        self.render()
        self.next_phrase(force="Вернуться — тоже часть пути. Продолжаем.")
        self.status.set(f"Возвращено: {count}")

    def roll_day(self):
        if not self.habits:
            return
        if not messagebox.askyesno("Новый день",
                                   "Снять сегодняшние отметки и начать новый день?\n"
                                   "История и серии сохранятся."):
            return
        removed = 0
        for h in self.habits:
            if iso(today()) in h["days"]:
                h["days"].remove(iso(today()))
                removed += 1
        self.logger.info(f"Новый день: снято отметок {removed}")
        self.save()
        self.render()
        self.next_phrase(force="Новый день — чистый снег. Оставь на нём первый след.")

    def refresh_categories(self):
        values = ["все"] + self.categories()
        self.cb_cat.configure(values=values)
        if self.cb_cat.get() not in values:
            self.cb_cat.set("все")
            self.filters["cat"] = "все"

    # ─────────────────────────────────────────────────────────── виды
    def save_view(self):
        dlg = tk.Toplevel(self)
        dlg.configure(bg=self.c["panel"])
        dlg.title("Сохранить вид")
        dlg.resizable(False, False)
        dlg.transient(self)
        dlg.grab_set()
        tk.Label(dlg, text="Название вида", bg=self.c["panel"], fg=self.c["text"],
                 font=("Segoe UI", self.f(12), "bold")).pack(padx=20, pady=(18, 4))
        tk.Label(dlg, text="Сохранятся поиск, категория, статус и сортировка",
                 bg=self.c["panel"], fg=self.c["muted"],
                 font=("Segoe UI", self.f(9))).pack(padx=20)
        e = tk.Entry(dlg, width=28, bg=self.c["field"], fg=self.c["text"], relief="flat",
                     insertbackground=self.c["gold"], font=("Segoe UI", self.f(11)),
                     highlightthickness=1, highlightbackground=self.c["line"])
        e.pack(padx=20, pady=12, ipady=5)
        e.insert(0, f"Вид {len(self.views) + 1}")
        e.focus_set()
        bar = tk.Frame(dlg, bg=self.c["panel"])
        bar.pack(padx=20, pady=(0, 18))

        def ok():
            name = e.get().strip() or f"Вид {len(self.views) + 1}"
            self.views.append({"name": name[:24], **self.filters})
            self.logger.info(f"Сохранён вид «{name}»")
            self.save()
            self.render_views()
            dlg.destroy()
        self.button(bar, "Отмена", dlg.destroy).pack(side="right")
        self.button(bar, "Сохранить", ok, primary=True).pack(side="right", padx=8)
        dlg.bind("<Return>", lambda ev: ok())
        dlg.bind("<Escape>", lambda ev: dlg.destroy())
        dlg.update_idletasks()
        dlg.geometry(f"+{self.winfo_rootx() + 380}+{self.winfo_rooty() + 260}")

    def apply_view(self, v):
        self.filters = {k: v.get(k, self.filters[k]) for k in ("q", "cat", "state", "sort")}
        self.e_q.delete(0, "end")
        self.e_q.insert(0, self.filters["q"])
        self.cb_cat.set(self.filters["cat"])
        self.cb_state.set(self.filters["state"])
        self.cb_sort.set(self.filters["sort"])
        self.logger.debug(f"Применён вид «{v['name']}»")
        self.render()
        self.save()

    def drop_view(self, v):
        self.views.remove(v)
        self.logger.warning(f"Удалён вид «{v['name']}»")
        self.save()
        self.render_views()

    # ─────────────────────────────────────────────────────────── порядок
    def drag_start(self, event):
        self._drag_iid = (self.tree.identify_row(event.y) or None) \
            if self.filters["sort"] == "свой порядок" else None

    def drag_move(self, event):
        if not self._drag_iid:
            return
        target = self.tree.identify_row(event.y)
        if target and target != self._drag_iid:
            self.tree.move(self._drag_iid, "", self.tree.index(target))

    def drag_end(self, _):
        if not self._drag_iid:
            return
        order = list(self.tree.get_children())
        self._drag_iid = None
        if not order:
            return
        ids = set(order)
        positions = [i for i, h in enumerate(self.habits) if h["id"] in ids]
        by_id = {h["id"]: h for h in self.habits}
        for pos, hid in zip(positions, order):
            self.habits[pos] = by_id[hid]
        self.logger.debug("Порядок привычек изменён перетаскиванием")
        self.save()
        self.render()

    # ─────────────────────────────────────────────────────────── оформление
    def apply_live(self, key):
        if key == "snow":
            self.set_snow_count(self.prefs["snow"])
        if key == "scale":
            self.rebuild()
            return
        self.save()

    def set_pref(self, key, value):
        self.prefs[key] = value
        if key == "sound":
            self.sound.enabled = bool(value) and winsound is not None
            try:
                self.sound_btn.configure(text="🔔 Звук вкл" if value else "🔕 Звук выкл")
                self.v_sound.set(bool(value))
            except (tk.TclError, AttributeError):
                pass
            if value:
                self.sound.done()
        self.save()
        if key in ("theme", "glow", "garland"):
            self.rebuild()

    def toggle_sound(self):
        self.set_pref("sound", not self.prefs["sound"])
        self.logger.info(f"Звук {'включён' if self.prefs['sound'] else 'выключен'}")

    def randomize(self):
        self.prefs["theme"] = random.choice(list(THEMES))
        self.prefs["snow"] = random.randrange(40, 200, 5)
        self.prefs["speed"] = round(random.uniform(.4, 2.2), 1)
        self.prefs["wind"] = round(random.uniform(-1.4, 1.4), 1)
        self.prefs["flake"] = round(random.uniform(1.4, 4.2), 1)
        self.prefs["blink"] = round(random.uniform(.3, 2.4), 1)
        self.prefs["garland"] = True
        self.prefs["glow"] = random.choice([True, True, False])
        self.logger.info(f"Случайный наряд: {self.prefs['theme']}")
        self.save()
        self.rebuild()
        self.next_phrase()

    def reset_decor(self):
        self.prefs.update({"theme": "Новогодняя ночь", "scale": 100, "snow": 90,
                           "speed": 1.0, "wind": .35, "flake": 2.6, "garland": True,
                           "blink": 1.0, "glow": True, "motion": True, "phrase_every": 18})
        self.logger.info("Оформление сброшено")
        self.save()
        self.rebuild()

    def rebuild(self):
        if self._loop:
            try:
                self.after_cancel(self._loop)
            except ValueError:
                pass
            self._loop = None
        self.sound.enabled = self.prefs["sound"] and winsound is not None
        self.build()

    def show_help(self):
        dlg = tk.Toplevel(self)
        dlg.configure(bg=self.c["panel"])
        dlg.title("Как пользоваться")
        dlg.geometry(f"{self.f(600)}x{self.f(520)}")
        dlg.transient(self)
        txt = ScrolledText(dlg, bg=self.c["field"], fg=self.c["text"], relief="flat",
                           font=("Segoe UI", self.f(10)), wrap="word", padx=18, pady=16)
        txt.pack(fill="both", expand=True, padx=16, pady=16)
        txt.insert("end",
                   "КУДА ВСТАВЛЕН КОД\n"
                   "Файл: new_year_habits.pyw в корне проекта (рядом с main.py).\n"
                   "Запуск: двойной клик по файлу или  python new_year_habits.pyw\n"
                   "В main.py и src/ вставлять ничего не нужно — это отдельное приложение.\n\n"
                   "КАК ЗАПОЛНЯТЬ СВОИ ПРИВЫЧКИ\n"
                   "1. «🎄 Новогодние привычки» — выберите готовые галочками.\n"
                   "2. «＋ Своя привычка» (Ctrl+N) — название, категория, цвет,\n"
                   "   цель дней в неделю, заметка и личная мотивационная фраза.\n"
                   "3. Двойной клик по строке — редактирование.\n"
                   "4. Пробел или «✓ Отметить сегодня» — отметить выполнение.\n"
                   "5. Вкладка «Карточка» — квадратики за 30 дней, нажмите любой.\n\n"
                   "МОТИВАЦИОННЫЕ ФРАЗЫ\n"
                   "• Меняются сами каждые N секунд (ползунок «СМЕНА ФРАЗЫ»).\n"
                   "• «🎲 Другая фраза» или Ctrl+M — выбрать вручную.\n"
                   "• «＋ Своя фраза» — добавить свою, она попадёт в ротацию.\n"
                   "• «🗑 Убрать» — удалить свою фразу. «📋 Копировать» — в буфер.\n"
                   "• При выполнении показывается личная фраза привычки.\n\n"
                   "ГОРЯЧИЕ КЛАВИШИ\n"
                   "Ctrl+N — своя привычка · Ctrl+P — новогодние · Ctrl+M — новая фраза\n"
                   "Пробел — отметить · Del — удалить · Ctrl+Z — вернуть · F5 — обновить\n\n"
                   "ДАННЫЕ\n"
                   "data/habits.json — привычки, фразы, виды и оформление.\n"
                   "data/app.log — журнал. «Экспорт JSON» — выгрузка в формате проекта.")
        txt.configure(state="disabled")
        self.button(dlg, "Закрыть", dlg.destroy, primary=True).pack(pady=(0, 16))

    # ─────────────────────────────────────────────────────────── файлы и лог
    def export_json(self):
        path = filedialog.asksaveasfilename(title="Экспорт привычек",
                                            defaultextension=".json",
                                            initialfile="output.json",
                                            filetypes=[("JSON", "*.json")])
        if not path:
            return
        payload = [{"name": h["name"], "category": h["category"],
                    "streak": streak_of(h["days"]),
                    "done_today": iso(today()) in h["days"],
                    "days_done": len(h["days"]), "days_total": 30,
                    "target_per_week": h["target"], "note": h["note"],
                    "phrase": h["phrase"], "days": h["days"]} for h in self.habits]
        try:
            Path(path).write_text(json.dumps(payload, ensure_ascii=False, indent=2),
                                  encoding="utf-8")
            self.logger.info(f"Экспорт: {len(payload)} привычек -> {path}")
            messagebox.showinfo("Экспорт", f"Сохранено записей: {len(payload)}")
        except OSError as exc:
            self.logger.error(f"Ошибка экспорта: {exc}")
            messagebox.showerror("Ошибка", str(exc))

    def import_json(self):
        path = filedialog.askopenfilename(title="Импорт привычек",
                                          filetypes=[("JSON", "*.json"), ("Все", "*.*")])
        if not path:
            return
        try:
            raw = json.loads(Path(path).read_text(encoding="utf-8"))
        except FileNotFoundError:
            self.logger.error("Файл не найден")
            messagebox.showerror("Ошибка", "Файл не найден")
            return
        except (ValueError, OSError) as exc:
            self.logger.error(f"Невалидные данные: {exc}")
            messagebox.showerror("Ошибка", f"Не удалось разобрать JSON:\n{exc}")
            return
        rows = raw.get("habits") if isinstance(raw, dict) else raw
        if not isinstance(rows, list) or not rows:
            self.logger.warning("Входные данные пусты")
            messagebox.showwarning("Пустой файл", "В файле нет привычек")
            return
        self.habits = [normalize(r) for r in rows if isinstance(r, dict)]
        self.selected_id = None
        self.logger.info(f"Импортировано привычек: {len(self.habits)}")
        self.save()
        self.refresh_categories()
        self.render()

    def toggle_verbose(self):
        verbose = bool(self.v_verbose.get())
        self.logger = setup_logging(LOGFILE, verbose=verbose)
        self.logger.addHandler(self.gui_log)
        self.logger.info(f"--verbose {'включён' if verbose else 'выключен'}")

    def clear_log(self):
        self.logbox.configure(state="normal")
        self.logbox.delete("1.0", "end")
        self.logbox.configure(state="disabled")
        self.logger.info("Панель журнала очищена")

    def _log_sink(self, level, message):
        def write():
            try:
                if not hasattr(self, "logbox"):
                    return
                self.logbox.configure(state="normal")
                self.logbox.insert("end", message + "\n", level)
                self.logbox.see("end")
                self.logbox.configure(state="disabled")
            except (tk.TclError, AttributeError):
                pass
        try:
            self.after(0, write)
        except RuntimeError:
            pass

    def on_close(self):
        self.save()
        self.logger.info("Приложение закрыто, данные сохранены")
        if self._loop:
            try:
                self.after_cancel(self._loop)
            except ValueError:
                pass
        self.destroy()


def main() -> None:
    """Точка входа новогоднего трекера привычек."""
    app = NewYearHabits()
    app.mainloop()


if __name__ == "__main__":
    main()
