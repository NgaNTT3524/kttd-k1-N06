import os
import time
import pytest
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    NoSuchElementException,
    TimeoutException,
    StaleElementReferenceException
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SCREENSHOT_DIR = os.path.join(BASE_DIR, "screenshots")
os.makedirs(SCREENSHOT_DIR, exist_ok=True)

# Thông tin tài khoản kiểm thử
USERNAME_VALID = "standard_user"
PASSWORD_VALID = "secret_sauce"

# Thời gian chờ tối đa (giây) - Đặt 20s phù hợp với máy ảo chạy chậm / load trễ
WAIT_TIMEOUT = 20


def helper_login(driver, username=USERNAME_VALID, password=PASSWORD_VALID):
    """
    Hàm phụ trợ đăng nhập an toàn trên máy ảo:
    - Sử dụng WebDriverWait (20s) cho mọi trường input & button.
    - Chèn thời gian chờ ngắn (settling time) để máy ảo xử lý animation và render DOM.
    """
    wait = WebDriverWait(driver, WAIT_TIMEOUT)
    
    # 1. Chờ ô nhập Username sẵn sàng tương tác
    user_input = wait.until(
        EC.element_to_be_clickable((AppiumBy.ACCESSIBILITY_ID, "test-Username"))
    )
    user_input.clear()
    user_input.send_keys(username)
    time.sleep(0.5)  # Nghỉ để text input cập nhật và bàn phím máy ảo ổn định

    # 2. Chờ ô nhập Password sẵn sàng tương tác
    pass_input = wait.until(
        EC.element_to_be_clickable((AppiumBy.ACCESSIBILITY_ID, "test-Password"))
    )
    pass_input.clear()
    pass_input.send_keys(password)
    time.sleep(0.5)

    # 3. Chờ nút LOGIN và bấm
    login_button = wait.until(
        EC.element_to_be_clickable((AppiumBy.ACCESSIBILITY_ID, "test-LOGIN"))
    )
    login_button.click()

    # 4. Chờ nút Menu (trên màn hình Products) xuất hiện báo hiệu đăng nhập hoàn tất
    wait.until(EC.element_to_be_clickable((AppiumBy.ACCESSIBILITY_ID, "test-Menu")))
    time.sleep(1.5)  # Cho máy ảo thời gian load toàn bộ danh sách sản phẩm


# ==============================================================================
# TEST CASE 1: Kiểm thử chức năng Đăng xuất thành công (Logout Flow)
# Luồng: Màn hình chính -> Bấm Menu (hamburger) -> Bấm LOGOUT -> Về màn hình Đăng nhập
# Tối ưu: Thêm độ trễ chờ hiệu ứng trượt Drawer Menu trên máy ảo
# ==============================================================================
def test_logout_success(driver):
    """
    Kịch bản: Đăng nhập thành công, sau đó vào Menu -> chọn LOGOUT.
    Xác nhận màn hình máy ảo quay về màn hình Login (Swag Labs).
    """
    wait = WebDriverWait(driver, WAIT_TIMEOUT)

    # Bước 1: Thực hiện đăng nhập với standard_user / secret_sauce
    helper_login(driver, USERNAME_VALID, PASSWORD_VALID)
    
    # Ghi nhận ảnh màn hình sau khi đăng nhập thành công
    shot_login = os.path.join(SCREENSHOT_DIR, "01_after_login_products.png")
    driver.save_screenshot(shot_login)
    assert os.path.exists(shot_login), "Không lưu được ảnh sau đăng nhập"

    # Bước 2: Bấm vào nút Menu (hamburger icon góc trên bên trái)
    menu_button = wait.until(
        EC.element_to_be_clickable((AppiumBy.ACCESSIBILITY_ID, "test-Menu"))
    )
    menu_button.click()

    # [Quan trọng cho máy ảo]: Menu React Native có hiệu ứng trượt (animation).
    # Máy ảo thường bị drop frame khi mở Drawer, cần chờ 1.5s để menu mở cố định vị trí.
    time.sleep(1.5)

    # Chờ nút LOGOUT hiển thị và có thể bấm
    logout_button = wait.until(
        EC.element_to_be_clickable((AppiumBy.ACCESSIBILITY_ID, "test-LOGOUT"))
    )
    
    # Ghi nhận ảnh màn hình khi Menu đang mở với mục LOGOUT
    shot_menu = os.path.join(SCREENSHOT_DIR, "02_menu_opened_with_logout.png")
    driver.save_screenshot(shot_menu)
    assert os.path.exists(shot_menu), "Không lưu được ảnh menu mở"

    # Bước 3: Bấm vào nút LOGOUT
    logout_button.click()

    # [Quan trọng cho máy ảo]: Chờ hiệu ứng chuyển màn hình về Login hoàn tất
    time.sleep(1.5)

    # Bước 4: Kiểm tra màn hình Đăng nhập hiển thị trở lại
    login_button = wait.until(
        EC.presence_of_element_located((AppiumBy.ACCESSIBILITY_ID, "test-LOGIN"))
    )
    username_input = wait.until(
        EC.presence_of_element_located((AppiumBy.ACCESSIBILITY_ID, "test-Username"))
    )

    # Ghi nhận ảnh màn hình sau khi đăng xuất thành công
    shot_logout = os.path.join(SCREENSHOT_DIR, "03_logout_success_login_screen.png")
    driver.save_screenshot(shot_logout)
    assert os.path.exists(shot_logout), "Không lưu được ảnh sau đăng xuất"

    assert login_button.is_displayed(), "Nút LOGIN không hiển thị sau khi đăng xuất"
    assert username_input.is_displayed(), "Ô nhập Username không hiển thị sau khi đăng xuất"


# ==============================================================================
# TEST CASE 2: Kiểm thử ngoại lệ NoSuchElementException kết hợp pytest.raises
# Tình huống: Tìm kiếm phần tử không tồn tại trong giao diện hiện tại
# ==============================================================================
def test_exception_no_such_element(driver):
    """
    Kịch bản: Khi chưa đăng nhập (hoặc khi menu đóng), cố gắng tìm kiếm
    một phần tử không tồn tại trên màn hình bằng driver.find_element().
    Kỳ vọng: Selenium/Appium ném ra ngoại lệ NoSuchElementException.
    """
    invalid_locator = "test-NON-EXISTENT-LOGOUT-BUTTON"

    # Đảm bảo màn hình đã render xong trước khi tìm kiếm
    time.sleep(1.0)

    # Chụp ảnh trước khi gọi phần tử không tồn tại
    shot_path = os.path.join(SCREENSHOT_DIR, "04_exception_no_such_element.png")
    driver.save_screenshot(shot_path)

    # Bắt ngoại lệ NoSuchElementException bằng pytest.raises
    with pytest.raises(NoSuchElementException) as exc_info:
        driver.find_element(AppiumBy.ACCESSIBILITY_ID, invalid_locator)

    # Xác thực thông tin ngoại lệ
    assert exc_info.type is NoSuchElementException, "Kiểu ngoại lệ không đúng NoSuchElementException"
    print(f"\n[PASS] Bắt thành công NoSuchElementException: {exc_info.value.msg[:80]}...")


# ==============================================================================
# TEST CASE 3: Kiểm thử ngoại lệ TimeoutException kết hợp pytest.raises
# Tình huống: Chờ một phần tử xuất hiện bằng WebDriverWait vượt quá thời gian timeout
# ==============================================================================
def test_exception_timeout(driver):
    """
    Kịch bản: Khi ứng dụng đang ở màn hình Đăng nhập, thiết lập WebDriverWait
    với timeout 3 giây để chờ nút 'test-LOGOUT' hiển thị (vốn chỉ có trong Menu sau khi đăng nhập).
    Kỳ vọng: Hết 3 giây chờ trên máy ảo, WebDriverWait ném ra ngoại lệ TimeoutException.
    """
    # Cố ý đặt timeout ngắn 3 giây cho trường hợp kiểm thử ngoại lệ
    short_wait = WebDriverWait(driver, timeout=3)
    target_locator = (AppiumBy.ACCESSIBILITY_ID, "test-LOGOUT")

    # Chờ máy ảo ổn định
    time.sleep(1.0)

    # Chụp ảnh trước khi xảy ra timeout
    shot_path = os.path.join(SCREENSHOT_DIR, "05_exception_timeout.png")
    driver.save_screenshot(shot_path)

    # Bắt ngoại lệ TimeoutException bằng pytest.raises
    with pytest.raises(TimeoutException) as exc_info:
        short_wait.until(EC.visibility_of_element_located(target_locator))

    # Xác thực kiểu ngoại lệ
    assert exc_info.type is TimeoutException, "Kiểu ngoại lệ không đúng TimeoutException"
    print(f"\n[PASS] Bắt thành công TimeoutException sau 3s chờ phần tử: {target_locator}")


# ==============================================================================
# TEST CASE 4: Kiểm thử ngoại lệ StaleElementReferenceException kết hợp pytest.raises
# Tình huống: Tham chiếu tới WebElement trước khi chuyển trang/đăng xuất,
# sau đó gọi hàm trên phần tử đó khi DOM/View hierarchy đã bị hủy.
# ==============================================================================
def test_exception_stale_element_reference(driver):
    """
    Kịch bản:
    1. Đăng nhập vào màn hình Products (chờ load đầy đủ).
    2. Lưu tham chiếu WebElement của nút giỏ hàng (test-Cart).
    3. Thực hiện Đăng xuất (Menu -> LOGOUT) khiến toàn bộ View Products bị unmount khỏi DOM.
    4. Cố gắng tương tác lại với biến WebElement cũ (cart_element.click()).
    Kỳ vọng: Appium UiAutomator2 ném ra StaleElementReferenceException.
    """
    wait = WebDriverWait(driver, WAIT_TIMEOUT)

    # 1. Đăng nhập và chờ màn hình sản phẩm ổn định
    helper_login(driver, USERNAME_VALID, PASSWORD_VALID)

    # 2. Lưu tham chiếu tới phần tử giỏ hàng trên màn hình sản phẩm
    cart_element = wait.until(
        EC.element_to_be_clickable((AppiumBy.ACCESSIBILITY_ID, "test-Cart"))
    )
    assert cart_element.is_displayed()

    # 3. Mở Menu và bấm Đăng xuất
    menu_button = wait.until(
        EC.element_to_be_clickable((AppiumBy.ACCESSIBILITY_ID, "test-Menu"))
    )
    menu_button.click()
    time.sleep(1.5)  # Chờ animation Drawer Menu mở hoàn tất

    logout_button = wait.until(
        EC.element_to_be_clickable((AppiumBy.ACCESSIBILITY_ID, "test-LOGOUT"))
    )
    logout_button.click()

    # Đợi màn hình Đăng nhập hiển thị hoàn tất (View cũ đã bị unmount khỏi DOM)
    wait.until(EC.presence_of_element_located((AppiumBy.ACCESSIBILITY_ID, "test-LOGIN")))
    time.sleep(1.5)  # Chờ máy ảo unmount hoàn toàn View Products

    # Chụp ảnh màn hình tại thời điểm View đã chuyển
    shot_path = os.path.join(SCREENSHOT_DIR, "06_exception_stale_element.png")
    driver.save_screenshot(shot_path)

    # 4. Tương tác với phần tử cũ -> Kỳ vọng ném ra StaleElementReferenceException
    with pytest.raises(StaleElementReferenceException) as exc_info:
        cart_element.click()

    assert exc_info.type is StaleElementReferenceException, "Kiểu ngoại lệ không đúng StaleElementReferenceException"
    print(f"\n[PASS] Bắt thành công StaleElementReferenceException khi truy cập phần tử cũ sau khi đăng xuất!")


# ==============================================================================
# TEST CASE 5: Minh họa Pytest Hook tự động chụp ảnh màn hình khi có lỗi
# Sử dụng @pytest.mark.xfail để kiểm chứng hook pytest_runtest_makereport
# ==============================================================================
@pytest.mark.xfail(
    reason="Kịch bản giả lập lỗi để kiểm chứng Pytest Hook (pytest_runtest_makereport) tự động chụp ảnh khi test fail",
    strict=False
)
def test_hook_pytest_auto_screenshot_on_failure(driver):
    """
    Kịch bản: Cố ý assert sai điều kiện sau khi đăng nhập để test case bị đánh dấu failed trong giai đoạn call.
    Pytest Hook trong conftest.py sẽ lập tức kích hoạt và chụp ảnh màn hình lưu vào screenshots/failures/.
    """
    wait = WebDriverWait(driver, WAIT_TIMEOUT)
    time.sleep(1.0)
    
    # Kiểm tra ô nhập username hiển thị
    user_input = wait.until(
        EC.presence_of_element_located((AppiumBy.ACCESSIBILITY_ID, "test-Username"))
    )
    assert user_input.is_displayed()

    # Cố ý assert sai để kích hoạt hook makereport
    expected_title = "Swag Labs Non-Existent Title"
    actual_title = "Swag Labs Real Title"
    assert actual_title == expected_title, "Giả lập lỗi: Tiêu đề không khớp để kích hoạt Pytest Hook chụp ảnh!"
