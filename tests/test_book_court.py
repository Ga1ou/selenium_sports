"""Tests for the parts of the script that do not need a browser.

Run them from the project folder:
    python -m unittest discover -s tests -v
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import book_court
from selenium.common.exceptions import NoSuchWindowException, WebDriverException


class SignInPageTest(unittest.TestCase):
    def test_the_sign_in_page_is_recognised_whatever_the_letter_case(self):
        self.assertTrue(book_court.is_sign_in_page(
            "https://bwd.xuanen.com.tw/wd25.aspx?module=login_page&files=login&PT=1"))
        self.assertTrue(book_court.is_sign_in_page(
            "https://bwd.xuanen.com.tw/wd25.aspx?Module=Login_Page&files=login"))

    def test_other_pages_are_not_the_sign_in_page(self):
        self.assertFalse(book_court.is_sign_in_page(book_court.NOTICE_URL))
        self.assertFalse(book_court.is_sign_in_page(book_court.BOOKING_URL))


class HideIdNumbersTest(unittest.TestCase):
    def test_id_numbers_are_hidden(self):
        hidden = book_court.hide_id_numbers("會員 A123456789 您好")
        self.assertNotIn("A123456789", hidden)
        self.assertIn("**********", hidden)

    def test_ordinary_text_is_left_alone(self):
        text = "2026/12/26 18:00 羽球場 3 號 統一編號 92777268"
        self.assertEqual(book_court.hide_id_numbers(text), text)


class BrowserClosedTest(unittest.TestCase):
    def test_a_closed_window_is_recognised(self):
        self.assertTrue(book_court.browser_was_closed(NoSuchWindowException("gone")))
        self.assertTrue(book_court.browser_was_closed(WebDriverException("disconnected: not connected")))

    def test_other_errors_are_not_a_closed_window(self):
        self.assertFalse(book_court.browser_was_closed(WebDriverException("element not found")))


class AddressesTest(unittest.TestCase):
    def test_both_addresses_are_for_the_badminton_courts(self):
        self.assertTrue(book_court.NOTICE_URL.endswith("PT=1"))
        self.assertTrue(book_court.BOOKING_URL.endswith("PT=1"))


if __name__ == "__main__":
    unittest.main()
