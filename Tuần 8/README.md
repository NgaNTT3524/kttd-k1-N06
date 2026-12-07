# BÁO CÁO & HƯỚNG DẪN KIỂM THỬ TỰ ĐỘNG APPIUM - TUẦN 8
## Ứng dụng: Swag Labs Android (SauceLabs Mobile Sample App v2.7.1)
## Chức năng: Đăng xuất (Logout) & Xử lý Ngoại lệ (Exceptions)

---

## 1. Mục tiêu kiểm thử & Tối ưu hóa cho Máy ảo (Emulator)

> [!NOTE]
> Máy ảo Android (Android Emulator) chạy qua tầng ảo hóa và xử lý đồ họa phần mềm nên thường có độ trễ (latency), tốc độ phản hồi chậm hơn máy thật, đặc biệt là các hiệu ứng chuyển cảnh (transitions) và hoạt ảnh trượt menu (drawer animation) của React Native.

1. **Cơ chế thời gian chờ chống lag cho máy ảo**:
   - **`WAIT_TIMEOUT = 20` giây**: Tăng trần thời gian chờ tường minh (`WebDriverWait`) lên 20s cho tất cả các phần tử.
   - **Implicit Wait 5s**: Dự phòng trong fixture để driver liên tục polling tìm kiếm phần tử nếu máy ảo render chậm.
   - **Settling time (`time.sleep`)**:
     - Thêm 2 giây sau khi app khởi động (`activate_app`) để MainActivity nạp hoàn tất.
     - Thêm 0.5 giây sau mỗi lần nhập input để bàn phím ảo và state của React Native cập nhật.
     - Thêm 1.5 giây sau khi nhấn Menu hamburger để hoạt ảnh Drawer trượt ra cố định trước khi nhấn `LOGOUT`.
     - Thêm 1.5 giây sau khi nhấn `LOGOUT` để quá trình chuyển cảnh về màn hình Đăng nhập ổn định hoàn toàn trước khi kiểm tra & chụp ảnh.
2. **Chức năng chính**: 
   - Đăng nhập với tài khoản: `standard_user` / `secret_sauce`.
   - Điều hướng Menu (hamburger menu) → chọn **LOGOUT**.
   - Xác minh người dùng quay trở lại màn hình Đăng nhập thành công.
3. **Kiểm thử Ngoại lệ với `pytest.raises`**:
   - `NoSuchElementException`: Khi truy vấn phần tử không tồn tại trên giao diện.
   - `TimeoutException`: Khi chờ (`WebDriverWait`) một phần tử xuất hiện vượt quá thời gian timeout quy định.
   - `StaleElementReferenceException`: Khi tương tác lại với phần tử cũ sau khi giao diện đã thay đổi / unmount (sau khi đăng xuất).
4. **Chụp ảnh màn hình (`save_screenshot`)**:
   - Chụp lại màn hình ứng dụng tại các thời điểm quan trọng sau khi giao diện đã ổn định.
5. **Pytest Hook (`pytest_runtest_makereport`)**:
   - Tự động phát hiện test case thất bại (failed) và chụp ảnh màn hình lưu vào thư mục `screenshots/failures/`.

---

## 2. Cấu trúc thư mục dự án

```
D:\Kiểm thử\Tuần 8\
├── conftest.py                    # Khởi tạo Appium WebDriver fixture & Hook pytest_runtest_makereport
├── test_logout_and_exceptions.py  # Bộ test case kiểm thử Đăng xuất & 3 Ngoại lệ
├── pytest.ini                     # File cấu hình pytest (log_cli, format hiển thị)
├── requirements.txt               # Danh sách thư viện phụ thuộc (pytest, Appium-Python-Client, selenium)
├── README.md                      # Tài liệu hướng dẫn & báo cáo kết quả
└── screenshots/                   # Thư mục lưu ảnh chụp màn hình tự động
    ├── 01_after_login_products.png
    ├── 02_menu_opened_with_logout.png
    ├── 03_logout_success_login_screen.png
    ├── 04_exception_no_such_element.png
    ├── 05_exception_timeout.png
    ├── 06_exception_stale_element.png
    └── failures/                  # Ảnh chụp tự động bởi Pytest Hook khi có test case fail
        └── FAIL_test_hook_pytest_auto_screenshot_on_failure_*.png
```

---

## 3. Chi tiết triển khai

### 3.1. Cấu hình Pytest Hook & Fixture (`conftest.py`)
- **Hook `pytest_runtest_makereport`**:
  ```python
  @pytest.hookimpl(hookwrapper=True)
  def pytest_runtest_makereport(item, call):
      outcome = yield
      report = outcome.get_result()
      # Tự động bắt khi test case bị lỗi trong giai đoạn 'call'
      if report.when == "call" and (report.failed or hasattr(report, "wasxfail")):
          driver = item.funcargs.get("driver", None)
          if driver:
              timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
              screenshot_name = f"FAIL_{item.name}_{timestamp}.png"
              file_path = os.path.join(FAILURES_DIR, screenshot_name)
              driver.save_screenshot(file_path)
              print(f"\n[PYTEST HOOK] >>> Tự động lưu ảnh lỗi tại: {file_path}")
  ```

- **Fixture `driver`**:
  - Tự động kết nối tới Appium Server (`http://127.0.0.1:4723/wd/hub`).
  - Thiết lập `UiAutomator2Options` với `device_name="emulator-5554"`, package `com.swaglabsmobileapp`, activity `com.swaglabsmobileapp.MainActivity`.
  - Quản lý đóng mở và reset trạng thái ứng dụng trước mỗi test case.

---

### 3.2. Chi tiết các Test Case (`test_logout_and_exceptions.py`)

| Tên Test Case | Mục đích | Kỹ thuật sử dụng | Kết quả |
| :--- | :--- | :--- | :--- |
| `test_logout_success` | Đăng nhập -> Mở Menu -> LOGOUT -> Về Login | `driver.save_screenshot()`, `AppiumBy.ACCESSIBILITY_ID` | **PASSED** |
| `test_exception_no_such_element` | Bắt lỗi tìm phần tử không tồn tại | `pytest.raises(NoSuchElementException)`, `driver.save_screenshot()` | **PASSED** |
| `test_exception_timeout` | Bắt lỗi WebDriverWait hết thời gian chờ (3s) | `pytest.raises(TimeoutException)`, `driver.save_screenshot()` | **PASSED** |
| `test_exception_stale_element_reference` | Tương tác với phần tử cũ sau khi view unmount | `pytest.raises(StaleElementReferenceException)`, `driver.save_screenshot()` | **PASSED** |
| `test_hook_pytest_auto_screenshot_on_failure` | Kiểm chứng Pytest Hook tự động chụp ảnh khi có assertion failure | Pytest Hook `pytest_runtest_makereport`, `@pytest.mark.xfail` | **XFAIL (Đã kích hoạt Hook)** |

---

## 4. Hướng dẫn chạy kiểm thử

### Bước 1: Khởi động Appium Server
Mở terminal và chạy lệnh:
```powershell
appium --base-path /wd/hub
```

### Bước 2: Chạy toàn bộ Test Suite với Pytest
Mở terminal thứ hai tại thư mục `D:\Kiểm thử\Tuần 8`:
```powershell
cd "D:\Kiểm thử\Tuần 8"
python -m pytest test_logout_and_exceptions.py -v -s
```

### Bước 3: Xem kết quả và ảnh chụp màn hình
- Thư mục ảnh từng bước: `D:\Kiểm thử\Tuần 8\screenshots\`
- Thư mục ảnh lỗi tự động bởi Hook: `D:\Kiểm thử\Tuần 8\screenshots\failures\`
