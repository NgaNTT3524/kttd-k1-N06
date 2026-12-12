from appium import webdriver
from appium.options.android import UiAutomator2Options


# Hàm khởi tạo ứng dụng Swag labs (có thể tái sử dụng code này trong các file code sau)
def mo_ung_dung(no_reset=False):

    options = UiAutomator2Options()
    options.platform_name = "Android"
    options.automation_name = "UiAutomator2"
    options.device_name = "emulator-5554"
    options.app_package = "com.swaglabsmobileapp"
    options.app_activity = "com.swaglabsmobileapp.MainActivity"
    options.set_capability("appWaitActivity", "*")

    # Giữ dữ liệu ứng dụng 
    options.no_reset = no_reset

    driver = webdriver.Remote(
        "http://127.0.0.1:4723",
        options=options
    )

    return driver


# TEST CASE test_smoke
def test_swag_labs_opens():

    driver = mo_ung_dung()

    try:
        print("SWAG LABS DA MO THANH CONG")

    finally:
        driver.quit()

#cd D:\A46030_KIEMTHU
#.\npm.cmd exec -- appium


#python -m pytest -v -s test_smoke.py

# ĐÃ PASS KIỂM THỬ