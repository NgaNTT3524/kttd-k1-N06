
from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait

from test_smoke import mo_ung_dung
from test_login import dang_nhap

# Thêm sản phẩm vào giỏ hàng
def them_san_pham_vao_gio(driver):

    # 1. Tìm nút Thêm sản phẩm vào giỏ hàng 
    add_buttons = driver.find_elements(
        AppiumBy.XPATH,
        "//*[contains(@content-desc, 'ADD TO CART')]"
    )

    # 2. Xác nhận xem có tồn tại nút đó không
    assert len(add_buttons) > 0, "Khong tim thay nut ADD TO CART"

    # 3. Nhấn nút Thêm vào giỏ của sản phẩm đầu tiên
    add_buttons[0].click()

    print("DA THEM SAN PHAM VAO GIO HANG")

# Hàm kiểm tra sản phẩm trong giỏ
def kiem_tra_san_pham_trong_gio(driver):

    wait = WebDriverWait(driver, 10)

    # 1. Mở giỏ hàng
    driver.find_element(
        AppiumBy.ACCESSIBILITY_ID,
        "test-Cart"
    ).click()
 
    # 2. Chờ hiển thị giao diện giỏ hàng
    wait.until(lambda d: d.find_element(
        AppiumBy.XPATH,
        "//*[contains(@text, 'YOUR CART')]"
    ))

    # 3. kiểm tra tên sản phẩm "Sauce Labs Backpack" xuất hiện trong giỏ hàng không
    san_pham = driver.find_elements(
        AppiumBy.XPATH,
        "//*[contains(@text, 'Sauce Labs Backpack')]"
    )
    assert len(san_pham) > 0, "San pham khong co trong gio hang" #nếu điều kiện >0 đúng thì chạy tiếp dòng code dưới, nếu điều kiện sai thì thông báo "San pham khong co trong gio hang" 

    print("SAN PHAM DA CO TRONG GIO HANG")


# Kiểm tra giỏ hàng trống
def kiem_tra_gio_hang_trong(driver):

    wait = WebDriverWait(driver, 15)

    # 1. Mở giỏ hàng
    driver.find_element(
        AppiumBy.ACCESSIBILITY_ID,
        "test-Cart"
    ).click()

    # 2. CHờ hiển thị màn hình giỏ hàng
    wait.until(
        lambda d: d.find_element(
            AppiumBy.XPATH,
            "//*[contains(@text, 'YOUR CART')]"
        )
    )

    # 3. Tìm sản phẩm trong giỏ
    san_pham = driver.find_elements(
        AppiumBy.XPATH,
        "//*[contains(@text, 'Sauce Labs Backpack')]"
    )

    # 4. Xác nhận giỏi hàng trống
    assert len(san_pham) == 0, "San pham van con trong gio hang"

    print("PASS: GIO HANG DA DUOC RESET")


# Xóa sản phẩm khỏi giỏ hàng
def xoa_san_pham_trong_gio(driver):

    wait = WebDriverWait(driver, 10)

    # 1. Tìm các nút Remove 
    remove_buttons = driver.find_elements(
        AppiumBy.ACCESSIBILITY_ID,
        "test-REMOVE"
    )

    # 2. Xác nhận có tồn tại nút remove nào hay không
    assert len(remove_buttons) > 0, "Khong tim thay san pham de xoa"

    # 3. Tổng số nút remove ban đầu
    so_luong_ban_dau = len(remove_buttons)

    # 4. Nhấn nút remove đầu tiên
    remove_buttons[0].click()

    # 5. Chờ số lượng nút remove giảm đi
    wait.until(
        lambda d: len(
            d.find_elements(
                AppiumBy.ACCESSIBILITY_ID,
                "test-REMOVE"
            )
        ) < so_luong_ban_dau
    )

    print("DA XOA SAN PHAM KHOI GIO HANG")

# Kiểm thử chức năng kéo - thả
def keo_tha_san_pham(driver):

    # 1. Tìm các phần tử kéo
    drag_handles = driver.find_elements(
        AppiumBy.ACCESSIBILITY_ID,
        "test-Drag Handle"
    )

    assert len(drag_handles) > 0, "Khong tim thay phan tu keo"

    # 2. Lấy phần tử kéo đầu tiên (trường hợp muốn lấy phần tử cuối cùng thì kết hợp với Chức năng cuộn cô đã nhắc trên lớp)
    drag_handle = drag_handles[0]

    # 3. Tìm khu vực để thả
    drop_zone = driver.find_element(
        AppiumBy.ACCESSIBILITY_ID,
        "test-Cart drop zone"
    )

    # 4. Lấy tọa độ khu vực thả

    rect = drop_zone.rect #lấy tọa độ và kích thước của khu vực thả

    #Tọa độ lý tưởng: điểm chính giữa khu vực thả
    end_x = rect["x"] + rect["width"] // 2   #điểm dừng X là (tọa độ x bắt đầu + chiều ngang khu vực) / 2 là ra điểm giữa chiều ngang 
    end_y = rect["y"] + rect["height"] // 2     #điểm dùng Y là (tọa độ y bắt đầu + chiều cao khu vực)/ 2 là ra điểm giữa chiều cao 
    # tọa độ thả được biểu diễn là (end_x, end_y)

    # 5. Thực hiện kéo thả bằng mobile: dragGesture
    driver.execute_script(   #gửi lệnh thực thi thao tác đặc biệt
        "mobile: dragGesture",  #lệnh yêu cầu thao tác kéo - thả
        {
            "elementId": drag_handle.id,  #ID của phần tử kéo
            "endX": end_x,  
            "endY": end_y
        }
    )

    print("KEO THA SAN PHAM THANH CONG")


# Trở về màn hình PRODUCTS
def quay_lai_man_hinh_products(driver):

    wait = WebDriverWait(driver, 15)

    # 1. Nhấn nút CONTINUE SHOPPING
    driver.find_element(
        AppiumBy.ACCESSIBILITY_ID,
        "test-CONTINUE SHOPPING"
    ).click()

    # 2. Chờ màn hình PRODUCTS hiển thị
    wait.until(
        lambda d: d.find_element(
            AppiumBy.XPATH,
            "//*[contains(@text, 'PRODUCTS')]"
        )
    )

    print("DA QUAY LAI MAN HINH PRODUCTS")

# TEST CASE: Thêm - Xóa, Kéo thả sản phẩm
def test_add_remove_cart():

    driver = mo_ung_dung()

    try:
        wait = WebDriverWait(driver, 15)

        # 1. Đăng nhập 
        dang_nhap(driver)

        # 2. Thêm sản phẩm vào giỏ
        them_san_pham_vao_gio(driver)

        # 3. Kiểm tra xem sản phẩm tồn tại trong giỏ hàng hay chưa
        kiem_tra_san_pham_trong_gio(driver)

        # 4. Xóa sản phẩm trong giỏ
        xoa_san_pham_trong_gio(driver)

        # 5 Trở lại màn hình Products
        quay_lai_man_hinh_products(driver)

        # 11. Gọi hàm kéo thả sản phẩm
        keo_tha_san_pham(driver)

        # 3. Kiểm tra xem sản phẩm tồn tại trong giỏ hàng hay chưa
        kiem_tra_san_pham_trong_gio(driver)

    finally:
        # DONG KET NOI APPIUM
        driver.quit()


# CHAY TEST:
#cd D:\A46030_KIEMTHU
#.\npm.cmd exec -- appium

# python -m pytest -v -s test_cart.py
#ĐÃ PASS KIỂM THỬ



