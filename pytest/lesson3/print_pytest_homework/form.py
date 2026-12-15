"""Учебная форма без браузера: действия выводятся через print."""


def submit_form(name, email):
    print(f"Вводим имя: {name}")
    print(f"Вводим email: {email}")
    if not name.strip():
        raise ValueError("Введите имя")
    if "@" not in email or email.startswith("@"):
        raise ValueError("Некорректный email")
    print("Отправляем форму")
    return {"name": name.strip(), "email": email}
