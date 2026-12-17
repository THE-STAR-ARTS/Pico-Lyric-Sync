# Pico-Lyric-Sync

Pico-Lyric-Sync 🎵

A MicroPython lyric player for the Raspberry Pi Pico that parses LRC-style timestamped .txt files and displays synchronized song lyrics on a 1.4-inch 128×64 SSD1306 OLED display.

✨ Features

• Animated Startup Splash: Slides in the THE STARRR ARTS logo across the OLED screen on boot.
• Track Metadata & Countdown: Displays the song title, artist, and duration, followed by a 3-2-1-0 visual countdown synced with the Pico's onboard LED.
• Smart Word Wrapping & Auto-Pagination: Uses a greedy wrapping algorithm (16 characters max per line, 2 lines per page) and automatically splits long lyric lines across timed sub-pages based on the gap until the next timestamp.
• Flicker-Free Rendering: Caches the active (lyric_index, page_index) state using utime.ticks_ms() so the OLED only redraws when the text actually changes.

🛠️ Hardware Requirements

• Microcontroller: Raspberry Pi Pico / Pico W (running MicroPython)
• Display: 1.4-inch 128×64 Monochrome OLED (SSD1306 I2C)
• Prototyping: Breadboard and jumper wires

🔌 Wiring & Pinout (SoftI2C)

main.py initializes SoftI2C on GP4 and GP5. Wire your display as follows:

SSD1306 OLED Pin	Raspberry Pi Pico Pin	Physical Pin
VCC
	3V3(OUT)	Pin 36
GND
	GND	Pin 38
SDA
	GP4	Pin 6
SCL
	GP5	Pin 7


📂 Repository Structure

Show Code
Download diagram SVG

📝 Lyric File Format

To add your own songs, grab a .lrc file (or write your own timestamps) and save it as a .txt file on the Pico using this exact structure:
text
#TITLE: Sweet Thang
#ARTIST: Dreamgirl
#LENGTH: 195

[00:14.50] First line of the song
[00:18.20] Second line of the song that automatically wraps across pages if it exceeds 32 characters
Use code with caution.
• #TITLE: / #ARTIST: — Shown on the splash screen and countdown header.
• #LENGTH: — Total track duration in seconds (controls when the SONG ENDED screen triggers).
• [MM:SS.cc] — Timestamp in minutes, seconds, and centiseconds (00:05.00 format), followed by the lyric text.

🚀 How to Run

1. Flash MicroPython firmware onto your Raspberry Pi Pico.
2. Wire the 128×64 OLED display to GP4 (SDA) and GP5 (SCL) using the pinout table above.
3. Copy ssd1306.py, main.py, and your .txt song files onto the Pico using Thonny (or mpremote).
4. In main.py (line 153), update the filename inside parse_song(...) to match the song file you want to play (or rename your chosen track to LyricsTextFile.txt):python
meta, lyrics = parse_song("Dreamgirl-Sweet Thang.txt")
Use code with caution.
5. Run main.py and start your music track right as the 3-2-1-0 countdown finishes.

💡 Future Ideas & Contributions

Contributions are welcome! Some ideas to expand this project:
• Hardware Pushbuttons: Add physical buttons to cycle through .txt files stored on the Pico without editing main.py.
• uasyncio Integration: Run background LED beat indicators or button polling concurrently alongside the lyric timer.
• On-Screen Progress Bar: Enable the built-in progress bar and next-line preview helper in draw_lyrics_screen().
Programmed by Craig Kanyasa (THE-STAR-ARTS)
