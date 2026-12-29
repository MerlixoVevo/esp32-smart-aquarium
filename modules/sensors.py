import time

# stavové premenné pre teplomer
last_temp_time = 0
temp_requested = False
temp_request_time = 0
last_temp_value = "--"

TEMP_INTERVAL = 5_000  # 5 sekúnd


def read_teplota(sensor, rom):
    global last_temp_time, temp_requested, temp_request_time, last_temp_value

    if rom is None:
        return last_temp_value

    now = time.ticks_ms()

    # 1. Spustenie konverzie (každých 5 sekúnd)
    if not temp_requested and time.ticks_diff(now, last_temp_time) >= TEMP_INTERVAL:
        try:
            sensor.convert_temp()
            temp_request_time = now
            temp_requested = True
        except Exception as e:
            print("Chyba pri štarte merania:", e)

    # 2. Čítanie výsledku (po minimálne 750ms)
    if temp_requested and time.ticks_diff(now, temp_request_time) >= 750:
        try:
            val = sensor.read_temp(rom)
            if val != 85 and val != 127: 
                # round(val) zaokrúhli, int() odstráni desatinnú nulu .0
                last_temp_value = int(round(val))
        except:
            # Ak nastane chyba, necháme last_temp_value tak, ako bola (nevypadne hodnota)
            pass

        last_temp_time = now
        temp_requested = False

    return last_temp_value

def read_cistota(sensor):
    try:
        max_val = 2300 # hodnota v čistej vode
        min_val = 0 # hodnota v špinavej vode
        value = sensor.read()
        percent = (value - min_val) * 100 / (max_val - min_val)
        percent = max(0, min(100, percent))
        return int(round(percent))
    except:
        return 0 


def read_hlbka(sensor):
    try:
        return sensor.read()
    except:
        return 0
    
def read_kvapka(sensor):
    try:
        return sensor.value()
    except:
        return 0
