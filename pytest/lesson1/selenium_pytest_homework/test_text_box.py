"""Домашнее задание: Selenium + возможности Pytest.

Установка: python -m pip install pytest selenium pytest-xdist
Запускать из папки selenium_pytest_homework:
    python -m pytest -v --chrome-headless
    python -m pytest -m smoke
    python -m pytest -k invalid
    python -m pytest 'test_text_box.py::test_full_form[latin]'
    python -m pytest --co -q
    python -m pytest --fixtures
    python -m pytest --markers
    python -m pytest --setup-plan
    python -m pytest -v -s --durations=10
    python -m pytest -x -l
    python -m pytest --pdb
    python -m pytest -n 2 --chrome-headless
    python -m pytest --junitxml=/tmp/pytest-results.xml --chrome-headless

Нужны Chrome и интернет для открытия формы и загрузки ChromeDriver.
Фикстуры, данные и работа с формой находятся в conftest.py.
Параметризация, indirect, usefixtures, skip и xfail показаны ниже.
"""

import pytest


@pytest.mark.smoke
def test_full_form(page, user):
    # Два запуска благодаря params у фикстуры user.
    page.fill_form(**user).submit()
    assert page.get_output_data() == user


@pytest.mark.regression
@pytest.mark.parametrize("user", ["minimal"], indirect=True)
def test_user_with_indirect(page, user):
    # indirect передаёт "minimal" в request.param фикстуры, а не прямо в тест.
    page.fill_form(**user).submit()
    assert page.get_output_data() == user


@pytest.mark.regression
@pytest.mark.parametrize("field, value", [
    pytest.param("name", "Only Name", id="name-only"),
    pytest.param("email", "only@example.com", id="email-only"),
    pytest.param("cur_addr", "Street 1", id="current-address-only"),
    pytest.param("perm_addr", "Street 2", id="permanent-address-only"),
])
def test_partial_form(page, field, value):
    page.fill_form(**{field: value}).submit()
    expected = {"name": "", "email": "", "cur_addr": "", "perm_addr": ""}
    expected[field] = value
    assert page.get_output_data() == expected


@pytest.mark.negative
@pytest.mark.parametrize("email", [
    pytest.param("plainaddress", id="without-at"),
    pytest.param("@example.com", id="without-name"),
    pytest.param("john@@example.com", id="two-at"),
])
def test_invalid_email(page, email):
    page.fill_form(name="Test", email=email).submit()
    assert page.get_output_data() is None
    assert page.is_email_error_present()


@pytest.mark.smoke
@pytest.mark.usefixtures("empty_form")
class TestEmptyForm:
    # У тестового класса нет __init__. Фикстура применяется ко всем его методам.
    def test_submit(self, page):
        page.submit()
        assert page.get_output_data() == {
            "name": "", "email": "", "cur_addr": "", "perm_addr": "",
        }


@pytest.mark.regression
@pytest.mark.parametrize("field", ["name", "cur_addr", "perm_addr"])
@pytest.mark.parametrize("length", [1, 1000], ids=["short", "long"])
def test_field_length(page, field, length):
    # Два parametrize дают все сочетания: 3 поля × 2 длины = 6 тестов.
    value = "A" * length
    page.fill_form(**{field: value}).submit()
    expected = {"name": "", "email": "", "cur_addr": "", "perm_addr": ""}
    expected[field] = value
    assert page.get_output_data() == expected


@pytest.mark.demo
@pytest.mark.xfail(
    strict=True, raises=AssertionError,
    reason="Из Selenium-урока: страница интерпретирует HTML вместо вывода обычного текста",
)
def test_html_is_plain_text(page):
    payload = "<div>HTML injection</div>"
    page.fill_form(name=payload).submit()
    assert page.get_output_data()["name"] == payload


@pytest.mark.demo
@pytest.mark.skip(reason="Учебный пример: в Text Box нет загрузки файлов")
def test_upload_file():
    pytest.fail("Снять skip можно после реализации сценария загрузки файлов")
