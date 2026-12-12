from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from test_smoke import mo_ung_dung
from test_login import dang_nhap


# PACKAGE NAME CUA SWAG LABS
APP_PACKAGE = "com.swaglabsmobileapp"

# Hàm đưa ứng dụng xuống chạy nền
def chay_nen(driver):
    print("Bắt đầu đưa ứng dụng xuống chạy nền")

    driver.background_app(-1)  # cú pháp chuẩn là driver.background_app(seconds) second là thời gian bạn muốn app chạy nền trong bao lâu. 
    # Ở đây sử dụng -1 có nghĩa là cho app chạy nền đến khi được mở lại thì dừng

    print("App đang chạy nền")
# hàm mở lại ứng dụng
def mo_lai(driver):

        print("Chuẩn bị mở lại ứng dụng Swag labs")
        driver.activate_app("com.swaglabsmobileapp")
        print("Mở lại ứng dụng Swag labs thành công")

# Hàm kiểm tra trạng thái ứng dụng
def kiem_tra_state_app(driver):
    print("KIỂM TRA TRẠNG THÁI ỨNG DỤNG")

    trang_thai = driver.query_app_state(APP_PACKAGE)

    print("Trạng thái ứng dụng:", trang_thai)

    if trang_thai == 3:
        print("SWAG LABS đang chạy nền")
    elif trang_thai == 2:
        print("SWAG LABS đang chạy nền nhưng tạm ngừng")
    elif trang_thai == 1:
        print("SWAG LABS không chạy")
    elif trang_thai == 4:
        print("SWAG LABS đang hiển thị")
    else:
        print("SWAG LABS chưa được cài đặt")
                
def test_background_notification():

    # 1. Mở app
    driver = mo_ung_dung(no_reset=True)

    try:
        # 2. Đăng nhập
        dang_nhap(driver)

        # 3. Kiểm tra trạng thái app
        kiem_tra_state_app(driver)

        # 4. Kiểm tra activity trước khi chạy nền
        activity_truoc = driver.current_activity
        print("ACTIVITY TRUOC KHI CHAY NEN:", activity_truoc)

        # 5. Đưa app xuống chạy nền
        chay_nen(driver)

        # 6. Kiểm tra trạng thái app
        kiem_tra_state_app(driver)

        # 7. Kiểm tra activity khi chạy nền
        activity = driver.current_activity
        print("ACTIVITY KHI CHAY NEN:", activity)

        # 8. Mở lại ứng dụng
        mo_lai(driver)

        # 9. Kiểm tra trạng thái app
        kiem_tra_state_app(driver)

        # 10. Kiểm tra activity sau khi mở lại
        activity_sau = driver.current_activity
        print("ACTIVITY SAU KHI MO LAI:", activity_sau)

        # 11. Mở thanh thông báo của Android(không phải thông báo của app)
        print("Chuẩn bị mở thanh thông báo")
        driver.open_notifications()
        print("Đã mở thanh thông báo")
        
        # 12. Kiểm tra trạng thái app
        kiem_tra_state_app(driver)

        # 13. Kiểm tra activity sau khi mở lại
        activity_sau_on_tb = driver.current_activity
        print("ACTIVITY SAU KHI MO THANH THONG BAO:", activity_sau_on_tb)

        # 14. Quay lai ung dung Swag Labs
        print("Chuẩn bị quay lại Swag Labs")
        driver.back()
        print("Đã quay lại Swag Labs")

        # 15. Kiểm tra trạng thái app
        kiem_tra_state_app(driver)

        # 16. Kiểm tra activity sau khi mở lại
        activity_sau_off_tb = driver.current_activity
        print("ACTIVITY SAU KHI TAT THANH THONG BAO:", activity_sau_off_tb)

    finally:
        # Dong phien kiem thu
        driver.quit()

# #cd D:\A46030_KIEMTHU
# #.\npm.cmd exec -- appium


# #python -m pytest -v -s test_tuan10.py

# Giá trị	Trạng thái	                        Ý nghĩa
# 0	        NOT_INSTALLED	                    Ứng dụng chưa được cài đặt
# 1	        NOT_RUNNING	                        Ứng dụng không chạy
# 2	        RUNNING_IN_BACKGROUND_SUSPENDED	    Ứng dụng chạy nền và đang bị tạm ngưng
# 3	        RUNNING_IN_BACKGROUND	            Ứng dụng đang chạy nền
# 4	        RUNNING_IN_FOREGROUND	            Ứng dụng đang hiển thị trên màn hình
