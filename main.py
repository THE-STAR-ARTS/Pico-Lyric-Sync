# PROGRAMMED BY CRAIG KANYASA 

# You will need a Raspberry Pi Pico, an 1.4inch 128x64 OLED screen , some wires and a breadboard to make this work 

# Contributions are are welcome

#                                        ENJOY                       

import time # importing utime or time same thing choose one 
import utime
from machine import Pin, SoftI2C
import ssd1306  # make sure that this specific driver is copied into your Pico 
import machine  
import uasyncio # Asyncio is an option if you want to get more things running at the same time. If you reading this and have an idea on how asyncio can be used in this program lets talk

#---------------------------------------------------Declarations and Initializing--------------------------------------------------------------------------------------------------------- 

i2c = SoftI2C(scl=Pin(5), sda=Pin(4)) # my screen is 12C therefore if yours is I2C too then make sure you match the pins you use  

oled_width = 128
oled_height = 64

oled = ssd1306.SSD1306_I2C(oled_width, oled_height, i2c)
led = machine.Pin("LED" , machine.Pin.OUT)
WIDTH = 16
LINES_PER_PAGE = 2

# function will blink the pico onboard LED
def blink():
    global led
    for _ in range(3):
        led.value(1)
        utime.sleep(0.2)
        led.value(0)

# function will display the first screen and you can edit it to match how you may like it 
def logo_screen():
    for index in range(34):
        oled.text("STARRR", 36, 32)
       
        oled.text("THE" , -31 + index , 32) 
                                                
        
        oled.text("ARTS", 127 - index , 32) # the function call oled.text("" , x , y) wherby x are pixels wide and y are pixels high
        oled.show()                         # every instance of oled.text() should be followed by oled.show to make it work this applies to the other drawing fuctions like oled.fill()
        oled.fill(0)                        # use this to clear the screen
        time.sleep_ms(5)

#The function wrap_line is a greedy algorithm it will identify any lyrics sentences with more than 16 characters and cut it 
def wrap_line(text, width=16):
    words = text.split()
    lines = []
    cur = ""
    for word in words:
        if len(word) > width:
            if cur:
                lines.append(cur)
                cur = ""
            while len(word) > width:
                lines.append(word[:width])
                word = word[width:]
            cur = word
            continue
        if not cur:
            cur = word
        elif len(cur) + 1 + len(word) <= width:
            cur += " " + word
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines

# this function s purpose is to calculate a centre position in terms of width of your textline
def center_text(s, y):
    # 8px per char, 128 wide
    x = max(0, (128 - len(s) * 8) // 2)
    oled.text(s, x, y)

# this function is designed to create a new page for lyric sentences with characters that make more than 2 lines for the screen
def paginate(wrapped, per_page=2):
    pages = []
    for i in range(0, len(wrapped), per_page):
        pages.append(wrapped[i:i+per_page])
    return pages

#this function reads from the lyrics textfile. It organises the sentence to match the logic by parsing the sentence and extracting the data needed
def parse_song(filename):
    meta = {}
    lyrics = []
    with open(filename) as f:
        for raw in f:
            line = raw.strip()
            if not line:
                continue
            if line.startswith("#"):
                key, val = line[1:].split(":", 1)
                meta[key] = val.strip()
                continue
            if line.startswith("["):
                ts = line[1:9]  # 00:05.00
                mins = int(ts[0:2]); secs = int(ts[3:5]); cent = int(ts[6:8])
                time_ms = (mins*60 + secs)*1000 + cent*10
                text = line[10:].strip()
                wrapped = wrap_line(text, WIDTH)
                pages = paginate(wrapped, LINES_PER_PAGE)
                lyrics.append((time_ms, pages, text))
    return meta, lyrics
        
#this function has the logic on displaying the actual lyrics on the screen
def draw_lyrics_screen(now_ms, current_idx, page_idx, length):
    oled.fill(0)
    # Top bar
    # oled.text(meta.get("TITLE","")[:10], 0, 0)
    cur_s = now_ms // 1000
    center_text(f"{cur_s//60:02d}:{cur_s%60:02d}", 55)
    # # Progress bar
    # if length > 0:
    #     prog = int(128 * now_ms / length)
    #     oled.fill_rect(0, 10, prog, 2, 1)
    # Current lyric
    _, pages, _ = lyrics[current_idx]
    page = pages[page_idx]
    y = 16
    for l in page:
        oled.text(l, 0, y)
        y += 10
    # # Next lyric
    # if current_idx + 1 < len(lyrics):
    #     next_text = lyrics[current_idx+1][2][:14]
    #     oled.text("> " + next_text, 0, 54)
    oled.show()

#this function displays the countdown menu
def draw_countdown_num(n):
    oled.fill(0)
    # Title still visible on top during countdown
    center_text(meta.get("TITLE","")[:16], 0)            # centre_text(s , y) where s is the string character or variable and y is the position in terms of length of your desired textline
    center_text("- " + meta.get("ARTIST","")[:12] + " -", 12)
    # Big number in middle - draw with double size trick
    # We draw text, then draw it again 1px offset to make it bolder
    s = str(n)
    x = (128 - len(s) * 8) // 2
    oled.text(s, x, 32)
    oled.text(s, x+1, 32)
    oled.text(s, x, 33)
    # Bottom hint
    center_text("GET READY", 54)
    oled.show()

#this function displays the Song information Menu 
def draw_splash():
    oled.fill(0)
    center_text(meta.get("TITLE","UNKNOWN")[:16], 12)
    center_text("- " + meta.get("ARTIST","")[:14] + " -", 26)
    center_text(f"Length: {meta.get('LENGTH','?')}s", 42)
    oled.show()

#this function displays the last menu screen
def draw_end_screen():
    oled.fill(0)
    center_text("SONG ENDED", 12)
    center_text(meta.get("TITLE","")[:16], 27)
    center_text("Thanks for", 42)
    center_text("listening!", 50)
    oled.show()


#------------------------------------------------------Main Program-----------------------------------------------------------------------

logo_screen()    
time.sleep(1)

meta, lyrics = parse_song("LyricsTextFile.txt") #Function call for parse_song and initialisation of variables meta and lyrics
length = int(meta.get("LENGTH", 0)) * 1000 #self explanotory but kana usingazivi hako code then basically getting the length of the song from text file
draw_splash() # basic stuff draw_splash has been defined as a function in this code
time.sleep(4) # basic stuff here . If you will be editing this out be reminded time.sleep() will cause the microcontroller to pause everything for a maximum of the time you set

#this loop is for the countdown menu 
for n in [3, 2, 1, 0]:
    draw_countdown_num(n)
    blink()
    time.sleep(1)

# After countdown this code starts a timer to manage the output of your lyric in accordance to timestamps in your text file
start = time.ticks_ms()
last_draw = (-1, -1)  # cache to avoid flicker. you want to avoid flickers they make the screen look ugly

#The best loop
while True:
    now = time.ticks_diff(time.ticks_ms(), start)
    #self explanotory 
    if now >= length and length > 0:
        break

    # Finding the current lyric
    idx = 0
    for i, (t, _, _) in enumerate(lyrics):
        if t <= now:
            idx = i
        else:
            break

    # For longer lyrics filling more than 2 pages as discussed need to be paged therfore this part is the logic
    cur_time = lyrics[idx][0]
    next_time = lyrics[idx+1][0] if idx+1 < len(lyrics) else length
    duration = next_time - cur_time
    num_pages = len(lyrics[idx][1])
    if num_pages > 1 and duration > 0:
        elapsed = now - cur_time
        page_idx = int(elapsed / duration * num_pages)
        if page_idx >= num_pages:
            page_idx = num_pages - 1
    else:
        page_idx = 0

    if (idx, page_idx) != last_draw:
        draw_lyrics_screen(now, idx, page_idx, length)
        last_draw = (idx, page_idx)

    time.sleep_ms(50)

draw_end_screen()
time.sleep(5)


#-------------------------------- For more explanations on specific parts of this code check out the README file or ask me directly-----------------------------
# Follow the exact format in the LyricsTextFile.txt file otherwise the program will not work, download a .LRC file of your song and copy paste the Lyrics into the text file
#--------------------------------------------------------THE STAR ARTS------------------------------------------------------------------------