"""Tests for open_booking.py. No browser is opened: the call to the browser is replaced.

Run them from the project folder:
    python -m unittest discover -s tests -v
"""
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import open_booking


class OpenBookingPageTest(unittest.TestCase):
    def test_the_badminton_notice_page_is_handed_to_the_browser(self):
        with mock.patch("webbrowser.open", return_value=True) as browser:
            self.assertTrue(open_booking.open_booking_page())
        browser.assert_called_once_with(open_booking.BOOKING_URL, new=2)

    def test_a_browser_that_cannot_be_started_is_reported(self):
        with mock.patch("webbrowser.open", return_value=False):
            with self.assertLogs("open_booking", level="ERROR"):
                self.assertFalse(open_booking.open_booking_page())

    def test_the_address_is_the_badminton_page_of_the_booking_site(self):
        self.assertTrue(open_booking.BOOKING_URL.startswith("https://bwd.xuanen.com.tw/"))
        self.assertIn("booking_before", open_booking.BOOKING_URL)
        self.assertTrue(open_booking.BOOKING_URL.endswith("PT=1"))


if __name__ == "__main__":
    unittest.main()
