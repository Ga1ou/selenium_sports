"""Open the badminton booking page of the Yangmei sports centre in your own browser.

The page opens in the browser you normally use (the default browser of this
computer), the same as clicking a bookmark. The script does not control the
browser: signing in, choosing the court and paying are done by a person.

Scheduled with register_weekly_task.ps1, it works as a reminder that brings the
booking page up at the same time every week.
"""
import argparse
import logging
import os
import sys
import webbrowser

# The notice page comes first on this site: after "I have read and agree" it
# leads to the sign-in page and then to the courts. PT=1 is the badminton courts.
BOOKING_URL = "https://bwd.xuanen.com.tw/wd25.aspx?Module=net_booking&files=booking_before&PT=1"

APP_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_FILE = os.path.join(APP_DIR, "logs", "open_booking.log")

logger = logging.getLogger("open_booking")


def set_up_logging():
    """Log to logs/open_booking.log, and to the console when there is one."""
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    handlers = [logging.FileHandler(LOG_FILE, encoding="utf-8")]
    if sys.stdout is not None:  # pythonw.exe, used by the scheduled task, has no console
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        handlers.append(logging.StreamHandler(sys.stdout))
    logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s",
                        handlers=handlers)


def open_booking_page(url=BOOKING_URL):
    """Ask the default browser to show the page. True when the request was handed over."""
    opened = webbrowser.open(url, new=2)  # new=2: a new tab when the browser is already open
    if opened:
        logger.info("Opened the booking page in the default browser: %s", url)
    else:
        logger.error("Could not hand the page to a browser. Open it yourself: %s", url)
    return opened


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.parse_args()
    set_up_logging()
    return 0 if open_booking_page() else 1


if __name__ == "__main__":
    sys.exit(main())
