from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
import time
from selenium import webdriver
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.alert import Alert
import logging

logging.basicConfig(level=logging.INFO)
# # 設定 Chrome 的執行檔路徑（已確認是 /usr/bin/google-chrome）
# options = Options()
# options.binary_location = "/opt/google/chrome/chrome"

# # 指定 ChromeDriver 的路徑
# service = Service("/mnt/c/Users/user/Desktop/shaun/chromedriver.exe")

# # 初始化 WebDriver
# driver = webdriver.Chrome(service=service, options=options)

# # 測試打開 Google
# driver.get("https://www.google.com")
# print(driver.title)

chrome_options = Options()
chrome_options.binary_location = '/opt/google/chrome/chrome'  # Use the actual path
chrome_options.add_argument("--lang=zh-TW")

driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)

driver.get("https://bwd.xuanen.com.tw/wd25.aspx?Module=net_booking&files=booking_before&PT=1")  # Replace with target URL
logging.info("Captured the web successfully")

try:
    # Wait for the alert to be present
    WebDriverWait(driver, 10).until(EC.alert_is_present())
    alert = Alert(driver)
    alert_text = alert.text  # Get the alert text
    logging.info(f"Alert text: {alert_text}")  # Log the alert text
    alert.accept()  # Accept the alert

    # Wait for the checkbox to appear
    checkbox = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.ID, "chk"))
    )
    checkbox.click()
    logging.info("Checkbox clicked successfully!")

    # Wait for the image button to appear
    img_button = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.XPATH, "//img[@src='img/conf01.png']"))
    )
    img_button.click()
    logging.info("Image button clicked successfully!")

    # Handle multiple alerts
    for i in range(6):
        WebDriverWait(driver, 10).until(EC.alert_is_present())
        alert = Alert(driver)
        alert_text = alert.text
        logging.info(f"Alert {i+1} text: {alert_text}")
        alert.accept()

    # Wait for the OK button to be clickable
    ok_button = WebDriverWait(driver, 10).until(
        EC.element_to_be_clickable((By.CLASS_NAME, "swal2-confirm"))
    )
    
    # Use JavaScript to click the button
    driver.execute_script("arguments[0].click();", ok_button)
    logging.info("OK button clicked successfully!")

except Exception as e:
    logging.error(f"Error encountered: {e}")

finally:
    time.sleep(10)
    driver.quit()
