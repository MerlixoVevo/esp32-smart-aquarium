import time
from ds1302 import DS1302
import ntptime


def sync_time_with_ntp(ds):
    import ntptime, time

    try:
        ntptime.settime()  # pokus o sync
        utc_seconds = time.time()
        
        timezone_offset = 2 * 3600 
        local_seconds = utc_seconds + timezone_offset
        
        t = time.localtime(local_seconds)

        ds.date_time((
            t[0], t[1], t[2],
            t[3], t[4], t[5],
            0, 0
        ))

        print("Cas synchronizovany cez NTP")
        return True

    except Exception as e:
        print("NTP nedostupne, pouzivam DS1302:", e)
        return False
    
def set_water_change_date(ds):
    global next_water_change, needs_refresh

    year  = ds.year()
    month = ds.month()
    day   = ds.day()

    import time


    # aktualny datum -> timestamp
    current_tuple = (year, month, day, 0, 0, 0, 0, 0)
    current_ts = time.mktime(current_tuple)

    # +30 dni
    future_ts = current_ts + 30 * 86400
    future = time.localtime(future_ts)

    date_string = "{:04d}-{:02d}-{:02d}".format(
        future[0], future[1], future[2]
    )

    # uloz do flash
    with open("next_change.txt", "w") as f:
        f.write(date_string)

    print("Novy datum ulozeny:", date_string)
    return date_string

def load_water_change_date():
    try:
        with open("next_change.txt", "r") as f:
            date_string = f.read().strip()
            print("Nacital som datum z flash:", date_string)
            return date_string
    except:
        print("Ziadny ulozeny datum")
        return None
    
