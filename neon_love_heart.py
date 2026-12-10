import math
import random
import tkinter as tk
from tkinter import font as tkfont

PHRASES = [
    # Europe
    "Te amo", "Te quiero", "I love you", "Je t'aime", "Ti amo", "Eu te amo", "Ich liebe dich",
    "Ik hou van jou", "Jag älskar dig", "Jeg elsker deg", "Jeg elsker dig", "Minä rakastan sinua",
    "Ég elska þig", "Kocham cię", "Miluji tě", "Ľúbim ťa", "Szeretlek", "Te iubesc", "Volim te",
    "Aš tave myliu", "Es tevi mīlu", "Ma armastan sind", "Tá grá agam duit", "T'estimo",
    "Maite zaitut", "Quérote", "Të dua", "Σ' αγαπώ", "Я тебя люблю", "Я тебе кохаю",
    "Обичам те", "Волим те", "Mi amas vin",
    # Middle East & Caucasus
    "Seni seviyorum", "أحبك", "אני אוהב אותך", "دوستت دارم", "Ես քեզ սիրում եմ", "მიყვარხარ",
    # South & Southeast Asia
    "मैं तुमसे प्यार करता हूँ", "আমি তোমাকে ভালোবাসি", "நான் உன்னை காதலிக்கிறேன்",
    "میں تم سے محبت کرتا ہوں", "म तिमीलाई माया गर्छु", "ฉันรักเธอ", "Anh yêu em",
    "Aku cinta kamu", "Saya cintakan awak", "Mahal kita",
    # East Asia
    "我爱你", "愛してる", "사랑해", "Би чамд хайртай",
    # Africa
    "Nakupenda", "Ngiyakuthanda", "Ek is lief vir jou", "እወድሃለሁ", "Mo nifẹ rẹ",
    # Americas & Pacific
    "Munakuyki", "Rohayhu", "Aloha au iā ʻoe",
]
COLORS = ["#ff2020", "#ff3030", "#e81c1c", "#ff4500", "#ff5a36"]

# Speed knobs: raise DELAY_MS to slow the drawing down.
DELAY_MS = 40   # time between one phrase and the next
FADE_STEPS = 12    # how many steps each phrase takes to light up
FADE_MS = 33      # time per light-up step
ROW_GAP = 16       # vertical space between fill rows
OUTLINE_SIZE = 11
FILL_SIZES = (7, 8, 9, 10)


def heart_curve(scale, points=600):
    curve = []
    for i in range(points):
        t = 2 * math.pi * i / points
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        curve.append((x * scale, -y * scale))  # canvas y grows downward
    return curve


def layout(curve, measure, line_height):
    """Outline phrases along the curve, then fill rows top to bottom; nothing overlaps."""
    spots, boxes = [], []

    def place(x, y, text, size):
        w, h = measure(text, size) / 2 + 3, line_height(size) / 2
        box = (x - w, y - h, x + w, y + h)
        if any(box[0] < b[2] and b[0] < box[2] and box[1] < b[3] and b[1] < box[3] for b in boxes):
            return False
        boxes.append(box)
        spots.append((x, y, text, size))
        return True

    for x, y in curve[::4]:
        place(x, y, random.choice(PHRASES), OUTLINE_SIZE)

    ys = [p[1] for p in curve]
    edges = list(zip(curve, curve[1:] + curve[:1]))
    y = min(ys) + ROW_GAP / 2
    while y < max(ys):
        # Where this row crosses the heart: pairs of (left, right) inside spans.
        xs = sorted(x1 + (y - y1) * (x2 - x1) / (y2 - y1)
                    for (x1, y1), (x2, y2) in edges if (y1 <= y) != (y2 <= y))
        for left, right in zip(xs[::2], xs[1::2]):
            x, misses = left, 0
            while x < right and misses < 15:
                text, size = random.choice(PHRASES), random.choice(FILL_SIZES)
                half = measure(text, size) / 2
                if x + 2 * half > right:
                    misses += 1  # too long: try a shorter phrase
                    continue
                x += 2 * half + 6 if place(x + half, y, text, size) else 6
        y += ROW_GAP
    return spots


def blend(color, k):
    r, g, b = (int(color[i:i + 2], 16) for i in (1, 3, 5))
    return f"#{int(r * k):02x}{int(g * k):02x}{int(b * k):02x}"


root = tk.Tk()
root.title("Love Heart")
root.configure(bg="black")
root.resizable(False, False)

# Fit the heart to the screen (the curve is 32 units wide and 29 tall).
height = min(820, root.winfo_screenheight() - 120)
scale = (height - 110) / 29
width = int(scale * 32 + 160)
canvas = tk.Canvas(root, width=width, height=height, bg="black", highlightthickness=0)
canvas.pack()
cx, cy = width / 2, height / 2 - 2.5 * scale  # shift up: the heart is taller below its origin

fonts = {s: tkfont.Font(family="Segoe UI", size=s, weight="bold") for s in (OUTLINE_SIZE, *FILL_SIZES)}
curve = heart_curve(scale)
spots = layout(curve, lambda text, size: fonts[size].measure(text),
               lambda size: fonts[size].metrics("linespace") * 0.8)


def fade(item, color, step=1):
    canvas.itemconfig(item, fill=blend(color, step / FADE_STEPS))
    if step < FADE_STEPS:
        root.after(FADE_MS, fade, item, color, step + 1)


def show(i=0):
    if i == len(spots):
        return
    x, y, text, size = spots[i]
    item = canvas.create_text(cx + x, cy + y, text=text, font=fonts[size], fill="black")
    fade(item, random.choice(COLORS))
    root.after(DELAY_MS, show, i + 1)


root.after(500, show)
root.mainloop()
