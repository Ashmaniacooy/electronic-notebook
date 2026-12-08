import sqlite3
import sys
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from database import AddressBook
from contact import Contact
from editor import edit_contact
from export_csv import export_contacts
from search import select_contacts


class Notebook(ttk.Frame):
    def __init__(self, root, book, demo=False):
        super().__init__(root)
        self.book = book
        self.demo = demo
        self.pack(fill="both", expand=True)
        self.query = tk.StringVar()
        self.category = tk.StringVar()
        self.reverse = tk.BooleanVar()
        banner = tk.Frame(self, bg="#184b49", padx=22, pady=14)
        banner.pack(fill="x")
        title = "Демонстрационная книжка" if demo else "Моя записная книжка"
        tk.Label(banner, text=title, bg="#184b49", fg="white",
                 font=("Segoe UI", 19, "bold")).pack(side="left")
        ttk.Button(banner, text="+ Добавить контакт", command=self.add).pack(side="right")
        body = ttk.Frame(self, padding=14)
        body.pack(fill="both", expand=True)
        sidebar = tk.Frame(body, bg="#e8f1ee", padx=10, pady=12)
        sidebar.pack(side="left", fill="y", padx=(0, 14))
        tk.Label(sidebar, text="Категории", bg="#e8f1ee", fg="#184b49",
                 font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(0, 8))
        self.groups = tk.Listbox(sidebar, width=19, borderwidth=0,
                                 highlightthickness=0, activestyle="none",
                                 exportselection=False, bg="#e8f1ee",
                                 selectbackground="#276a63", selectforeground="white",
                                 font=("Segoe UI", 11))
        self.groups.pack(fill="both", expand=True)
        self.groups.bind("<<ListboxSelect>>", self.pick_category)
        content = ttk.Frame(body)
        content.pack(side="left", fill="both", expand=True)
        filters = ttk.Frame(content)
        filters.pack(fill="x")
        ttk.Label(filters, text="Поиск").pack(side="left")
        ttk.Entry(filters, textvariable=self.query).pack(
            side="left", fill="x", expand=True, padx=6)
        ttk.Checkbutton(filters, text="Я → А", variable=self.reverse,
                        command=self.refresh).pack(side="left")
        area = ttk.Frame(content)
        area.pack(fill="both", expand=True, pady=12)
        ttk.Style(root).configure("Contacts.Treeview", rowheight=32)
        self.table = ttk.Treeview(area, style="Contacts.Treeview", columns=("name", "phone", "email", "cat"),
                                  show="headings", selectmode="browse")
        for col, title in zip(self.table["columns"],
                              ("Имя", "Телефон", "Почта", "Категория")):
            self.table.heading(col, text=title)
            self.table.column(col, width=130, minwidth=65)
        scroll = ttk.Scrollbar(area, command=self.table.yview)
        scroll.pack(side="right", fill="y")
        self.table.configure(yscrollcommand=scroll.set)
        self.table.pack(fill="both", expand=True)
        self.table.tag_configure("stripe", background="#f0f6f4")
        self.empty = ttk.Frame(area, padding=14)
        self.empty_title = ttk.Label(self.empty, font=("Segoe UI", 14, "bold"))
        self.empty_title.pack()
        self.empty_action = ttk.Button(self.empty)
        self.empty_action.pack(pady=8)
        self.example = ttk.Button(self.empty, text="Открыть демопример", command=self.open_demo)
        actions = ttk.Frame(content)
        actions.pack(fill="x")
        for name, action in (("Изменить", self.edit),
                             ("Удалить", self.delete), ("Экспорт CSV", self.export)):
            ttk.Button(actions, text=name, command=action).pack(side="left", padx=3)
        self.status = ttk.Label(actions)
        self.status.pack(side="right")
        self.table.bind("<Double-1>", lambda event: self.edit())
        self.query.trace_add("write", lambda *_: self.refresh())
        self.refresh()

    def pick_category(self, event):
        selected = self.groups.curselection()
        if selected:
            category = ([""] + self.categories)[selected[0]]
            if self.category.get() != category:
                self.category.set(category)
                self.refresh()

    def clear_filters(self):
        self.category.set("")
        self.query.set("")

    def open_demo(self):
        window = tk.Toplevel(self)
        window.title("Демопример — изменения до закрытия окна")
        window.geometry("940x510")
        book = AddressBook(":memory:")
        for name, email, category in (
                ("Анна Миронова", "anna@example.org", "Учёба"),
                ("Илья Серов", "ilya@example.org", "Друзья"),
                ("Мария Белова", "maria@example.org", "Работа"),
                ("Павел Юдин", "pavel@example.org", "Учёба")):
            book.save(Contact.from_fields(name, "", email, category))
        Notebook(window, book, demo=True)
        window.bind("<Destroy>", lambda event: book.db.close()
                    if event.widget is window else None)

    def refresh(self):
        entries = self.book.entries()
        self.categories = sorted({c.category for _, c in entries}, key=str.casefold)
        if self.category.get() not in self.categories:
            self.category.set("")
        self.groups.delete(0, "end")
        self.groups.insert("end", "Все контакты", *self.categories)
        selected = ([""] + self.categories).index(self.category.get())
        self.groups.selection_set(selected)
        self.groups.see(selected)
        self.rows = select_contacts(entries, self.query.get(),
                                    self.category.get(), self.reverse.get())
        self.table.delete(*self.table.get_children())
        for index, (key, c) in enumerate(self.rows):
            self.table.insert("", "end", iid=str(key),
                              tags=("stripe",) if index % 2 else (),
                              values=(c.name, c.phone, c.email, c.category))
        if self.rows:
            self.empty.place_forget()
        else:
            self.empty.place(relx=.5, rely=.55, anchor="center")
            self.empty_title.configure(text="Контакты не найдены" if entries
                                       else "Добавьте первый контакт")
            self.empty_action.configure(text="Сбросить фильтры" if entries else "Создать контакт",
                                        command=self.clear_filters if entries else self.add)
            if not entries and not self.demo:
                self.example.pack()
            else:
                self.example.pack_forget()
        self.status.configure(text=f"Контактов: {len(self.rows)}")

    def add(self):
        edit_contact(self, self.book, self.refresh, self.categories)

    def selected(self):
        selection = self.table.selection()
        if selection:
            return int(selection[0])
        messagebox.showinfo("Контакты", "Выберите строку в таблице.", parent=self)

    def edit(self):
        key = self.selected()
        if key is not None:
            edit_contact(self, self.book, self.refresh, self.categories,
                         key, dict(self.rows)[key])

    def delete(self):
        key = self.selected()
        if key is not None and messagebox.askyesno(
                "Удаление", f"Удалить контакт «{dict(self.rows)[key].name}»?",
                parent=self):
            self.book.delete(key)
            self.refresh()

    def export(self):
        path = filedialog.asksaveasfilename(
            parent=self, defaultextension=".csv", filetypes=[("CSV", "*.csv")])
        if path:
            export_contacts(path, self.rows)
            self.status.configure(text=f"Экспортировано: {len(self.rows)}")


def main():
    root = tk.Tk()
    root.title("Электронная записная книжка")
    root.geometry("940x510")
    root.minsize(760, 410)

    def report_error(kind, error, traceback):
        messagebox.showerror("Ошибка", str(error), parent=root)

    root.report_callback_exception = report_error
    try:
        entry = sys.executable if getattr(sys, "frozen", False) else __file__
        book = AddressBook(Path(entry).with_name("contacts.sqlite3"))
    except sqlite3.Error as exc:
        report_error(type(exc), exc, None)
        root.destroy()
        return
    try:
        Notebook(root, book)
        root.mainloop()
    finally:
        book.db.close()


if __name__ == "__main__":
    main()
