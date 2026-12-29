def wifi_connect(ssid, password):
    import network

    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)

    if not wlan.isconnected():
        print('Pripajam sa na WiFi:', ssid)
        try:
            wlan.connect(ssid, password)
        except Exception as e:
            print('Chyba pri starte WiFi:', e)
    else:
        print('Uz pripojene:', wlan.ifconfig())

    return wlan
    if wlan.isconnected():
        mqtt_connected = False   # prinúti MQTT reconnect

#spustenie
wlan = wifi_connect('TP-Link_0454_2,4','martinko1505pavlicko78')

#wlan = wifi_connect('Martins_Galaxy_S23','mqrtinko')         
