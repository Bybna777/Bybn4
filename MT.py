import tkinter as tk
from tkinter import ttk
import random
import time
import sqlite3
from datetime import datetime

# ===== DATABASE =====

conn = sqlite3.connect("results.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS results (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT,
    language TEXT,
    time_mode INTEGER,
    wpm INTEGER,
    accuracy INTEGER
)
""")

conn.commit()

# ===== WORDS =====

def load_words(filename):
    with open(filename, "r", encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]

english_words = load_words("english_words.txt")
russian_words = load_words("russian_words.txt")


def filter_words_by_difficulty(words, level):
    if level == 1:
        return [w for w in words if 1 <= len(w) <= 4]
    elif level == 2:
        return [w for w in words if 5 <= len(w) <= 7]
    else:
        return [w for w in words if len(w) >= 8]


def generate_text(words):
    return " ".join(random.choice(words) for _ in range(80))


class TypingTest:

    def __init__(self, root):

        self.root = root
        self.root.title("Bybn4")
        self.root.geometry("1000x750")

        self.theme = "dark"
        self.bg_value = 15
        self.style = ttk.Style()

        self.start_time = None
        self.time_left = 60
        self.text = ""

        # ===== TOP PANEL =====
        top = tk.Frame(root)
        top.pack(pady=10)

        # 🎚 SMALL SLIDER (top-left)
        self.slider = tk.Scale(
            top,
            from_=0,
            to=80,
            orient="horizontal",
            command=self.change_bg,
            length=120,
            width=8,
            sliderlength=15,
            showvalue=0
        )
        self.slider.set(self.bg_value)
        self.slider.grid(row=0, column=0, padx=5)

        self.language = tk.StringVar(value="English")
        self.time_mode = tk.IntVar(value=60)
        self.difficulty = tk.IntVar(value=1)

        ttk.Label(top, text="Language:").grid(row=0, column=1, padx=5)
        self.lang_menu = ttk.Combobox(
            top, textvariable=self.language,
            values=["English", "Русский"],
            state="readonly", width=12
        )
        self.lang_menu.grid(row=0, column=2, padx=5)

        ttk.Label(top, text="Time:").grid(row=0, column=3, padx=5)
        self.time_menu = ttk.Combobox(
            top, textvariable=self.time_mode,
            values=[15, 30, 60, 120],
            state="readonly", width=5
        )
        self.time_menu.grid(row=0, column=4, padx=5)

        ttk.Label(top, text="Difficulty:").grid(row=0, column=5, padx=5)
        self.diff_menu = ttk.Combobox(
            top, textvariable=self.difficulty,
            values=[1, 2, 3],
            state="readonly", width=3
        )
        self.diff_menu.grid(row=0, column=6, padx=5)

        self.start_btn = tk.Button(
            top, text="Start",
            command=self.start_test,
            font=("JetBrains Mono", 12)
        )
        self.start_btn.grid(row=0, column=7, padx=10)

        self.theme_btn = tk.Button(
            top, text="Toggle Theme",
            command=self.toggle_theme
        )
        self.theme_btn.grid(row=0, column=8, padx=10)

        # ===== TEXT =====
        self.text_label = tk.Label(
            root, text="Press Start",
            wraplength=900,
            font=("JetBrains Mono", 18)
        )
        self.text_label.pack(pady=20)

        # ===== ENTRY =====
        self.entry = tk.Entry(
            root,
            font=("JetBrains Mono", 16),
            width=70,
            state="disabled"
        )
        self.entry.pack(pady=10)
        self.entry.bind("<KeyRelease>", self.update_stats)

        # ===== STATS =====
        self.stats = tk.Label(
            root,
            text="WPM: 0 | Accuracy: 100% | Time: 60",
            font=("JetBrains Mono", 14)
        )
        self.stats.pack(pady=10)

        tk.Label(root, text="").pack(pady=15)

        # ===== TABLE =====
        columns = ("date", "language", "time", "wpm", "accuracy")
        self.table = ttk.Treeview(root, columns=columns,
                                  show="headings", height=12)

        for col in columns:
            self.table.heading(col, text=col.capitalize())

        self.table.pack(pady=20)

        self.load_results()
        self.apply_theme()

    # ===== THEME =====

    def toggle_theme(self):
        self.theme = "light" if self.theme == "dark" else "dark"
        self.apply_theme()

    def change_bg(self, value):
        self.bg_value = int(value)
        if self.theme == "dark":
            self.apply_theme()

    def apply_theme(self):

        if self.theme == "dark":
            gray = self.bg_value
            bg = f'#{gray:02x}{gray:02x}{gray:02x}'
            fg = "white"
            entry_bg = "#1a1a1a"
            self.slider.config(state="normal")
        else:
            bg = "white"
            fg = "black"
            entry_bg = "#f2f2f2"
            self.slider.config(state="disabled")

        self.root.configure(bg=bg)

        for widget in self.root.winfo_children():
            try:
                widget.configure(bg=bg, fg=fg)
            except:
                pass

        self.text_label.configure(bg=bg, fg=fg)
        self.stats.configure(bg=bg, fg=fg)
        self.entry.configure(bg=entry_bg, fg=fg, insertbackground=fg)

        # 💜 ФИОЛЕТОВАЯ БД
        self.style.configure(
            "Treeview",
            background="#6a0dad",
            foreground="white",
            fieldbackground="#6a0dad",
            rowheight=25
        )

        self.style.map(
            "Treeview",
            background=[("selected", "#8a2be2")]
        )

    # ===== START =====

    def start_test(self):

        words = english_words if self.language.get() == "English" else russian_words
        filtered_words = filter_words_by_difficulty(words, self.difficulty.get())

        if not filtered_words:
            self.text_label.config(text="Not enough words for this difficulty")
            return

        self.text = generate_text(filtered_words)
        self.text_label.config(text=self.text)

        self.entry.config(state="normal")
        self.entry.delete(0, tk.END)
        self.entry.focus()

        self.start_time = time.time()
        self.time_left = self.time_mode.get()
        self.update_timer()

    # ===== TIMER =====

    def update_timer(self):

        if self.time_left > 0:
            elapsed = int(time.time() - self.start_time)
            self.time_left = self.time_mode.get() - elapsed

            self.update_stats()
            self.root.after(1000, self.update_timer)
        else:
            self.entry.config(state="disabled")
            self.save_result()

    # ===== STATS =====

    def update_stats(self, event=None):

        typed = self.entry.get()
        correct = sum(
            1 for i in range(min(len(typed), len(self.text)))
            if typed[i] == self.text[i]
        )

        accuracy = int((correct / len(typed)) * 100) if typed else 100

        elapsed = max(time.time() - self.start_time, 1)
        wpm = int((correct / 5) / (elapsed / 60))

        self.stats.config(
            text=f"WPM: {wpm} | Accuracy: {accuracy}% | Time: {self.time_left}"
        )

        self.current_wpm = wpm
        self.current_accuracy = accuracy

    # ===== SAVE =====

    def save_result(self):

        date = datetime.now().strftime("%Y-%m-%d %H:%M")

        cursor.execute("""
        INSERT INTO results (date, language, time_mode, wpm, accuracy)
        VALUES (?, ?, ?, ?, ?)
        """, (
            date,
            self.language.get(),
            self.time_mode.get(),
            self.current_wpm,
            self.current_accuracy
        ))

        conn.commit()
        self.load_results()

    # ===== LOAD =====

    def load_results(self):

        for row in self.table.get_children():
            self.table.delete(row)

        cursor.execute("""
        SELECT date, language, time_mode, wpm, accuracy
        FROM results
        ORDER BY id DESC
        """)

        for row in cursor.fetchall():
            self.table.insert("", tk.END, values=row)


# ===== RUN =====

root = tk.Tk()
app = TypingTest(root)
root.mainloop()