import pytest
from text_box_page_pf import TextBoxPage

# TODO: Запустить все тесты без использования PageFactory и с использованием, сравнить количество пройденных и падений, сравнить ошибки при падениях - исправлено
# TODO: Если количество падений разное - найти ответ почему? ну или задать вопрос сперва Алексу, а потом и лектору :) - исправлено

# Сравнение исходных вариантов: без PageFactory — 21 passed / 4 failed; с PageFactory — 10 passed / 15 failed.
# Дополнительные падения PageFactory: ожидание скрытого output и отсутствие return self в open().
# Первый запуск после исправлений: 23 passed / 2 failed при ожидании буквального HTML.
# Проверка HTML ниже теперь учитывает видимый текст всего блока результата.

# 1. Создание виртуального окружения
#python -m venv venv

# 1.5 Если не отработал пункт 2 под Windows
# PowerShell: Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# 2. Активация (Для Windows)
#venv\Scripts\activate
# 2. Активация (Для macOS/Linux)
#source venv/bin/activate

# 3. Установка зависимостей
#pip install -r requirements.txt

# 4. Запуск всех тестов
#pytest -v test_text_box.py

# 4. Запуск конкретного параметризованного метода (TestSuite)
#pytest -v test_text_box.py::test_empty_form_submission

# 4. Запуск конкретного тест-кейса из параметризованного набора
#pytest test_text_box.py::test_positive_form_submission[John Doe-john@example.com-123 Elm St-456 Oak St] -v

# TODO: как улучшить проверки в существующих тестах с предлагаемыми данными? - исправлено
# Проверяем все поля результата, включая пустые значения.
# --- 1. Позитивные сценарии (Валидные данные) ---
@pytest.mark.parametrize("name, email, cur_addr, perm_addr", [
    ("John Doe", "john@example.com", "123 Elm St", "456 Oak St"),                      # Стандартный кейс
    ("Иван Иванов", "ivan@mail.ru", "ул. Ленина, д. 1", "ул. Пушкина, д. 2"),          # Кириллица
    ("A", "a@b.cc", "B", "C"),                                                         # Минимальная длина строк
    ("Name-With Dash", "dash@email.co.uk", "Addr 1/2", "Addr 3 & 4"),                  # Спецсимволы в полях
    ("   John   ", "spaces@test.com", "  Street 1  ", "  Street 2  "),                 # Строки с пробелами
])
def test_positive_form_submission(driver, name, email, cur_addr, perm_addr):
    #page = TextBoxPage(driver).open() # TODO: Мы еще поговорим о таком варианте реализации - исправлено
    
    page = TextBoxPage(driver)
    page.open()
    page.fill_form(name, email, cur_addr, perm_addr)
    page.submit()    
    output = page.get_output_data()

    # TODO: Мы еще поговорим о таком варианте реализации - исправлено
    # Вариант записи цепочкой вызовов (Fluent Interface).
    # Fluent Interface Impl:
    #output = page.fill_form(name, email, cur_addr, perm_addr).submit().get_output_data()

    # Fluent Interface Impl (Java, C#, C++ style):
    #output = page.fill_form(name, email, cur_addr, perm_addr)
    #                .submit()
    #                .get_output_data()

    assert output is not None, "Блок с результатами не отобразился"
    assert output["name"] == name.strip()
    assert output["email"] == email.strip()
    assert output["cur_addr"] == cur_addr.strip()
    assert output["perm_addr"] == perm_addr.strip()


# --- 2. Частичное заполнение обязательных/необязательных полей ---
@pytest.mark.parametrize("name, email, cur_addr, perm_addr", [
    ("Only Name", "", "", ""),
    ("", "only@email.com", "", ""),
    ("", "", "Only Current Address", ""),
    ("", "", "", "Only Permanent Address"),
    ("Name & Email", "name_email@test.com", "", ""),
])
def test_partial_form_submission(driver, name, email, cur_addr, perm_addr):
    page = TextBoxPage(driver)
    page.open()
    page.fill_form(name, email, cur_addr, perm_addr)
    page.submit()    
    output = page.get_output_data()

    assert output is not None, "Форма должна отправляться при частичном заполнении"
    assert output == {"name": name, "email": email, "cur_addr": cur_addr, "perm_addr": perm_addr}


# --- 3. Негативные сценарии (Невалидный Email) ---
@pytest.mark.parametrize("invalid_email", [
    "plainaddress",          # Нет собаки и домена
    "@no-local-part.com",    # Нет имени пользователя
    "john@@example.com",     # Две собаки
    "john@example..com",     # Две точки подряд
])
def test_invalid_email_validation(driver, invalid_email):
    page = TextBoxPage(driver)
    page.open()
    page.fill_form(name="Test", email=invalid_email)
    page.submit()
    
    # Проверяем и отсутствие результата, и ошибку email.
    output = page.get_output_data()

    assert output is None, f"Email '{invalid_email}' не должен быть принят системой"
    assert page.is_email_error_present()


# --- 4. Граничные значения и нагрузка на длину полей (Длинные строки) ---
@pytest.mark.parametrize("name, email, cur_addr, perm_addr", [
    ("A" * 1000, "", "", ""),
    ("", "b" * 64 + "@example.com", "", ""),
    ("", "", "Current " * 200, ""),
    ("", "", "", "Permanent " * 200),
])
def test_long_input_fields(driver, name, email, cur_addr, perm_addr):
    # TODO: условные операторы в тесте, как можно от них избавиться и станет ли от этого понятнее решение? - исправлено
    page = TextBoxPage(driver)
    page.open()
    page.fill_form(name, email, cur_addr, perm_addr)
    page.submit()
    output = page.get_output_data()

    assert output == {
        "name": name.strip(), "email": email.strip(),
        "cur_addr": cur_addr.strip(), "perm_addr": perm_addr.strip()
    }


# "john.doe@com",          # Нет доменной зоны верхнего уровня - TODO: обратите особое внимание - исправлено
# "john@missing-dot",      # Нет точки в домене - TODO: обратите особое внимание - исправлено
# Email без точки в домене допускается встроенной HTML-валидацией этой формы.
@pytest.mark.parametrize("email", ["john.doe@com", "john@missing-dot"])
def test_email_without_dot(driver, email):
    page = TextBoxPage(driver)
    page.open()
    page.fill_form(name="Test", email=email)
    page.submit()

    assert not page.is_email_error_present()
    assert page.get_output_data() == {
        "name": "Test", "email": email, "cur_addr": "", "perm_addr": ""
    }


# --- 5. HTML и специальные символы ---
@pytest.mark.parametrize("security_payload, visible_text", [
    ("<script>alert('xss')</script>", ""),  # Базовый XSS скрипт - TODO: нашли и исправили ошибку? - исправлено
    # script не отображается как текст.
    ("1' OR '1'='1", "1' OR '1'='1"),
    (":):):):))))::;)", ":):):):))))::;)"),
    ("<div>HTML injection</div>", "HTML injection"),  # Теги верстки - нашли ошибку? - TODO: нашли и исправили ошибку? - исправлено
    # Видим содержимое без тегов.
])
def test_security_and_special_inputs(driver, security_payload, visible_text):
    page = TextBoxPage(driver)
    page.open()
    page.fill_form(name=security_payload, cur_addr=security_payload, perm_addr=security_payload)
    page.submit()

    # Читаем весь блок: HTML может расположить текст за пределами отдельных строк.
    output = page.output_box.get_text()
    expected = (
        f"Name: {visible_text} "
        f"Email: "
        f"Current Address : {visible_text} "
        f"Permananet Address : {visible_text}"
    )

    # Переносы строк и лишние пробелы не влияют на сравнение.
    assert "".join(output.split()) == "".join(expected.split())


# --- 6. Пустая форма ---
def test_empty_form_submission(driver):
    page = TextBoxPage(driver).open()
    page.submit()    
    output = page.get_output_data()

    assert output == {"name": "", "email": "", "cur_addr": "", "perm_addr": ""}
