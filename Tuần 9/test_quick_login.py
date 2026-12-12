from pathlib import Path
import subprocess

import pytest
from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


BASE_DIR = Path(__file__).resolve().parent
APPIUM_SERVER_URL = "http://127.0.0.1:4723/wd/hub"
APP_PACKAGE = "com.swaglabsmobileapp"
APP_ACTIVITY = "com.swaglabsmobileapp.MainActivity"
USERNAME = "problem_user"
PASSWORD = "secret_sauce"
WAIT_TIMEOUT = 30


@pytest.fixture
def driver():
    options = UiAutomator2Options()
    options.platform_name = "Android"
    options.automation_name = "UiAutomator2"
    options.device_name = "emulator-5554"
    options.app_package = APP_PACKAGE
    options.app_activity = APP_ACTIVITY
    options.no_reset = False
    options.auto_grant_permissions = True
    options.new_command_timeout = 180

    app_driver = webdriver.Remote(APPIUM_SERVER_URL, options=options)
    app_driver.implicitly_wait(0)
    yield app_driver
    try:
        app_driver.quit()
    finally:
        subprocess.run(
            ["adb", "shell", "pm", "clear", APP_PACKAGE],
            check=True,
            capture_output=True,
            text=True,
            timeout=30,
        )
        subprocess.run(
            [
                "adb",
                "shell",
                "am",
                "start",
                "-n",
                f"{APP_PACKAGE}/{APP_ACTIVITY}",
            ],
            check=True,
            capture_output=True,
            text=True,
            timeout=30,
        )


def quick_login(driver, username=USERNAME, password=PASSWORD):
    wait = WebDriverWait(driver, WAIT_TIMEOUT)
    login_screen = wait.until(
        EC.presence_of_element_located(
            (AppiumBy.ACCESSIBILITY_ID, "test-Login")
        )
    )
    assert login_screen.get_attribute("scrollable") == "true"

    screenshot_dir = BASE_DIR / "screenshots"
    screenshot_dir.mkdir(exist_ok=True)
    login_screen.screenshot(str(screenshot_dir / "01_login_screen.png"))

    driver.execute_script(
        "mobile: scrollGesture",
        {
            "elementId": login_screen.id,
            "direction": "down",
            "percent": 0.65,
        },
    )
    account = wait.until(
        EC.element_to_be_clickable(
            (AppiumBy.ACCESSIBILITY_ID, f"test-{username}")
        )
    )
    account.click()

    username_input = driver.find_element(
        AppiumBy.ACCESSIBILITY_ID, "test-Username"
    )
    assert username_input.text == username
    assert username_input.get_attribute("text") == username

    driver.execute_script(
        "mobile: scrollGesture",
        {
            "elementId": login_screen.id,
            "direction": "up",
            "percent": 0.65,
        },
    )
    password_input = wait.until(
        EC.presence_of_element_located(
            (AppiumBy.ACCESSIBILITY_ID, "test-Password")
        )
    )
    password_input.send_keys(password)

    login_button = wait.until(
        EC.element_to_be_clickable(
            (AppiumBy.ACCESSIBILITY_ID, "test-LOGIN")
        )
    )
    assert login_button.get_attribute("content-desc") == "test-LOGIN"
    login_button.click()

    return wait.until(
        EC.presence_of_element_located(
            (AppiumBy.XPATH, "//android.widget.TextView[@text='PRODUCTS']")
        )
    )


def test_quick_login_with_problem_user(driver):
    products_title = quick_login(driver)
    assert products_title.text.upper() == "PRODUCTS"

    menu_button = WebDriverWait(driver, WAIT_TIMEOUT).until(
        EC.element_to_be_clickable(
            (AppiumBy.ACCESSIBILITY_ID, "test-Menu")
        )
    )
    menu_button.click()
    logout_button = WebDriverWait(driver, WAIT_TIMEOUT).until(
        EC.element_to_be_clickable(
            (AppiumBy.ACCESSIBILITY_ID, "test-LOGOUT")
        )
    )
    logout_button.click()

    login_button = WebDriverWait(driver, WAIT_TIMEOUT).until(
        EC.presence_of_element_located(
            (AppiumBy.ACCESSIBILITY_ID, "test-LOGIN")
        )
    )
    assert login_button.is_displayed()
