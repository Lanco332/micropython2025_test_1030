# 範例：同時控制 ePy 板上三顆 LED 的閃爍行為
# 紅色 LED 每隔 5 秒亮 1 秒
# 綠色 LED 每隔 3 秒亮 2 秒
# 黃色 LED 每隔 1 秒亮 0.5 秒
# 使用說明：將此檔案上傳到 ePy 開發板後，在板上執行 `red_blink.py` 即可。
from utime import ticks_ms, ticks_add, ticks_diff, sleep_ms
from machine import LED, Pin

def main():
    # 建立 LED 物件（常見名稱 'ledr','ledg','ledy'）
    ledr = LED('ledr')
    ledg = LED('ledg')
    ledy = LED('ledy')

    # 週期與亮燈時間（毫秒）
    red_period = 5000
    red_on = 1000
    green_period = 3000
    green_on = 2000
    yellow_period = 1000
    yellow_on = 500

    # 初始化按鈕（上/下），硬體腳位依 ePy 擴充板為例
    btn_up = Pin(Pin.epy.P24, Pin.IN, Pin.PULL_UP)
    btn_down = Pin(Pin.epy.P8, Pin.IN, Pin.PULL_UP)

    # 放大/縮小倍數的限制（避免變成 0 或過大）
    min_on_ms = 50
    max_period_ms = 120000

    now = ticks_ms()
    # 下一次啟動的時間點（初始化為現在，立即觸發一次）
    next_red = now
    next_green = now
    next_yellow = now

    # 記錄各顏色應該維持亮燈到何時
    red_on_until = 0
    green_on_until = 0
    yellow_on_until = 0

    while True:
        now = ticks_ms()

        # 按鈕處理：上鍵 -> 所有時間減少 1 倍（除以 2），下鍵 -> 所有時間增加 1 倍（乘以 2）
        if btn_up.value() == 0:
            # 縮短所有週期與亮燈時間
            red_period = max(100, int(red_period / 2))
            red_on = max(min_on_ms, int(red_on / 2))
            green_period = max(100, int(green_period / 2))
            green_on = max(min_on_ms, int(green_on / 2))
            yellow_period = max(100, int(yellow_period / 2))
            yellow_on = max(min_on_ms, int(yellow_on / 2))
            # 重新安排下一次觸發時間，避免節點錯亂
            next_red = ticks_add(now, red_period)
            next_green = ticks_add(now, green_period)
            next_yellow = ticks_add(now, yellow_period)
            red_on_until = 0
            green_on_until = 0
            yellow_on_until = 0
            print('Speed x0.5 applied: red_period={}, green_period={}, yellow_period={}'.format(red_period, green_period, yellow_period))
            sleep_ms(200)  # 去彈跳
        if btn_down.value() == 0:
            # 延長所有週期與亮燈時間
            red_period = min(max_period_ms, int(red_period * 2))
            red_on = min(red_period, int(red_on * 2))
            green_period = min(max_period_ms, int(green_period * 2))
            green_on = min(green_period, int(green_on * 2))
            yellow_period = min(max_period_ms, int(yellow_period * 2))
            yellow_on = min(yellow_period, int(yellow_on * 2))
            next_red = ticks_add(now, red_period)
            next_green = ticks_add(now, green_period)
            next_yellow = ticks_add(now, yellow_period)
            red_on_until = 0
            green_on_until = 0
            yellow_on_until = 0
            print('Speed x2 applied: red_period={}, green_period={}, yellow_period={}'.format(red_period, green_period, yellow_period))
            sleep_ms(200)  # 去彈跳

        # 處理紅燈：每到 next_red 就把 on_until 設為 now + red_on，並推進 next_red
        if ticks_diff(now, next_red) >= 0:
            red_on_until = ticks_add(now, red_on)
            next_red = ticks_add(next_red, red_period)
        if ticks_diff(red_on_until, now) > 0:
            ledr.on()
        else:
            ledr.off()

        # 處理綠燈
        if ticks_diff(now, next_green) >= 0:
            green_on_until = ticks_add(now, green_on)
            next_green = ticks_add(next_green, green_period)
        if ticks_diff(green_on_until, now) > 0:
            ledg.on()
        else:
            ledg.off()



        # 處理黃燈
        if ticks_diff(now, next_yellow) >= 0:
            yellow_on_until = ticks_add(now, yellow_on)
            next_yellow = ticks_add(next_yellow, yellow_period)
        if ticks_diff(yellow_on_until, now) > 0:
            ledy.on()
        else:
            ledy.off()

        # 稍作休眠減少 CPU 使用
        sleep_ms(50)

if __name__ == '__main__':
    main()
