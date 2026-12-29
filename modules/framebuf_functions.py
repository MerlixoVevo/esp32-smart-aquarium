import framebuf

from writer import Writer
from fonts import font16, font24, font32


def reverse_bits(byte):
    byte = (byte & 0xF0) >> 4 | (byte & 0x0F) << 4
    byte = (byte & 0xCC) >> 2 | (byte & 0x33) << 2
    byte = (byte & 0xAA) >> 1 | (byte & 0x55) << 1
    return byte


# ok ryba 
with open("images/fish_new_good.bin", "rb") as f:
    img_ok_data = bytearray(f.read())

for i in range(len(img_ok_data)):
    img_ok_data[i] = reverse_bits(img_ok_data[i])

IMG = framebuf.FrameBuffer(img_ok_data, 60, 60, framebuf.MONO_HLSB)


# zla ryba 
with open("images/fish_new.bin", "rb") as f:
    img_bad_data = bytearray(f.read())

for i in range(len(img_bad_data)):
    img_bad_data[i] = reverse_bits(img_bad_data[i])

IMG_bad = framebuf.FrameBuffer(img_bad_data, 60, 60, framebuf.MONO_HLSB)

#wifi on 
with open("images/wifi.bin", "rb") as f:
    wifi = bytearray(f.read())

for i in range(len(wifi)):
    wifi[i] = reverse_bits(wifi[i])

IMG_wifi = framebuf.FrameBuffer(wifi, 30, 30, framebuf.MONO_HLSB)

#no wifi 
with open("images/wifi_no.bin", "rb") as f:
    wifi_no = bytearray(f.read())

for i in range(len(wifi_no)):
    wifi_no[i] = reverse_bits(wifi_no[i])

IMG_wifi_no = framebuf.FrameBuffer(wifi_no, 30, 30, framebuf.MONO_HLSB)


#ui konstanty
HEADER_H = 28
FOOTER_H = 35
LINE_H   = 20
WARNING_WIDTH = 96
WARNING_HEIGHT = 148

def draw_status_screen(fb, width, height, data, img_ok, img_bad):
    w16 = Writer(fb, font16)
    w24 = Writer(fb, font24)
    
    w32 = Writer(fb, font32)
    
    fb.fill(1)
    fb.rect(0, 0, width, height, 0)

    # HEADER 
    fb.fill_rect(0, 0, width, HEADER_H, 0)
    #fb.text("STAV AKVARIA", 6, 9, 1)
    
    
    w16.set_textpos(fb, 9, 10)
    w16.printstring("{:02d}:{:02d}".format(
        data["hour"], data["minute"]),invert=False)
    
    w16.set_textpos(fb, 9, 65)
    w16.printstring("{}/{}/{}".format(
        data["day"], data["month"], data["year"]-2000),invert=False)
    
    
    # BODY 
    y = HEADER_H + 6
    
    
    fb.rect(3, y, width-6, 55, 0)
    y += 6
    w16.set_textpos(fb, y, 6)
    w16.printstring("Teplota:",invert=True)
    
    y += 15
    
    w32.set_textpos(fb, y, 32)
    w32.printstring("{}".format(data["temp"]),invert=True)
    w32.printstring(" C",invert=True)
    fb.ellipse(72, y+4, 4, 4, 0) #startovacie body x,y, sirka, vyska, farba

    y += 40
    
    fb.rect(3, y, width-6, 55, 0)
    y += 6
    w16.set_textpos(fb, y, 6) #72-6
    w16.printstring("Cistota:",invert=True)
    y += 15
    
    w32.set_textpos(fb, y, 32) #72-6
    if data["cistota"] < 60:
        w32.printstring("{}% !!!".format(data["cistota"]),invert=True)
        fb.blit(img_bad, 34, 190)
    else:
        w32.printstring("{}% ".format(data["cistota"]),invert=True)
        fb.blit(img_ok, 34, 190)
    y += 35
    
    fb.rect(3, y, width-6, 35, 0)
    y += 6
    
    
    w24.set_textpos(fb, y, 6) #72-6
    
    if data["hlbka"] < 500:
        hlbka_string = "Dolej vodu!"
    else:
        hlbka_string = "Hladina OK"
    
    if data["hlbka"] < 500 or data["cistota"] < 60:
        fb.blit(img_bad, 34, 190)
    else:
        fb.blit(img_ok, 34, 190)
    w24.printstring("{}".format(hlbka_string),invert=True)
    
    y += LINE_H
    from boot import wlan

    if wlan.isconnected():
        fb.blit(IMG_wifi, 90, y+50)
    else:
        fb.blit(IMG_wifi_no, 90, y+50)
    
        
    # FOOTER
    fb.fill_rect(0, height - FOOTER_H, width,FOOTER_H, 0)
    w16.set_textpos(fb, height - 30, 5) #72-6
    w16.printstring("Vymena vody: ".format(data["next_change"]),invert=False)
    w16.set_textpos(fb, height - 15, 30) #72-6
    w16.printstring("{}".format(data["next_change"]),invert=False)
    

def draw_warning_screen(fb, width, height):
    w24 = Writer(fb, font24)
    
    w32 = Writer(fb, font32)
    fb.fill(1)
    fb.rect(0, 0, width, height, 0)
    w32.set_textpos(fb, 120, 15) #72-6
    w32.printstring("POZOR",invert=True)
    
    w24.set_textpos(fb, 150, 15) #72-6
    w24.printstring("Voda na ",invert=True)
    
    w24.set_textpos(fb, 175, 15) #72-6
    w24.printstring("zariadeni",invert=True)
    
    w24.set_textpos(fb, 200, 15) #72-6
    w24.printstring("Ultmte",invert=True)
    
    w24.set_textpos(fb, 220, 15) #72-6
    w24.printstring("tlacidlom",invert=True)
    
    fb.line(10, 110, 64, 20, 0)#lava
    fb.line(64, 20, 118, 110, 0)#prava
    fb.line(10, 110, 118, 110, 0)#spodna
    fb.fill_rect(63, 40, 4, 40, 0)
    
    fb.ellipse(64,90,2,2,0,1)
    
def draw_warning_footer(fb, width, height):
    w16 = Writer(fb, font16)
    fb.fill_rect(0, 0, width,FOOTER_H, 0)
    w16.set_textpos(fb, 4, 5) #72-6
    w16.printstring("VYSUSTE ZARIADENIE!",invert=False)