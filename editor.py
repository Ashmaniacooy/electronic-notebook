import tkinter as tk
from tkinter import messagebox, ttk
import sqlite3

from contact import Contact


def edit_contact(parent, book, refresh, categories, key=None, current=None):
    dialog = tk.Toplevel(parent)
    dialog.title("Новый контакт" if key is None else "Изменить контакт")
    dialog.transient(parent)
    form = ttk.Frame(dialog, padding=16)
    form.pack()
    current = current or Contact("", "", "", "")
    inputs = []
    for i, (label, value) in enumerate(zip(
            ("Имя", "Телефон", "Почта", "Категория"),
            (current.name, current.phone, current.email, current.category))):
        ttk.Label(form, text=label).grid(row=i, column=0, sticky="w", padx=5)
        entry = (ttk.Combobox(form, values=categories) if i == 3
                 else ttk.Entry(form))
        entry.configure(width=34)
        entry.insert(0, value)
        entry.grid(row=i, column=1, pady=4)
        inputs.append(entry)

    def save():
        try:
            book.save(Contact.from_fields(*(e.get() for e in inputs)), key)
        except (ValueError, sqlite3.Error) as exc:
            messagebox.showerror("Сохранение", str(exc), parent=dialog)
            return
        dialog.destroy()
        refresh()

    ttk.Button(form, text="Сохранить", command=save).grid(row=4, column=1)
    dialog.bind("<Return>", lambda event: save())
    dialog.bind("<Escape>", lambda event: dialog.destroy())
    dialog.grab_set()
    inputs[0].focus_set()
