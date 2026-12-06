import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.relative_locator import locate_with

# Для относительных локаторов используем locate_with из selenium.webdriver.support.relative_locator.

# Инициализация драйвера (например, для Chrome)
driver = webdriver.Chrome()
driver.get("https://qa-guru.github.io/one-page-form/text-box.html")
driver.maximize_window()

time.sleep(3)
# Находим label, затем поле ввода справа от него
# TODO: Fix me - исправлено
full_name_label = driver.find_element(By.XPATH, "//label[text()='Full Name']")
full_name_input  = driver.find_element(locate_with(By.TAG_NAME, "input").to_right_of(full_name_label))
full_name_input.send_keys("Ivan Ivanov")

time.sleep(3)
# Находим поле Email над кнопкой Submit и вводим email
# TODO: Fix me - исправлено
submit_btn = driver.find_element(By.ID, "submit")
email_input = driver.find_element(locate_with(By.TAG_NAME, "input").above(submit_btn))
email_input.send_keys("ivan@example.com")

driver.get("https://qa-guru.github.io/one-page-form/automation-practice-form.html")
time.sleep(3)
# Нажимаем на подписи label: сами input радиокнопок скрыты
# Если радиокнопки или чекбоксы стоят в ряд, можно искать левый элемент
# TODO: Fix me - исправлено
second_radio = driver.find_element(By.CSS_SELECTOR, "label[for='gender-radio-2']")
first_radio = driver.find_element(
    locate_with(By.CSS_SELECTOR, "label[for^='gender-radio-']").to_left_of(second_radio)
)
first_radio.click()

time.sleep(3)
# Ищем элемент справа от первого найденного радиобатона
# TODO: Fix me - исправлено
first_radio = driver.find_element(By.CSS_SELECTOR, "label[for='gender-radio-1']")
second_radio = driver.find_element(
    locate_with(By.CSS_SELECTOR, "label[for^='gender-radio-']").to_right_of(first_radio)
)
second_radio.click()

driver.get("https://qa-guru.github.io/one-page-form/text-box.html")
time.sleep(3)
# Поиск элемента, расположенного около определенного текста
# TODO: Fix me - исправлено
label_element = driver.find_element(By.XPATH, "//label[text()='Current Address']")
address_textarea = driver.find_element(locate_with(By.TAG_NAME, "textarea").near(label_element))
address_textarea.send_keys("г. Минск, ул. Академическая")

driver.quit()
