import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import os

DB_FILE = "projects.db"


# ---------- БАЗА ДАННЫХ ----------
def init_db():
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            expenses REAL NOT NULL,
            income REAL NOT NULL,
            profit REAL NOT NULL,
            profitability REAL NOT NULL
        )
    """)

    conn.commit()
    conn.close()


def add_project_to_db(name, expenses, income, profit, profitability):
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO projects (name, expenses, income, profit, profitability)
        VALUES (?, ?, ?, ?, ?)
    """, (name, expenses, income, profit, profitability))

    conn.commit()
    conn.close()


def load_projects_from_db():
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()

    cur.execute("SELECT name, expenses, income, profit, profitability FROM projects")
    rows = cur.fetchall()

    conn.close()
    return rows


# ---------- ЛОГИКА ----------
def add_project():
    name = entry_name.get().strip()
    try:
        materials = float(entry_materials.get())
        labor = float(entry_labor.get())
        other = float(entry_other.get())
        price = float(entry_price.get())
    except ValueError:
        messagebox.showerror("Ошибка", "Введите корректные числовые значения!")
        return

    if not name:
        messagebox.showwarning("Внимание", "Введите название проекта.")
        return

    total_expenses = materials + labor + other
    profit = price - total_expenses
    profitability = (profit / total_expenses) * 100 if total_expenses > 0 else 0

    add_project_to_db(name, total_expenses, price, profit, round(profitability, 2))

    messagebox.showinfo(
        "Успех",
        f"Проект '{name}' добавлен!\nПрибыль: {profit:.2f} руб.\nРентабельность: {profitability:.2f}%"
    )

    entry_name.delete(0, tk.END)
    entry_materials.delete(0, tk.END)
    entry_labor.delete(0, tk.END)
    entry_other.delete(0, tk.END)
    entry_price.delete(0, tk.END)

    refresh_table()


def refresh_table():
    for row in tree.get_children():
        tree.delete(row)

    rows = load_projects_from_db()
    for row in rows:
        tree.insert("", tk.END, values=row)

    update_stats()


def update_stats():
    rows = load_projects_from_db()

    if not rows:
        label_stats.config(text="Нет данных для анализа.")
        return

    total_profit = sum(r[3] for r in rows)
    avg_profitability = sum(r[4] for r in rows) / len(rows)
    profitable = len([r for r in rows if r[3] > 0])

    label_stats.config(
        text=f"Всего проектов: {len(rows)} | Общая прибыль: {total_profit:.2f} руб. | "
             f"Средняя рентабельность: {avg_profitability:.2f}% | Прибыльных: {profitable}"
    )


# ---------- ИНТЕРФЕЙС ----------
root = tk.Tk()
root.title("Design Budget Calculator — SQLite версия")
root.geometry("820x600")
root.resizable(False, False)
root.configure(bg="#f4f4f4")

init_db()

# --- Форма ввода ---
frame_inputs = tk.LabelFrame(root, text="Добавление проекта", padx=10, pady=10, bg="#f4f4f4")
frame_inputs.pack(padx=10, pady=10, fill="x")

tk.Label(frame_inputs, text="Название проекта:", bg="#f4f4f4").grid(row=0, column=0, sticky="w")
entry_name = tk.Entry(frame_inputs, width=40)
entry_name.grid(row=0, column=1, padx=5, pady=5)

tk.Label(frame_inputs, text="Материалы (руб):", bg="#f4f4f4").grid(row=1, column=0, sticky="w")
entry_materials = tk.Entry(frame_inputs)
entry_materials.grid(row=1, column=1, padx=5, pady=5)

tk.Label(frame_inputs, text="Труд дизайнеров (руб):", bg="#f4f4f4").grid(row=2, column=0, sticky="w")
entry_labor = tk.Entry(frame_inputs)
entry_labor.grid(row=2, column=1, padx=5, pady=5)

tk.Label(frame_inputs, text="Прочие расходы (руб):", bg="#f4f4f4").grid(row=3, column=0, sticky="w")
entry_other = tk.Entry(frame_inputs)
entry_other.grid(row=3, column=1, padx=5, pady=5)

tk.Label(frame_inputs, text="Цена для клиента (руб):", bg="#f4f4f4").grid(row=4, column=0, sticky="w")
entry_price = tk.Entry(frame_inputs)
entry_price.grid(row=4, column=1, padx=5, pady=5)

btn_add = tk.Button(frame_inputs, text="Добавить проект", command=add_project,
                    bg="#3c91e6", fg="white", padx=10, pady=5)
btn_add.grid(row=5, column=0, columnspan=2, pady=10)

# --- Таблица ---
frame_table = tk.LabelFrame(root, text="Список проектов", padx=10, pady=10, bg="#f4f4f4")
frame_table.pack(padx=10, pady=10, fill="both", expand=True)

columns = ("Название проекта", "Расходы", "Доход", "Прибыль", "Рентабельность (%)")
tree = ttk.Treeview(frame_table, columns=columns, show="headings", height=10)

for col in columns:
    tree.heading(col, text=col)
    tree.column(col, anchor="center")

tree.pack(fill="both", expand=True)

# --- Статистика ---
label_stats = tk.Label(root, text="", bg="#f4f4f4", font=("Arial", 10, "bold"))
label_stats.pack(pady=10)

refresh_table()

root.mainloop()
