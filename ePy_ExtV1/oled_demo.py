# SSD1306 OLED 二層選單 Demo (ePy 擴充板)
# 本範例示範如何在 ePy 擴充板上使用 SSD1306 OLED 顯示二層選單，
# 並以上下左右按鍵操作選單。選單狀態以 dict 記錄。
# 只顯示英文，程式以 function 為主，註解皆為中文。
# 
# 硬體前提：
# - OLED 連接 I2C0 (預設地址 0x3c)
# - 按鍵分別接 上(P24) 下(P8) 左(P6) 右(P7)
#
# 初始化方式：
# from machine import I2C, Pin
# import ssd1306
# i2c0 = I2C(0, I2C.MASTER, baudrate=100000)
# oled = ssd1306.SSD1306_I2C(128, 64, i2c0)

import utime
from machine import I2C, Pin
import ssd1306
from htu21d import HTU21D
import ujson

# 若要啟用 Discord Webhook 發送，請在此填入你的 webhook URL（例如
# https://discord.com/api/webhooks/...）。如果開發板沒有網路或沒有
# urequests 模組，send_discord_webhook() 會安全失敗並回傳 False。
DISCORD_WEBHOOK_URL = ''


# 選單結構 (二層，每層四選項)
MENU = {
    'main': ['Option 1', 'Option 2', 'Option 3', 'Option 4'],
    'sub': {
        0: ['A1', 'A2', 'A3', 'A4'],
        1: ['B1', 'B2', 'B3', 'B4'],
        2: ['C1', 'C2', 'C3', 'C4'],
        3: ['D1', 'D2', 'D3', 'D4']
    }
}

# 選單狀態 (用 dict 記錄)
menu_state = {
    'layer': 0,      # 0:主選單, 1:子選單
    'main_idx': 0,  # 主選單選項
    'sub_idx': 0    # 子選單選項
}

# 按鍵初始化 (上/下/左/右)
KEY_UP = Pin(24, Pin.IN, Pin.PULL_UP)
KEY_DOWN = Pin(8, Pin.IN, Pin.PULL_UP)
KEY_LEFT = Pin(6, Pin.IN, Pin.PULL_UP)
KEY_RIGHT = Pin(7, Pin.IN, Pin.PULL_UP)

# OLED 初始化
I2C0 = I2C(0, I2C.MASTER, baudrate=100000)
oled = ssd1306.SSD1306_I2C(128, 64, I2C0)

# 顯示選單 (反白表示選到的選項)
def show_menu():
    oled.fill(0)
    if menu_state['layer'] == 0:
        # 主選單
        for i, item in enumerate(MENU['main']):
            y = 8 + i * 14
            if i == menu_state['main_idx']:
                # 反白
                oled.fill_rect(0, y, 128, 12, 1)
                oled.text(item, 4, y+2, 0)
            else:
                oled.text(item, 4, y+2, 1)
    else:
        # 子選單
        sub_items = MENU['sub'][menu_state['main_idx']]
        for i, item in enumerate(sub_items):
            y = 8 + i * 14
            if i == menu_state['sub_idx']:
                oled.fill_rect(0, y, 128, 12, 1)
                oled.text(item, 4, y+2, 0)
            else:
                oled.text(item, 4, y+2, 1)
    oled.show()

# 按鍵掃描 (回傳按下的鍵名)
def scan_key():
    if KEY_UP.value() == 0:
        return 'UP'
    if KEY_DOWN.value() == 0:
        return 'DOWN'
    if KEY_LEFT.value() == 0:
        return 'LEFT'
    if KEY_RIGHT.value() == 0:
        return 'RIGHT'
    return None

# 主迴圈 demo
# 按鍵說明：UP/DOWN 移動選項，LEFT 選定進入下一層，RIGHT 返回上一層
def demo():
    show_menu()
    while True:
        key = scan_key()
        if key:
            if menu_state['layer'] == 0:
                if key == 'UP':
                    menu_state['main_idx'] = (menu_state['main_idx'] - 1) % 4
                elif key == 'DOWN':
                    menu_state['main_idx'] = (menu_state['main_idx'] + 1) % 4
                elif key == 'LEFT':
                    menu_state['layer'] = 1
                    menu_state['sub_idx'] = 0
                # 主選單不處理 RIGHT
            else:
                if key == 'UP':
                    menu_state['sub_idx'] = (menu_state['sub_idx'] - 1) % 4
                elif key == 'DOWN':
                    menu_state['sub_idx'] = (menu_state['sub_idx'] + 1) % 4
                elif key == 'RIGHT':
                    menu_state['layer'] = 0
                # 子選單不處理 LEFT
            show_menu()
            # 防止重複觸發
            utime.sleep_ms(200)

def show_temperature_humidity():
    """
    顯示溫溼度到 OLED 的簡單範例。
    使用 lib/htu21d.py 的 HTU21D 類別透過 I2C 讀取溫度與濕度，
    每 2 秒更新一次顯示。若讀取失敗會顯示錯誤訊息。
    """
    # 建立 HTU21D 感測器物件（使用已初始化的 I2C0）
    sensor = HTU21D(I2C0)
    oled.fill(0)
    oled.text('HTU21D init...', 0, 0, 1)
    oled.show()
    utime.sleep_ms(500)
    # 發送到 Discord 的間隔 (毫秒)，預設 60 秒
    send_interval_ms = 60000
    last_send = utime.ticks_ms() - send_interval_ms
    while True:
        try:
            temp = sensor.readTemperatureData()
            hum = sensor.readHumidityData()
        except Exception:
            temp = None
            hum = None

        oled.fill(0)
        if temp is None or hum is None or temp == -255 or hum == -255:
            oled.text('HTU21D Error', 0, 0, 1)
            oled.text('Check wiring', 0, 16, 1)
        else:
            # 嘗試使用一位小數格式化，若不支援則退回整數顯示
            try:
                t_str = '{:.1f} C'.format(temp)
                h_str = '{:.1f} %'.format(hum)
            except Exception:
                t_str = '{} C'.format(int(temp))
                h_str = '{} %'.format(int(hum))
            oled.text('Temp: {}'.format(t_str), 0, 0, 1)
            oled.text('Hum : {}'.format(h_str), 0, 16, 1)
        oled.show()
        # 嘗試每隔一段時間發送到 Discord（如果已設定 webhook）
        try:
            if DISCORD_WEBHOOK_URL:
                if utime.ticks_diff(utime.ticks_ms(), last_send) >= send_interval_ms:
                    # 只有在成功讀到資料時才發送
                    if temp is not None and hum is not None and temp != -255 and hum != -255:
                        send_discord_webhook(DISCORD_WEBHOOK_URL, temp, hum)
                    last_send = utime.ticks_ms()
        except Exception:
            # 網路或模組在板上可能不存在，忽略此類錯誤
            pass

        # 每 2 秒更新一次顯示
        utime.sleep_ms(2000)


# 若直接執行本檔案則啟動溫溼度顯示範例
if __name__ == '__main__':
    show_temperature_humidity()


def send_discord_webhook(url, temp, hum):
    """
    使用 HTTP POST 將簡短文字訊息傳到 Discord Webhook。
    需要 MicroPython 的 urequests 與 ujson（兩者可能在某些固件中不存在）。
    回傳 True 表示成功；False 表示失敗或模組不存在。
    """
    try:
        import urequests
    except Exception:
        # 開發板上沒有 urequests 時安全失敗
        return False

    try:
        payload = {'content': 'Temp: {} C\nHum: {} %'.format('%.1f' % temp if isinstance(temp, float) else temp, '%.1f' % hum if isinstance(hum, float) else hum)}
        headers = {'Content-Type': 'application/json'}
        body = ujson.dumps(payload)
        # 發送 POST
        resp = urequests.post(url, data=body, headers=headers)
        # 嘗試讀取與關閉回應，釋放資源
        try:
            resp_text = resp.text
        except Exception:
            resp_text = None
        try:
            resp.close()
        except Exception:
            pass
        return True
    except Exception:
        return False
