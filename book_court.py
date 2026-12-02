"""Open the badminton booking pages of the Yangmei sports centre and get past the notices.

What the script does, in order:
1. Opens the booking notice page and accepts the pop-up notices.
2. Ticks "I have read and agree" and presses the confirm button.
3. Waits on the sign-in page until a person has signed in.
4. Opens the court booking page and saves a copy of it in logs/, so that the
   steps after this one can be written against the real page.

The script never types the ID number or the password, and never touches the
"I am human" check on the sign-in page. A person signs in, chooses the court
and pays.
"""
import argparse
import logging
import os
import re
import sys
import time

from selenium import webdriver
from selenium.common.exceptions import (
    InvalidSessionIdException,
    NoAlertPresentException,
    NoSuchWindowException,
    TimeoutException,
    UnexpectedAlertPresentException,
    WebDriverException,
)
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

# ---- The site ----------------------------------------------------------------
SITE = "https://bwd.xuanen.com.tw/wd25.aspx"
BADMINTON = "1"  # the PT value in the address; 1 is the badminton courts
NOTICE_URL = SITE + "?Module=net_booking&files=booking_before&PT=" + BADMINTON
BOOKING_URL = SITE + "?module=net_booking&files=booking_place&PT=" + BADMINTON

# ---- How patient to be -------------------------------------------------------
PAGE_WAIT_SECONDS = 15      # how long to wait for a button to show up
ALERT_WAIT_SECONDS = 3      # after this long without a new pop-up notice, carry on
LOGIN_WAIT_SECONDS = 300    # how long to wait for a person to sign in

# The folder that holds logs/. Packaged as an .exe, __file__ points into a
# temporary folder, so use the folder of the .exe instead.
FROZEN = getattr(sys, "frozen", False)
APP_DIR = os.path.dirname(sys.executable if FROZEN else os.path.abspath(__file__))
LOG_FILE = os.path.join(APP_DIR, "logs", "book_court.log")
BOOKING_PAGE_COPY = os.path.join(APP_DIR, "logs", "booking_page.html")

logger = logging.getLogger("book_court")
driver = None


def set_up_logging():
    """Log to the console and to logs/book_court.log."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        handlers=[logging.StreamHandler(), logging.FileHandler(LOG_FILE, encoding="utf-8")],
    )


def hide_id_numbers(text):
    """Replace anything that looks like an ID or passport number before it is logged."""
    return re.sub(r"\b[A-Z]{1,2}\d{8,9}\b", "**********", text)


def is_sign_in_page(url):
    return "login_page" in url.lower()


def browser_was_closed(error):
    if isinstance(error, (NoSuchWindowException, InvalidSessionIdException)):
        return True
    message = str(error)
    return any(sign in message for sign in ("target frame detached", "not connected to DevTools",
                                            "disconnected:", "chrome not reachable"))


# ---- Small browser helpers ---------------------------------------------------

def accept_notices(seconds=ALERT_WAIT_SECONDS):
    """Press OK on every pop-up notice, however many the page shows. Returns how many."""
    count = 0
    while True:
        try:
            WebDriverWait(driver, seconds).until(EC.alert_is_present())
            notice = driver.switch_to.alert
            logger.info("Notice: %s", hide_id_numbers(" ".join(notice.text.split())))
            notice.accept()
            count += 1
        except (TimeoutException, NoAlertPresentException):
            return count


def close_message_box():
    """Close the message box the site draws inside the page (not a browser pop-up), if there is one."""
    for button in driver.find_elements(By.CLASS_NAME, "swal2-confirm"):
        if button.is_displayed():
            driver.execute_script("arguments[0].click();", button)
            logger.info("Closed a message box on the page.")


def current_url():
    """The address of the page, pressing OK on a notice first when one is in the way."""
    try:
        return driver.current_url
    except UnexpectedAlertPresentException:
        accept_notices(1)
        return driver.current_url


# ---- The steps -----------------------------------------------------------------

def agree_to_the_notice():
    driver.get(NOTICE_URL)
    logger.info("Opened the booking notice page.")
    accept_notices()

    checkbox = WebDriverWait(driver, PAGE_WAIT_SECONDS).until(EC.element_to_be_clickable((By.ID, "chk")))
    if not checkbox.is_selected():
        checkbox.click()
    logger.info("Ticked 'I have read and agree'.")

    confirm = WebDriverWait(driver, PAGE_WAIT_SECONDS).until(
        EC.element_to_be_clickable((By.XPATH, "//img[contains(@src, 'conf01')]")))
    confirm.click()
    logger.info("Pressed the confirm button.")
    accept_notices()


def wait_for_sign_in(seconds):
    """True once a person has signed in, False when nobody did in time."""
    if not is_sign_in_page(current_url()):
        logger.info("Already signed in.")
        return True
    accept_notices()
    close_message_box()
    logger.info("Waiting up to %s seconds: sign in in the Chrome window (ID number, password, "
                "and the 'I am human' check).", seconds)
    deadline = time.time() + seconds
    while time.time() < deadline:
        if not is_sign_in_page(current_url()):
            logger.info("Signed in.")
            return True
        time.sleep(1)
    return False


def open_booking_page():
    """Open the court booking page. False when the site sends us back to the sign-in page."""
    driver.get(BOOKING_URL)
    accept_notices()
    close_message_box()
    if is_sign_in_page(current_url()):
        return False
    logger.info("Now at the court booking page: %s", current_url())
    return True


def save_booking_page():
    """Keep a copy of the booking page, so the next steps can be written against the real page."""
    with open(BOOKING_PAGE_COPY, "w", encoding="utf-8") as file:
        file.write(hide_id_numbers(driver.page_source))
    logger.info("Saved a copy of the booking page to %s", BOOKING_PAGE_COPY)


def run(arguments):
    agree_to_the_notice()
    if not wait_for_sign_in(arguments.login_wait):
        logger.error("Nobody signed in within %s seconds. Nothing more was done.", arguments.login_wait)
        return False
    if not open_booking_page():
        logger.error("The site asked to sign in again instead of showing the booking page.")
        return False
    save_booking_page()
    logger.info("From here, choose the date, time and court yourself in the Chrome window, then pay.")
    return True


def parse_arguments():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--login-wait", type=int, default=LOGIN_WAIT_SECONDS, metavar="SECONDS",
                        help="how long to wait for a person to sign in (default: %(default)s)")
    return parser.parse_args()


def main():
    global driver
    set_up_logging()
    arguments = parse_arguments()

    # Selenium Manager (Selenium >= 4.6) finds Chrome and the matching driver by itself.
    chrome_options = Options()
    chrome_options.add_argument("--lang=zh-TW")
    # Keep the browser open after the script ends, so the person can carry on in it.
    chrome_options.add_experimental_option("detach", True)
    driver = webdriver.Chrome(options=chrome_options)
    try:
        return 0 if run(arguments) else 1
    except WebDriverException as error:
        if browser_was_closed(error):
            logger.error("The Chrome window was closed before the script finished. Nothing more was done.")
        else:
            logger.exception("Script stopped because of an error.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
