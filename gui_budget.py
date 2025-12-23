import tkinter as tk
from tkinter import ttk, messagebox
import csv
import os

DATA_FILE = "projects.csv"


# Инициализация CSV
def init_file():
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, mode="w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(["Название проекта", "Расходы", "Доход", "Прибыль", "Рентабельность (%)"])


# Добавление проекта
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

    with open(DATA_FILE, mode="a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow([name, total_expenses, price, profit, round(profitability, 2)])

    messagebox.showinfo("Успех", f"Проект '{name}' добавлен!\nПрибыль: {profit:.2f} руб.\nРентабельность: {profitability:.2f}%")

    entry_name.delete(0, tk.END)
    entry_materials.delete(0, tk.END)
    entry_labor.delete(0, tk.END)
    entry_other.delete(0, tk.END)
    entry_price.delete(0, tk.END)

    refresh_table()


# Обновление таблицы
def refresh_table():
    for row in tree.get_children():
        tree.delete(row)

    if not os.path.exists(DATA_FILE):
        return

    with open(DATA_FILE, mode="r", encoding="utf-8") as file:
        reader = csv.reader(file)
        next(reader)
        for row in reader:
            tree.insert("", tk.END, values=row)

    update_stats()


# Статистика
def update_stats():
    if not os.path.exists(DATA_FILE):
        return

    with open(DATA_FILE, mode="r", encoding="utf-8") as file:
        reader = csv.reader(file)
        next(reader)
        projects = list(reader)

    if not projects:
        label_stats.config(text="Нет данных для анализа.")
        return

    total_profit = sum(float(p[3]) for p in projects)
    avg_profitability = sum(float(p[4]) for p in projects) / len(projects)
    profitable = len([p for p in projects if float(p[3]) > 0])

    label_stats.config(
        text=f"Всего проектов: {len(projects)} | Общая прибыль: {total_profit:.2f} руб. | "
             f"Средняя рентабельность: {avg_profitability:.2f}% | Прибыльных: {profitable}"
    )


# Интерфейс
root = tk.Tk()
root.title("Design Budget Calculator — Школа дизайна НИУ ВШЭ")
root.geometry("820x600")
root.resizable(False, False)
root.configure(bg="#f4f4f4")

init_file()

# Ввод данных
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

btn_add = tk.Button(frame_inputs, text="Добавить проект", command=add_project, bg="#3c91e6", fg="white", padx=10, pady=5)
btn_add.grid(row=5, column=0, columnspan=2, pady=10)

# Таблица проектов
frame_table = tk.LabelFrame(root, text="Список проектов", padx=10, pady=10, bg="#f4f4f4")
frame_table.pack(padx=10, pady=10, fill="both", expand=True)

columns = ("Название проекта", "Расходы", "Доход", "Прибыль", "Рентабельность (%)")
tree = ttk.Treeview(frame_table, columns=columns, show="headings", height=10)
for col in columns:
    tree.heading(col, text=col)
    tree.column(col, anchor="center")
tree.pack(fill="both", expand=True)

# Статистика
label_stats = tk.Label(root, text="", bg="#f4f4f4", font=("Arial", 10, "bold"))
label_stats.pack(pady=10)

refresh_table()

root.mainloop()
