from dataclasses import dataclass
import re


@dataclass(frozen=True)
class Contact:
    name: str
    phone: str
    email: str
    category: str

    @classmethod
    def from_fields(cls, name, phone, email, category):
        name, phone, email, category = (v.strip() for v in
                                         (name, phone, email, category))
        if not name:
            raise ValueError("Введите имя контакта.")
        if not phone and not email:
            raise ValueError("Введите телефон или электронную почту.")
        if phone and (not re.fullmatch(r"[+0-9() -]+", phone)
                      or not 5 <= sum(c.isdigit() for c in phone) <= 15):
            raise ValueError("Проверьте телефон (от 5 до 15 цифр).")
        if email and not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email):
            raise ValueError("Проверьте адрес электронной почты.")
        return cls(name, phone, email, category or "Без категории")
