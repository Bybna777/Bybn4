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



def generate_text(words):
    return " ".join(random.choice(words) for _ in range(80))


class TypingTest:

    def __init__(self, root):

        self.root = root
        self.root.title("Bybn4")
        self.root.geometry("1000x750")
        self.root.configure(bg="#0f0f0f")

        self.start_time = None
        self.time_left = 60
        self.text = ""

        # ===== TOP PANEL =====
        top = tk.Frame(root, bg="#0f0f0f")
        top.pack(pady=10)

        self.language = tk.StringVar(value="English")
        self.time_mode = tk.IntVar(value=60)

        ttk.Label(top, text="Language:").grid(row=0, column=0, padx=5)

        self.lang_menu = ttk.Combobox(
            top,
            textvariable=self.language,
            values=["English", "Русский"],
            state="readonly",
            width=12
        )
        self.lang_menu.grid(row=0, column=1, padx=5)

        ttk.Label(top, text="Time:").grid(row=0, column=2, padx=5)

        self.time_menu = ttk.Combobox(
            top,
            textvariable=self.time_mode,
            values=[15, 30, 60, 120],
            state="readonly",
            width=5
        )
        self.time_menu.grid(row=0, column=3, padx=5)

        self.start_btn = tk.Button(
            top,
            text="Start",
            command=self.start_test,
            bg="#1a1a1a",
            fg="white",
            font=("JetBrains Mono", 12)
        )
        self.start_btn.grid(row=0, column=4, padx=10)

        # ===== TEXT =====
        self.text_label = tk.Label(
            root,
            text="Press Start",
            wraplength=900,
            font=("JetBrains Mono", 18),
            fg="#888",
            bg="#0f0f0f"
        )
        self.text_label.pack(pady=20)

        # ===== ENTRY =====
        self.entry = tk.Entry(
            root,
            font=("JetBrains Mono", 16),
            width=70,
            bg="#1a1a1a",
            fg="white",
            insertbackground="white",
            state="disabled"
        )
        self.entry.pack(pady=10)
        self.entry.bind("<KeyRelease>", self.update_stats)

        # ===== STATS =====
        self.stats = tk.Label(
            root,
            text="WPM: 0 | Accuracy: 100% | Time: 60",
            font=("JetBrains Mono", 14),
            fg="#ccc",
            bg="#0f0f0f"
        )
        self.stats.pack(pady=10)

        # ===== SPACER (опускаем таблицу ниже) =====
        tk.Label(root, text="", bg="#0f0f0f").pack(pady=15)

        # ===== TABLE =====
        columns = ("date", "language", "time", "wpm", "accuracy")

        self.table = ttk.Treeview(root, columns=columns, show="headings", height=12)

        self.table.heading("date", text="Date")
        self.table.heading("language", text="Language")
        self.table.heading("time", text="Time")
        self.table.heading("wpm", text="WPM")
        self.table.heading("accuracy", text="Accuracy")

        self.table.pack(pady=20)

        self.load_results()

    # ===== START =====

    def start_test(self):

        if self.language.get() == "English":
            words = english_words
        else:
            words = russian_words

        self.text = generate_text(words)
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
        correct = 0

        for i in range(min(len(typed), len(self.text))):
            if typed[i] == self.text[i]:
                correct += 1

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
