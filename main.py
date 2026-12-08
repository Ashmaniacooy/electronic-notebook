import sqlite3
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk


def main(db_path=Path(__file__).with_name("contacts.sqlite3")):
    window = tk.Tk()
    window.title("Электронная записная книжка")
    window.geometry("560x320")
    page = ttk.Frame(window, padding=24)
    page.pack(fill="both", expand=True)
    ttk.Label(page, text="Контакты", font=("Segoe UI", 18)).pack(anchor="w")
    ttk.Separator(page).pack(fill="x", pady=12)
    form = ttk.Frame(page)
    form.pack(fill="x")
    form.columnconfigure((0, 1), weight=1)
    ttk.Label(form, text="Имя").grid(row=0, column=0, sticky="w")
    ttk.Label(form, text="Телефон").grid(row=0, column=1, sticky="w")
    name = ttk.Entry(form)
    phone = ttk.Entry(form)
    name.grid(row=1, column=0, sticky="ew", padx=(0, 8))
    phone.grid(row=1, column=1, sticky="ew", padx=(0, 8))
    status = ttk.Label(page, text="Список контактов пуст.")
    status.pack(anchor="w", pady=6)
    table = ttk.Treeview(page, columns=("name", "phone"), show="headings", height=5)
    for column, title in (("name", "Имя"), ("phone", "Телефон")):
        table.heading(column, text=title)
        table.column(column, width=160)
    table.pack(fill="both", expand=True)
    try:
        db = sqlite3.connect(db_path)
        db.execute("CREATE TABLE IF NOT EXISTS contacts (id INTEGER PRIMARY KEY, "
                   "name TEXT NOT NULL, phone TEXT NOT NULL)")
        for saved in db.execute("SELECT name, phone FROM contacts ORDER BY id"):
            table.insert("", "end", values=saved)
    except sqlite3.Error as error:
        messagebox.showerror("Не удалось открыть записную книжку", str(error), parent=window)
        window.destroy()
        return
    if table.get_children():
        status.configure(text=f"Контактов в списке: {len(table.get_children())}")

    def save():
        full_name, number = name.get().strip(), phone.get().strip()
        if not full_name or not number:
            status.configure(text="Заполните имя и телефон.")
            (name if not full_name else phone).focus_set()
            return
        try:
            with db:
                db.execute("INSERT INTO contacts(name, phone) VALUES (?, ?)", (full_name, number))
        except sqlite3.Error as error:
            messagebox.showerror("Не удалось сохранить контакт", str(error), parent=window)
            return
        row = table.insert("", "end", values=(full_name, number))
        table.see(row)
        status.configure(text=f"Контактов в списке: {len(table.get_children())}")
        name.delete(0, "end")
        phone.delete(0, "end")
        name.focus_set()

    ttk.Button(form, text="Сохранить", command=save).grid(row=1, column=2)
    phone.bind("<Return>", lambda event: save())
    name.focus_set()
    try:
        window.mainloop()
    finally:
        db.close()


if __name__ == "__main__":
    main()
