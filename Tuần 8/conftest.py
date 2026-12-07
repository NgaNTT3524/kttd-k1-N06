import os
import time
from datetime import datetime
import pytest
from appium import webdriver
from appium.options.android import UiAutomator2Options

# Cấu hình App & Package
APK_PATH = r"D:\Kiểm thử\Android.SauceLabs.Mobile.Sample.app.2.7.1.apk"
APP_PACKAGE = "com.swaglabsmobileapp"
APP_ACTIVITY = "com.swaglabsmobileapp.MainActivity"
APPIUM_SERVER_URL = "http://127.0.0.1:4723/wd/hub"

# Thư mục lưu trữ ảnh chụp màn hình
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SCREENSHOT_DIR = os.path.join(BASE_DIR, "screenshots")
FAILURES_DIR = os.path.join(SCREENSHOT_DIR, "failures")

os.makedirs(SCREENSHOT_DIR, exist_ok=True)
os.makedirs(FAILURES_DIR, exist_ok=True)


# ==============================================================================
# PYTEST HOOK: Tự động chụp ảnh màn hình bằng save_screenshot khi test case thất bại
# ==============================================================================
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """
    Hook pytest lắng nghe kết quả thực thi của từng test case.
    Nếu test case thất bại (call.excinfo xuất hiện và rep.failed = True),
    hook sẽ trích xuất fixture 'driver' và gọi driver.save_screenshot(...)
    để lưu ảnh màn hình lỗi vào thư mục screenshots/failures/.
    """
    outcome = yield
    report = outcome.get_result()

    # Bắt khi test case thực thi trong giai đoạn 'call' bị lỗi (failed hoặc xfail)
    if report.when == "call" and (report.failed or hasattr(report, "wasxfail")):
        driver = item.funcargs.get("driver", None)
        if driver:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            screenshot_name = f"FAIL_{item.name}_{timestamp}.png"
            file_path = os.path.join(FAILURES_DIR, screenshot_name)
            try:
                driver.save_screenshot(file_path)
                print(f"\n[PYTEST HOOK] >>> Tự động chụp và lưu ảnh lỗi tại: {file_path}")
            except Exception as e:
                print(f"\n[PYTEST HOOK] Không thể chụp ảnh màn hình: {e}")


# ==============================================================================
# FIXTURE: Khởi tạo và dọn dẹp Appium WebDriver cho máy ảo Android
# ==============================================================================
@pytest.fixture(scope="function")
def driver():
    """
    Fixture khởi tạo kết nối Appium UiAutomator2 với máy ảo Android (emulator-5554).
    Mỗi test case được đảm bảo bắt đầu ở trạng thái ứng dụng mới/sạch.
    """
    options = UiAutomator2Options()
    options.platform_name = "Android"
    options.automation_name = "UiAutomator2"
    options.device_name = "emulator-5554"
    options.app = APK_PATH
    options.app_package = APP_PACKAGE
    options.app_activity = APP_ACTIVITY
    options.no_reset = True
    options.auto_grant_permissions = True
    
    # Cấu hình tối ưu hóa thời gian chờ cho máy ảo chạy chậm
    options.new_command_timeout = 180
    options.uiautomator2_server_launch_timeout = 60000
    options.uiautomator2_server_install_timeout = 60000

    # Kết nối đến Appium Server
    app_driver = webdriver.Remote(APPIUM_SERVER_URL, options=options)
    
    # Thiết lập Implicit Wait 5 giây dự phòng cho máy ảo load chậm
    app_driver.implicitly_wait(5)
    
    # Đảm bảo reset app về màn hình ban đầu một cách nhanh chóng
    app_driver.terminate_app(APP_PACKAGE)
    app_driver.activate_app(APP_PACKAGE)
    
    # Cho máy ảo 2 giây để nạp hoàn chỉnh Activity và render giao diện
    time.sleep(2)

    yield app_driver

    # Dọn dẹp phiên làm việc sau khi kết thúc test
    try:
        app_driver.quit()
    except Exception:
        pass
