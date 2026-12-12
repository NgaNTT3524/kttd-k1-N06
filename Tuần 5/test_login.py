
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from test_smoke import mo_ung_dung #(gọi hàm có sẵn từ file test_smoke)


# # Hàm LOGIN (có thể tái sử dụng trong các file code sau)
# def dang_nhap(driver):
#     wait = WebDriverWait(driver, 15)

#     # Nhập username
#     driver.find_element(
#         AppiumBy.ACCESSIBILITY_ID, "test-Username"  
#         # Function AppiumBy.ACCESSIBILITY_ID là yêu cầu Appium tìm kiếm phần tử thông qua tên định danh được gán của phần tử đó.
#     ).send_keys("standard_user")

#     # Nhập password
#     driver.find_element(
#         AppiumBy.ACCESSIBILITY_ID, "test-Password"
#     ).send_keys("secret_sauce")

#     # Click button Login
#     driver.find_element(
#         AppiumBy.ACCESSIBILITY_ID, "test-LOGIN"
#     ).click()

#     # Chờ tiêu đề PRODUCS xuất hiện 
#     products = WebDriverWait(driver, 10).until(
#         lambda d: d.find_element(
#             AppiumBy.XPATH,
#             "//*[contains(@text, 'PRODUCTS')]"
#         )
#     )

#     # Xác nhận xem hiển thị giao diện sản phẩm chưa
#     assert products.is_displayed()



# Hàm đăng nhập sau khi chỉnh
def dang_nhap(driver):

    wait = WebDriverWait(driver, 30)

    # 1. Chờ ô nhập username xuất hiện
    username = wait.until(
        EC.visibility_of_element_located((
            AppiumBy.ACCESSIBILITY_ID,
            "test-Username"
        ))
    )

    # 2. Nhập username
    username.send_keys("standard_user")

    # 3. chờ ô nhập password xuất hiện 
    password = wait.until(
        EC.visibility_of_element_located((
            AppiumBy.ACCESSIBILITY_ID,
            "test-Password"
        ))
    )
    # nhập password
    password.send_keys("secret_sauce")

    # 4. Nhấn login
    driver.find_element(
        AppiumBy.ACCESSIBILITY_ID,
        "test-LOGIN"
    ).click()

    # 5. Chờ hiển thị màn hình Products
    products = wait.until(
        EC.visibility_of_element_located((
            AppiumBy.XPATH,
            "//*[contains(@text, 'PRODUCTS')]"
        ))
    )

    assert products.is_displayed()

    print("DANG NHAP THANH CONG")


# TEST CASE test_login
def test_login():

    # gọi hàm có sẵn từ file test_smoke (hàm mo_ung_dung)
    driver = mo_ung_dung()

    try:
        # gọi hàm đăng nhập ở bên trên
        dang_nhap(driver)

        print("DANG NHAP THANH CONG")

    finally:
        # DONG KET NOI APPIUM
        driver.quit()

#cd D:\A46030_KIEMTHU
#.\npm.cmd exec -- appium


#python -m pytest -v -s test_login.py

# ĐÃ PASS KIỂM THỬ