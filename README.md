![selenium_sports 首圖](docs/banner.svg)

# selenium_sports

> **English summary.** Opens the badminton court booking page of the Yangmei sports centre in your default browser at 09:00 every Saturday and Sunday, scheduled with Windows Task Scheduler, so you do not have to remember the time or look for the link. It only opens the page. Logging in, choosing a court and paying are done by you.

每週六、週日早上九點，用你平常的瀏覽器把楊梅運動中心的羽球場預約頁打開，讓你不用記時間、不用找網址。

> 程式只負責「準時把頁面開好」。登入、選場地、付款都由你本人做，程式不控制瀏覽器，也不碰帳號密碼。

## 它做了什麼

![每週六、週日早上九點](docs/steps.svg)

| 步驟 | 誰做 | 說明 |
| :-: | --- | --- |
| 1 | 電腦 | Windows 工作排程器在每週六、週日 09:00 執行 `open_booking.py`。 |
| 2 | 程式 | 用這台電腦的預設瀏覽器打開「羽球場使用須知」頁，效果跟點書籤一樣。 |
| 3 | 你 | 勾同意、按確認，登入（身分證字號、密碼、「我是真人」驗證）。 |
| 4 | 你 | 選日期、時段、場地，並在 10 分鐘內刷卡。 |

### 為什麼是週六、週日

網站只開放預約隔天起算 7 天內的場地。想打下週六的球，最早要到這個週六才訂得到；下週日的則是這個週日。

| 哪一天開頁面 | 那天最遠能訂到 | 要訂的 |
| --- | --- | --- |
| 週六 09:00 | 下週六 | 下週六下午，連續兩小時 |
| 週日 09:00 | 下週日 | 下週日下午，連續兩小時 |

場地以一小時為單位，連續兩小時要訂同一面場地相鄰的兩個時段。

### 為什麼不讓程式自己登入

登入頁有 Cloudflare 的「我是真人」驗證，這是場館用來擋機器人的。由 Selenium 開出來的 Chrome 會被它認出來，在裡面怎麼操作都過不了，這支程式也不會想辦法繞過它。

用你平常的瀏覽器就沒有這個問題，所以改成現在的做法。帳號密碼請讓瀏覽器記住（登入時按「儲存密碼」），不要另外存成文字檔。

## 在家裡的電腦安裝

這個 repo 裡沒有任何東西綁在某一台電腦上，`git clone` 下來就能用。在要用來訂場的那台 Windows 電腦上做一次：

```powershell
# 1. Get the code (sign in to GitHub in the window that pops up; the repository is private)
git clone https://github.com/Ga1ou/selenium_sports.git

# 2. Go into the folder
cd selenium_sports

# 3. Register the Saturday and Sunday 09:00 task
powershell -ExecutionPolicy Bypass -File register_weekly_task.ps1
```

| 做完之後 | 怎麼確認 |
| --- | --- |
| 排程有沒有註冊成功 | 指令最後會印出 `Registered 'open_badminton_booking': every Saturday and Sunday at 09:00.` |
| 頁面開不開得出來 | 執行 `python open_booking.py`，或在「工作排程器」裡對 `open_badminton_booking` 按「執行」 |
| 帳號密碼 | 第一次登入時讓瀏覽器儲存，之後會自動帶入 |

- 那台電腦沒裝 Python 也可以：註冊指令找不到 Python 時，會改成直接叫 Windows 開網頁，只是不會寫紀錄檔。
- 資料夾之後不要搬走或改名，排程記的是註冊當時的路徑。搬了就再執行一次第 3 步。
- 程式更新之後，在資料夾裡執行 `git pull` 就會拿到新版，排程不用重新註冊。
- 公司電腦上的排程已經移除（2026-12-02），避免週一上班時跳出補開的頁面。

## 需求

- Windows
- Git（用來 `git clone`）
- 平常用的瀏覽器（設成這台電腦的預設瀏覽器）
- Python 3（建議裝，沒有也能用，見上面）

`open_booking.py` 只用 Python 內建的功能，不用另外安裝套件。

## 安裝與執行

```powershell
# Open the booking page right now
python open_booking.py
```

### 每週六、週日 09:00 自動開

```powershell
# Register a scheduled task: every Saturday and Sunday at 09:00
powershell -ExecutionPolicy Bypass -File register_weekly_task.ps1

# Pick another time or day
powershell -ExecutionPolicy Bypass -File register_weekly_task.ps1 -Time 00:01
powershell -ExecutionPolicy Bypass -File register_weekly_task.ps1 -Day Monday -Time 20:00

# Remove the scheduled task
powershell -ExecutionPolicy Bypass -File register_weekly_task.ps1 -Remove
```

- 排程用登入中的使用者執行，頁面會出現在你自己的瀏覽器。
- 排定的時間電腦沒開，下次開機登入後會補開。
- 電腦要開著、而且你已經登入 Windows，頁面才會跳出來。螢幕鎖定時頁面會在背景開好，解鎖後就看得到。
- 每次執行的紀錄寫在 `logs/open_booking.log`，`logs/` 不會進 git。

## 這個網站的規定

出自網站的「場地預約須知」，用之前請自己再看一次：

- 預約成功後要在 10 分鐘內刷卡付款，付款完成才算預約成功。
- 使用日的前 2 日以前可以線上取消；當日取消，或沒取消就去辦退費，記黑名單 1 次，滿 3 次停權 180 天。
- 網站提醒不要同時開 2 個以上的頁面登入或預約。

## 之前的腳本

兩支舊腳本都留著，但都過不了登入頁的驗證，現在不建議用：

| 檔案 | 說明 |
| --- | --- |
| `book_court.py` | 用 Selenium 開 Chrome，自動按掉提示視窗、勾同意，停在登入頁等人登入。要先 `pip install -r requirements.txt`。 |
| `legacy/amber_bull_builder.py` | 最早的版本，原樣保留。寫死了 Linux 的 Chrome 路徑，在 Windows 上跑不起來。 |

## 現況

記錄日期：2026-12-02

已經實際跑過、確認可以的：

- `open_booking.py` 能在預設瀏覽器打開預約頁。
- 排程在公司電腦上註冊並手動觸發過，頁面有開出來，紀錄檔有寫入；有 Python 和沒有 Python 兩種方式都試過。之後已從公司電腦移除。
- `book_court.py` 能走到登入頁（按掉 4 個提示視窗、勾同意、按確認）。

登入後看到的（2026-12-02 週三，使用者本人登入後的畫面）：

- 流程是四步：登入會員資訊 → 選擇場地日期 → 確認預約資訊 → 完成網路預約。
- 月曆上可以預約的是 12/03 到 12/09，也就是隔天起算 7 天。當時是上午 11 點多，12/09 已經開放，所以新的一天在上午 11 點前就放出來了。

還沒有確認的：

- 新的一天是幾點開放出來的（午夜，或其他時間）。

- 在家裡的電腦上 `git clone` 之後的整個安裝過程，以及排程在週六 09:00 自己觸發的那一次。
- 09:00 夠不夠早。新的一天如果是午夜就放出來，熱門的下午時段到早上可能已經被訂走，那就要把時間改早（`-Time 00:01`）。

## 測試

```bash
# Run the tests (no browser is opened)
python -m unittest discover -s tests -v
```

`tests/test_book_court.py` 會匯入 Selenium，所以跑全部測試前要先 `pip install -r requirements.txt`。

## 檔案

```text
.
├── README.md
├── open_booking.py             準時開預約頁（現在用這支）
├── register_weekly_task.ps1    註冊每週六、週日 09:00 的排程
├── book_court.py               Selenium 版，停在登入頁
├── requirements.txt            book_court.py 需要的套件
├── .gitignore
├── docs
│   ├── banner.svg
│   └── steps.svg
├── legacy
│   └── amber_bull_builder.py   最早的版本
└── tests
    ├── test_open_booking.py
    └── test_book_court.py
```
