## 快速導引（給 AI 開發助理）

以下指示專為 ePy_Basic 專案量身打造，目標是讓 AI 代理能立即產出可在 ePy 開發板上運行、且符合專案慣例的程式碼。

- 關鍵檔案
  - `AGENTS.md`：列出 ePy MicroPython 的限制與硬體配接（請優先參考此檔）。
  - `lib/`：放置可直接 import 的硬體驅動，例如 `ssd1306.py`, `htu21d.py`, `mesh_device.py`。
  - `MicroPython_API/`：包含 I2C、UART、TIMER 等 ePy 專用 API 文件，若需硬體細節務必參照。
  - 範例目錄：`led_demo.py`, `ePy_ExtV1/` 下的範例，使用時可當參考實作。

- 必須遵守的語言/平台限制（從 `AGENTS.md`）
  - 不使用 class、decorator、generator、async/await、lambda。
  - 不使用 f-string，請用 `string.format()`。
  - 沒有標準模組：用 `utime` 代替 `time`、`_thread` 代替 `threading`、`ujson` 代替 `json`、`ure` 代替 `re`、`uqueue` 代替 `queue`。
  - I/O 與 bytes：UART read/write 必須以 bytes 操作（例如 `uart.write(b"...")`），不要使用字串的 encode/decode。
  - 不使用中斷：採 polling（例如 `utime.ticks_ms()`）處理定時邏輯。

- 專案慣例（產出程式時遵循）
  - 代碼以 function 為主、每個檔案直接以可呼叫的函式實作範例；註解使用中文並說明用途與參數。
  - 變更應維持 PEP8 風格（縮排、命名），但以 MicroPython 可用語法為優先。
  - 直接 import `lib/` 下的模組（不需調整 sys.path）。
  - 若需操作 OLED、HTU21D 或 Mesh，使用現有模組：示例 `from lib import ssd1306` 或 `import htu21d`。

- 範例片段（可複製貼上至範例檔）
  - UART bytes 寫入範例：
    - 使用 `from MicroPython_API.UART import ...`（視專案 API 文件）或直接呼叫硬體 API，並以 bytes 傳輸：
      - `uart.write(b"AT+CMD\r\n")`。
  - Polling 範例（計時）：
    - 使用 `import utime` 與 `utime.ticks_ms()` 來做非阻塞的時間判斷。

- 執行與測試流程（可被 AI 提醒）
  - 本專案不建構模擬測試環境；程式需被上傳並在真實 ePy 板上執行驗證。
  - 若要修改範例，將檔案放到開發板（或將內容貼到板上執行環境），再在實機上觀察輸出/硬體行為。

- 寫作與回報要求
  - 生成的程式請在檔頭加上 1–2 行中文註解，說明用途與執行方式。
  - 若修改硬體腳位或採用新的硬體外設，請在 PR/回覆中註明受影響的檔案與引用的 `MicroPython_API/*.md`。

如果此檔案已存在，請合併 `AGENTS.md` 中的限制而非覆寫；若有不確定的硬體細節，向使用者請求板子型號與接線圖。

---
請檢閱這份指示檔，告訴我是否要把某些範例改成更具體的 code-snippet，或要把常用命令加入（例如你在上傳到板子時使用的工具與步驟）。
