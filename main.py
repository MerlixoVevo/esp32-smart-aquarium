#vsetky potrebne importy
from machine import Pin, SPI, ADC
from lib.display_driver import EPD
import onewire, ds18x20, ds1302, time, framebuf, urequests
from modules.framebuf_functions import draw_status_screen, draw_warning_screen, draw_warning_footer,FOOTER_H,IMG, IMG_bad
from modules.alarm import Alarm
from modules.water_change import set_water_change_date, load_water_change_date, sync_time_with_ntp
from umqtt.robust import MQTTClient
from modules.sensors import read_teplota,read_cistota, read_hlbka, read_kvapka
import json

# SPI nastavenie displeja
spi = SPI(
    2,
    baudrate=2_000_000,
    polarity=0,
    phase=0,
    sck=Pin(18),
    mosi=Pin(23)
)

cs   = Pin(5)
dc   = Pin(16)
rst  = Pin(17)
busy = Pin(22)

# inicializacia displeja 
epd = EPD(spi, cs, dc, rst, busy)
epd.init()

# veľkosť framebufferu
buffer_size = (epd.EPD_WIDTH // 8) * epd.EPD_HEIGHT

#nastavenie jednotlivych obrazoviek displeja
buf = bytearray((epd.EPD_WIDTH // 8) * epd.EPD_HEIGHT)
frame = framebuf.FrameBuffer(buf, epd.EPD_WIDTH, epd.EPD_HEIGHT, framebuf.MONO_HLSB)

WIDTH  = epd.EPD_WIDTH
HEIGHT = epd.EPD_HEIGHT

warning_buf = bytearray((epd.EPD_WIDTH // 8) * epd.EPD_HEIGHT)
warningFb = framebuf.FrameBuffer(warning_buf, epd.EPD_WIDTH, epd.EPD_HEIGHT, framebuf.MONO_HLSB)

warning_buf_footer = bytearray((epd.EPD_WIDTH // 8) * FOOTER_H)
warning_foot = framebuf.FrameBuffer(warning_buf_footer, epd.EPD_WIDTH, FOOTER_H, framebuf.MONO_HLSB)

#inicializacia senzorov
teplota_pin = Pin(13) 
teplota_sensor = ds18x20.DS18X20(onewire.OneWire(teplota_pin))

roms = teplota_sensor.scan()
if roms:
    teplota_rom = roms[0] #scan vrati pole zo zbernice, kde su hodnoty vsetkych teplomerov, kedze mame len 1 tak dame rovno prvy prvok
else:
    teplota_rom = None   

hlbka = ADC(Pin(33))
hlbka.atten(ADC.ATTN_11DB)
hlbka.width(ADC.WIDTH_12BIT)

kvapka = Pin(32, Pin.IN)

buzzer = Pin(21, Pin.OUT) #bzuciak
alarm = Alarm(buzzer)

turbidity = ADC(Pin(35)) #turbidity senzor
turbidity.atten(ADC.ATTN_11DB)
turbidity.width(ADC.WIDTH_12BIT)

ds = ds1302.DS1302(Pin(25),Pin(26),Pin(27)) #(clk, dio, cs) rtc

button = Pin(19, Pin.IN, Pin.PULL_UP)

#nastavenie mqtt klienta

client = MQTTClient(client_id="MartinHricisin", server="mylearning.spseke.sk",user="student",password="Inv2023-2024")
mqtt_connected = False

#vykreslenie obrazovky
warningFb.fill(1)
draw_warning_screen(warningFb,WIDTH,HEIGHT)                                        

warning_foot.fill(1)
draw_warning_footer(warning_foot,WIDTH, HEIGHT)



#prememnne pre pracu so stavmi tlacidla, ohrievania, svetiel
click = False
needs_refresh = False
last_light_state = None
last_heater_state = None
next_water_change = None

    
# nacitanie ulozeneho datumu pri starte
next_water_change = load_water_change_date()
needs_refresh = False

#hodnoty pre rozhodnovanie kedy sa refreshne displej
last_refresh = 0
REFRESH_INTERVAL = 10_000  # ms
last_temp_value = "--"    
while True:
    
    
    
    temp_value = read_teplota(teplota_sensor, teplota_rom)
    '''
    if last_temp_value == "--" and temp_value != "--":
        last_temp_value = temp_value
        needs_refresh = True
        '''
    hlbka_hodnota = read_hlbka(hlbka)
    print(hlbka_hodnota)
    kvapka_hodnota = read_kvapka(kvapka)
    
    turbidity_value = read_cistota(turbidity)
    

    now = time.ticks_ms()
    
    
    if button.value() == 0:   

        press_start = now

        while button.value() == 0:
            time.sleep_ms(10)   

        duration = time.ticks_diff(time.ticks_ms(), press_start)

        if duration < 1000:
            click = True
        else:
            sync_time_with_ntp(ds)
            next_water_change = set_water_change_date(ds)
            needs_refresh = True
    
    
    
    data = {
    "day": ds.day(),
    "month": ds.month(),
    "year": ds.year(),
    "hour": ds.hour(),
    "minute": ds.minute(),
    "temp": temp_value,
    "hlbka": hlbka_hodnota,
    "kvapka": kvapka_hodnota,
    "cistota": turbidity_value,
    "next_change": next_water_change if next_water_change else "--"
    }
    
    # ulozime predchadzajuci stav
    prev_warning_mode = alarm.warning_mode
    prev_alarm_active = alarm.alarm_active
    # aktualizacia alarmu
    alarm.update_alarm(kvapka_hodnota)

    # ak pouzivatel klikol na tlacidlo -> potvrdi alarm
    if click:
        alarm.acknowledge()
        click = False

    # spusti buzzer podla warning_mode a casu
    current_hour = ds.hour()
    alarm.handle_buzzer(current_hour)

    # data pre displej
    warning_mode = alarm.warning_mode
    alarm_active = alarm.alarm_active
    
    # ak sa stav alarmu alebo warning_mode zmenil -> refresh
    if warning_mode != prev_warning_mode or alarm_active != prev_alarm_active:
        needs_refresh = True
    
    
    if needs_refresh:
    
        if warning_mode:
            frame.blit(warningFb, 0, 0)
        else:
            draw_status_screen(frame, WIDTH, HEIGHT, data, IMG, IMG_bad)
            

        if alarm_active:
            frame.blit(warning_foot, 0, HEIGHT-FOOTER_H)

        epd.set_frame_memory(buf, 0, 0, WIDTH, HEIGHT)
        epd.display_frame()
        needs_refresh = False
        
    elif time.ticks_diff(now, last_refresh) >= REFRESH_INTERVAL:
        # pokus o MQTT connect
        if not mqtt_connected:
            try:
                client.connect()
                mqtt_connected = True
                print("MQTT pripojene")
            except Exception as e:
                print("MQTT stale nejde:", e)
        last_refresh = now

        
        
        
    
        sprava = json.dumps({"hladina" : hlbka_hodnota,
                         "kvapka" :	kvapka_hodnota,
                         "teplota" : temp_value,
                         "cistota" : turbidity_value})
        
        if mqtt_connected:
            try:
                client.publish("Akvarium", sprava)
                print("Data odoslane:", sprava)
            except Exception as e:
                print("Chyba pri odosielani:", e)
                mqtt_connected = False
        
        #logika ohrievaca
        ZAPNI_TEPLOTA = 27.5
        VYPNI_TEPLOTA = 28.5
        # logika ohrievaca 
        if isinstance(temp_value, (int, float)):  # len ak je číslo

            # zapni
            if last_heater_state != "on" and temp_value < ZAPNI_TEPLOTA:
                if mqtt_connected:
                    try:
                        client.publish("shellyplugsg3-9070694d625c/command/switch:0", "on")
                        print("Ohrievac zapnuty")
                        last_heater_state = "on"
                    except:
                        mqtt_connected = False

            # vypni
            elif last_heater_state != "off" and temp_value > VYPNI_TEPLOTA:
                if mqtt_connected:
                    try:
                        client.publish("shellyplugsg3-9070694d625c/command/switch:0", "off")
                        print("Ohrievac vypnuty")
                        last_heater_state = "off"
                    except:
                        mqtt_connected = False
    
        #ovladanie osvetlenia
        current_hour = ds.hour()
        #desired_state = "on" if 14 < current_hour < 19 else "off"
        desired_state = "on" if 8 < current_hour < 15 else "off"
        # Publikovat iba ak sa stav zmenil
        if last_light_state != desired_state:
            if mqtt_connected:
                try:
                    client.publish("shellyplugsg3-8cbfea9423cc/command/switch:0", desired_state)
                    last_light_state = desired_state
                except:
                    mqtt_connected = False
                    
        if warning_mode:
            
            frame.blit(warningFb, 0, 0)
        else:
            draw_status_screen(frame, WIDTH, HEIGHT, data, IMG, IMG_bad)
            
            

        if alarm_active:
            
            frame.blit(warning_foot, 0, HEIGHT-FOOTER_H)

        epd.set_frame_memory(buf, 0, 0, WIDTH, HEIGHT)
        epd.display_frame()

    time.sleep_ms(20)