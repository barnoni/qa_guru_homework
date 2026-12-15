"""Запуск из этой папки: python3 -m pytest
Отчёт: allure serve allure-results
Выбор: python3 -m pytest -m smoke / -k invalid / -n 2
Вывод print: python3 -m pytest -s
Список тестов без запуска: python3 -m pytest --collect-only
"""
import json
import logging
import sys

import allure
import pytest

from form import submit_form

pytestmark = [
    allure.epic("Учебное приложение"),
    allure.feature("Форма без браузера"),
    allure.label("owner", "QA student"),
    allure.tag("print", "homework"),
    allure.link("https://docs.pytest.org/", name="Документация pytest"),
]


@allure.step("Отправить данные пользователя")
def send_user(user):
    return submit_form(**user)


@pytest.mark.smoke
@pytest.mark.usefixtures("empty_form")
@allure.story("Отправка формы")
@allure.title("Форма для пользователя {user}")
@allure.description("Проверяем, что после отправки получаем введённые данные.")
@allure.severity(allure.severity_level.CRITICAL)
def test_submit(user):
    allure.attach(json.dumps(user, ensure_ascii=False), name="Данные формы",
                  attachment_type=allure.attachment_type.JSON)
    result = send_user(user)
    with allure.step("Проверить результат"):
        assert result == user


@pytest.mark.regression
@pytest.mark.parametrize("user", ["A"], indirect=True)
@allure.title("Минимальное имя через indirect")
def test_minimal_name(user):
    assert send_user(user) == user


@pytest.mark.negative
@pytest.mark.parametrize("email", ["plainaddress", "@example.com"],
                         ids=["without-at", "without-name"])
@allure.title("Отклонение email: {email}")
def test_invalid_email(email):
    with allure.step("Проверить сообщение об ошибке"):
        with pytest.raises(ValueError, match="Некорректный email"):
            submit_form("Иван", email)


@pytest.mark.negative
@allure.title("Пустое имя отклоняется")
def test_empty_name():
    with pytest.raises(ValueError, match="Введите имя"):
        submit_form("   ", "student@example.com")


@pytest.mark.regression
@allure.title("Фабрика создаёт независимых пользователей")
def test_user_factory(make_user):
    first = make_user("Иван")
    second = make_user("Anna", "anna@example.com")
    assert send_user(first) == first
    assert send_user(second) == second
    assert first is not second


@pytest.mark.smoke
@allure.title("Имя из командной строки")
def test_custom_name(request):
    name = request.config.getoption("--student-name")
    allure.dynamic.title(f"Имя из командной строки: {name}")
    allure.dynamic.parameter("Имя", name)
    allure.dynamic.story("Настройки запуска")
    assert submit_form(name, "student@example.com")["name"] == name.strip()


@pytest.mark.regression
@allure.title("Результат сохраняется в файл")
def test_save_result(tmp_path):
    result = submit_form("Иван", "student@example.com")
    path = tmp_path / "form.json"
    path.write_text(json.dumps(result, ensure_ascii=False), encoding="utf-8")
    allure.attach.file(str(path), name="Сохранённая форма",
                       attachment_type=allure.attachment_type.JSON)
    assert json.loads(path.read_text(encoding="utf-8")) == result


@pytest.mark.regression
@allure.title("Действия формы видны в print")
def test_print_output(capsys):
    submit_form("Иван", "student@example.com")
    output = capsys.readouterr().out
    allure.attach(output, name="Действия формы", attachment_type=allure.attachment_type.TEXT)
    assert "Вводим имя: Иван" in output
    assert "Отправляем форму" in output


@pytest.mark.regression
@allure.title("Логи, HTML и XML во вложениях")
def test_attachments(caplog):
    with caplog.at_level(logging.INFO):
        logging.info("Форма отправлена")
    print("Запись в stdout")
    print("Учебное сообщение stderr", file=sys.stderr)
    allure.attach("<h1>Форма отправлена</h1>", name="HTML", attachment_type=allure.attachment_type.HTML)
    allure.attach("<status>sent</status>", name="XML", attachment_type=allure.attachment_type.XML)
    assert "Форма отправлена" in caplog.text


@pytest.mark.demo
@pytest.mark.skip(reason="Учебный пример: загрузки файлов пока нет")
def test_upload_file():
    pytest.fail("Реализовать после добавления загрузки файлов")


@pytest.mark.demo
@pytest.mark.skipif(sys.platform != "darwin", reason="Пример только для macOS")
def test_macos():
    assert sys.platform == "darwin"


@pytest.mark.demo
@pytest.mark.xfail(strict=True, raises=AssertionError,
                   reason="Учебное ограничение: email пока не переводится в нижний регистр")
@allure.title("Email должен приводиться к нижнему регистру")
def test_email_lowercase():
    assert submit_form("Иван", "IVAN@example.com")["email"] == "ivan@example.com"
