# Swag Labs Android - Quick Login

Kiểm thử đăng nhập nhanh bằng `problem_user / secret_sauce` trên Android Emulator.
Quy trình dùng `mobile: scrollGesture` để mở danh sách tài khoản, chạm tài khoản
để điền username, nhập password, đăng nhập, xác nhận trang Products rồi đăng xuất
để máy ảo trở lại màn hình đăng nhập.

## Chạy kiểm thử

1. Kết nối emulator `emulator-5554` và cài Appium driver UiAutomator2.
2. Tại terminal thứ nhất, chạy `appium --base-path /wd/hub`.
3. Tại thư mục `D:\Kiểm thử\Tuần 9`, chạy:

   ```powershell
   python -m pip install -r requirements.txt
   python -m pytest test_quick_login.py
   ```

Ảnh chụp phần tử màn hình đăng nhập được lưu tại `screenshots\01_login_screen.png`.
Sau khi test, dữ liệu ứng dụng được xóa và Swag Labs được mở lại ở màn hình đăng nhập.
