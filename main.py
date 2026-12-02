import tkinter as tk
from tkinter import ttk


def main():
    window = tk.Tk()
    window.title("Электронная записная книжка")
    window.geometry("560x320")
    page = ttk.Frame(window, padding=24)
    page.pack(fill="both", expand=True)
    ttk.Label(page, text="Контакты", font=("Segoe UI", 18)).pack(anchor="w")
    ttk.Separator(page).pack(fill="x", pady=12)
    ttk.Label(page, text="Список контактов пуст.").pack(anchor="w")
    window.mainloop()


if __name__ == "__main__":
    main()
