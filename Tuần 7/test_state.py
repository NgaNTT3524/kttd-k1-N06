import pytest 

from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from test_smoke import mo_ung_dung
from test_login import dang_nhap
from test_cart import them_san_pham_vao_gio
from test_cart import kiem_tra_gio_hang_trong
from test_cart import kiem_tra_san_pham_trong_gio
from test_cart import quay_lai_man_hinh_products

# Mở MENU
def mo_menu(driver):

    wait = WebDriverWait(driver, 15)

    # 1. Tìm nút Menu
    menu_button = wait.until(
        EC.element_to_be_clickable((
            AppiumBy.ACCESSIBILITY_ID,
            "test-Menu"
        ))
    )

    # 2. Nhấn MENU
    menu_button.click()

    print("DA MO MENU")

# RESET trạng thái app
def reset_app(driver):

    wait = WebDriverWait(driver, 15)

    #Tìm nút reset
    reset_button = wait.until(
            EC.element_to_be_clickable((
                AppiumBy.ACCESSIBILITY_ID,
                "test-RESET APP STATE"
            ))
        )
    # Nhấn reset 
    reset_button.click()
    print("Đã nhấn RESET APP STATE")

def test_reset_app_state():

    driver = mo_ung_dung(no_reset = True)

    try:
        wait = WebDriverWait(driver, 30) 

        # 1. Đăng nhập 
        dang_nhap(driver)

        # 2. Thêm sản phẩm vào giỏ hàng
        them_san_pham_vao_gio(driver)

        # 3. Kiểm tra xem đã thêm sản phẩm thành công chưa
        kiem_tra_san_pham_trong_gio(driver)

        # 4. Quay lại màn hình Products (tránh phải sửa code nhiều, làm như này có thể tái sử dụng code cũ)
        quay_lai_man_hinh_products(driver)

        # 8. Mở Menu
        mo_menu(driver)

        # 9. Nhấn RESET APP STATE
        reset_app(driver)

        # 10. Kiểm tra sản phẩm xem còn tồn tại trong giỏ hàng không
        kiem_tra_gio_hang_trong(driver)

    finally:
        # 11. Đóng phiên kiểm thử
        driver.quit()

# Test trạng thái app (kiểm tra giỏ hàng có thay đổi không khi đóng - mở lại app)
@pytest.mark.xfail(
    reason="Gio hang khong duoc luu sau khi dong va mo lai ung dung",
    strict=True
)
def test_gio_hang_sau_khi_mo_lai_app():

    driver = mo_ung_dung(no_reset=False)

    try:
        print("Testcase 2: \n")
        # 1. Đăng nhập 
        print("1. Đăng nhập")
        dang_nhap(driver)
        print("1. ĐĂNG NHẬP THÀNH CÔNG")

        # 2. Thêm sản phẩm vào giỏ hàng
        print("2. Thêm sản phẩm vào giỏ hàng")
        them_san_pham_vao_gio(driver)

        # 3. Kiểm tra xem đã thêm sản phẩm thành công chưa
        print("3. Kiểm tra xem đã thêm sản phẩm thành công chưa")
        kiem_tra_san_pham_trong_gio(driver)

        # 4. Quay lại màn hình Products
        print("4. Quay lại màn hình Products")
        quay_lai_man_hinh_products(driver)

        # 5. Đóng ứng dụng
        print("5. Đóng ứng dụng")
        driver.terminate_app("com.swaglabsmobileapp")

        # 6. Mở lại ứng dụng
        print("6. Mở lại ứng dụng")
        driver.activate_app("com.swaglabsmobileapp")

        # 7. Đăng nhập lại 
        print("7. Đăng nhập lại ")
        dang_nhap(driver)

        # 8. Kiểm tra sản phẩm trong giỏ
        print("8. Kiểm tra sản phẩm trong giỏ")
        kiem_tra_san_pham_trong_gio(driver)

    finally:
        driver.quid()



#cd D:\A46030_KIEMTHU
#.\npm.cmd exec -- appium


#python -m pytest -v -s test_state.py
# Đã PASS KIỂM THỬ cả 2 testcase
