# ESP32 Smart Aquarium Controller

A MicroPython-based smart aquarium controller built with an ESP32, a 2.9" E-Ink display, MQTT integration (Node-RED & Shelly Plug S Gen3), and leak detection.

Full build guide and wiring instructions are available on Instructables: *soon*

## Features
- **Temperature monitoring & heater control** (DS18B20 + Shelly Plug S Gen3)
- **Automated lighting schedule** (DS1302 RTC backup + Shelly Plug S Gen3)
- **Water level & clarity monitoring** (Water level sensor + DFRobot Turbidity sensor)
- **Leak detection & smart buzzer alarm** (30s beep during the day, 1s beep between 22:00–06:00)
- **2.9" E-Ink display** showing live readings, Wi-Fi status, and next water change reminder
- **MQTT & Node-RED dashboard** support

## Setup
1. Flash **MicroPython** onto your ESP32 (e.g., using Thonny IDE).
2. Edit `boot.py` and enter your Wi-Fi credentials (`YOUR_WIFI_SSID`, `YOUR_WIFI_PASSWORD`).
3. Edit `main.py` and enter your MQTT broker details and Shelly plug topic IDs.
4. Upload all files and folders (`boot.py`, `main.py`, `modules/`, `lib/`, `fonts/`, `images/`) to the ESP32.

*Note: Part of this code was written with the help of AI and can be further simplified or optimized.*
