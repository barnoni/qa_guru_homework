import pytest
from selenium import webdriver

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


def pytest_addoption(parser):
    parser.addoption("--chrome-headless", action="store_true", help="Chrome без окна")
    parser.addoption(
        "--form-url", default="https://qa-guru.github.io/one-page-form",
        help="Адрес сайта с формой text-box.html",
    )


@pytest.fixture(scope="session")
def base_url(request):
    return request.config.getoption("--form-url").rstrip("/")


@pytest.fixture(scope="session")
def users():
    # Все учебные данные здесь, чтобы не создавать отдельный файл.
    return {'latin': {'name': 'John Doe',
               'email': 'john@example.com',
               'cur_addr': 'Street 1',
               'perm_addr': 'Street 2'},
     'cyrillic': {'name': 'Иван Иванов',
                  'email': 'ivan@example.com',
                  'cur_addr': 'ул. Ленина, 1',
                  'perm_addr': 'ул. Пушкина, 2'},
     'minimal': {'name': 'A', 'email': 'a@b.cc', 'cur_addr': 'B', 'perm_addr': 'C'}}

@pytest.fixture
def driver(request):
    options = webdriver.ChromeOptions()
    if request.config.getoption("--chrome-headless"):
        options.add_argument("--headless=new")
    options.add_argument("--window-size=1440,1000")
    browser = webdriver.Chrome(options=options)
    try:
        browser.set_page_load_timeout(30)
        yield browser
    finally:
        # Отдельный браузер для каждого теста, закрываем и при падении проверки.
        browser.quit()


@pytest.fixture
def page(driver, base_url):
    return TextBoxPage(driver, base_url + "/text-box.html").open()


@pytest.fixture(params=["latin", "cyrillic"], ids=["latin", "cyrillic"])
def user(request, users):
    # params — набор по умолчанию; indirect в тесте может его переопределить.
    return users[request.param].copy()


@pytest.fixture
def empty_form(page):
    # usefixtures нужен, когда тесту важен эффект подготовки, а не её результат.
    assert page.get_output_data() is None, "В новой форме уже есть результат"


@pytest.fixture(autouse=True)
def show_test_name(request):
    # Вывод виден с -s; браузер эта фикстура не создаёт.
    print(f"\nТест: {request.node.name}")


# Работа с формой из Selenium-урока. Фикстура page создаёт этот объект.
class TextBoxPage:

    # Локаторы элементов формы
    FULL_NAME           = (By.ID, "userName")
    EMAIL               = (By.ID, "userEmail")
    CURRENT_ADDRESS     = (By.ID, "currentAddress")
    PERMANENT_ADDRESS   = (By.ID, "permanentAddress")
    SUBMIT_BUTTON       = (By.ID, "submit")

    # Локаторы результирующего блока (вывода данных)
    OUTPUT_BOX          = (By.ID, "output")
    OUTPUT_NAME         = (By.ID, "name")
    OUTPUT_EMAIL        = (By.ID, "email")
    OUTPUT_CUR_ADDR     = (By.CSS_SELECTOR, "#output #currentAddress")
    OUTPUT_PERM_ADDR    = (By.CSS_SELECTOR, "#output #permanentAddress")

    def __init__(self, driver, url):
        self.driver = driver
        self.url = url

    def open(self):
        self.driver.get(self.url)
        WebDriverWait(self.driver, 10).until(EC.visibility_of_element_located(self.FULL_NAME))
        return self

    def fill_form(self, name=None, email=None, cur_addr=None, perm_addr=None):
        if name is not None:
            full_name_field = self.driver.find_element(*self.FULL_NAME)
            full_name_field.clear()
            full_name_field.send_keys(name)

        if email is not None:
            self.driver.find_element(*self.EMAIL).clear()
            self.driver.find_element(*self.EMAIL).send_keys(email)
        if cur_addr is not None:
            self.driver.find_element(*self.CURRENT_ADDRESS).clear()
            self.driver.find_element(*self.CURRENT_ADDRESS).send_keys(cur_addr)
        if perm_addr is not None:
            self.driver.find_element(*self.PERMANENT_ADDRESS).clear()
            self.driver.find_element(*self.PERMANENT_ADDRESS).send_keys(perm_addr)
        return self

    def submit(self):
        # Прокручиваем страницу, затем нажимаем обычным Selenium-кликом
        button = self.driver.find_element(*self.SUBMIT_BUTTON)
        self.driver.execute_script("arguments[0].scrollIntoView(true);", button)
        button.click()
        return self

    def get_output_data(self):
        # Возвращает текст из блока вывода, если он появился
        if not self.driver.find_element(*self.OUTPUT_BOX).is_displayed():
            return None

        # Парсинг строк (удаляем префиксы вроде 'Name:')
        name = self.driver.find_element(*self.OUTPUT_NAME).text.removeprefix("Name:").strip()
        email = self.driver.find_element(*self.OUTPUT_EMAIL).text.removeprefix("Email:").strip()
        cur_addr = self.driver.find_element(*self.OUTPUT_CUR_ADDR).text.removeprefix("Current Address :").strip()
        perm_addr = self.driver.find_element(*self.OUTPUT_PERM_ADDR).text.removeprefix("Permananet Address :").strip()

        return {"name": name, "email": email, "cur_addr": cur_addr, "perm_addr": perm_addr}

    def is_email_error_present(self):
        # Проверяем наличие класса ошибки у поля Email
        email_field = self.driver.find_element(*self.EMAIL)
        field_class = email_field.get_attribute("class") or ""
        return ("field-error" in field_class or "error" in field_class
                or bool(self.driver.find_elements(By.CSS_SELECTOR, "#userEmail:invalid")))

