import csv


def export_contacts(path, entries):
    with open(path, "w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.writer(stream, delimiter=";")
        writer.writerow(("Имя", "Телефон", "Почта", "Категория"))
        for _, item in entries:
            writer.writerow((item.name, item.phone, item.email, item.category))
