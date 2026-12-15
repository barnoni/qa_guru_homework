import allure
import pytest


def pytest_addoption(parser):
    parser.addoption("--student-name", default="Иван", help="Имя для учебной формы")


@pytest.fixture(scope="session")
@allure.title("Подготовить учебное приложение")
def app_name():
    print("Запускаем приложение: Учебная форма")
    yield "Учебная форма"
    print("Закрываем приложение")


@pytest.fixture(autouse=True)
def show_test_name(request, app_name):
    print(f"{app_name}: {request.node.name}")


@pytest.fixture(params=["Иван", "Anna"], ids=["cyrillic", "latin"])
def user(request):
    return {"name": request.param, "email": "student@example.com"}


@pytest.fixture
def make_user():
    # Фабрика: за один тест можно создать несколько пользователей.
    created = []

    def create(name, email="student@example.com"):
        user = {"name": name, "email": email}
        created.append(user)
        print(f"Подготовлен пользователь: {name}")
        return user

    yield create
    print(f"Очищаем учебные данные: {len(created)} пользователей")


@pytest.fixture
def empty_form():
    print("Открываем пустую форму")
