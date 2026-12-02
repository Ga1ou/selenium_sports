# selenium_sports

用 Python 和 Selenium 打開楊梅運動中心的羽球場預約網站，自動按掉提示視窗、勾選同意須知，停在登入頁等你登入，登入後帶你到訂場頁。

> 程式不會輸入身分證字號和密碼，不會碰登入頁的「我是真人」驗證，也不會付款。這三件事都由你本人在 Chrome 視窗做。

## 它做了什麼

![執行流程](docs/flow.svg)

| 步驟 | 誰做 | 說明 |
| :-: | --- | --- |
| 1 | 程式 | 打開「羽球場使用須知」頁，把跳出來的提示視窗一個一個按掉（有幾個按幾個）。 |
| 2 | 程式 | 勾「我已詳細閱讀，瞭解且同意接受以上內容」，按確認。 |
| 3 | 你 | 在 Chrome 視窗輸入身分證字號、密碼，通過「我是真人」驗證後登入。程式最長等 300 秒。 |
| 4 | 你 | 程式打開訂場頁後就停下來。日期、時段、場地由你自己選，並在 10 分鐘內刷卡。 |

登入之後，程式會把訂場頁存一份到 `logs/booking_page.html`（身分證字號會先遮掉）。這一份是為了之後把「自動選日期、時段、場地」寫出來用的，見下面「現況」。

## 需求

- Python 3
- Selenium 4.6 以上
- Google Chrome

## 安裝與執行

```bash
# Install Selenium
pip install -r requirements.txt
```

```powershell
# Open the booking site and wait for you to sign in
python book_court.py

# Wait longer for the sign-in (seconds)
python book_court.py --login-wait 600
```

跑完之後 Chrome 視窗會留著，讓你繼續操作。紀錄寫在 `logs/book_court.log`，`logs/` 不會進 git。

## 現況

記錄日期：2026-12-02

已經實際跑過、確認可以的：

- 打開須知頁，按掉 4 個提示視窗（須知頁 1 個、按確認後 1 個、登入頁 2 個），關掉登入頁的防詐騙訊息框。
- 勾選同意、按確認，進到登入頁。
- 沒有人登入時，等到時限就停下來，不做別的事。

還沒有實際跑過的：

- 登入之後的每一步。登入要本人的帳號密碼，所以「偵測到已登入」「打開訂場頁」「把訂場頁存下來」這三段只照網站的網址規則寫好，沒有驗證過。
- 登入頁有 Cloudflare 的「我是真人」驗證。由 Selenium 開出來的 Chrome 有可能被它擋下來，要實際登入一次才知道。被擋的話這支程式就只能幫到步驟 2，程式不會想辦法繞過這個驗證。

還沒有寫的：

- 自動選日期、時段、場地。要先有 `logs/booking_page.html` 才知道頁面長什麼樣子。

## 這個網站的規定

出自網站的「場地預約須知」，用之前請自己再看一次：

- 預約成功後要在 10 分鐘內刷卡付款，付款完成才算預約成功。
- 使用日的前 2 日以前可以線上取消；當日取消，或沒取消就去辦退費，記黑名單 1 次，滿 3 次停權 180 天。
- 網站提醒不要同時開 2 個以上的頁面登入或預約。

## 測試

```bash
# Run the tests (no browser needed)
python -m unittest discover -s tests -v
```

## 檔案

```text
.
├── README.md
├── book_court.py
├── requirements.txt
├── .gitignore
├── docs
│   └── flow.svg
└── tests
    └── test_book_court.py
```
