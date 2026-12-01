import os
import sys
import time
import math
import subprocess
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import imageio_ffmpeg

# Paths
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
MAT_DIR = os.path.join(BASE_DIR, "For vid materials")
FONT_ANTON = os.path.join(os.path.dirname(__file__), "Anton-Regular.ttf")
FONT_BEBAS = os.path.join(os.path.dirname(__file__), "BebasNeue-Regular.ttf")
FONT_ROBOTO = os.path.join(os.path.dirname(__file__), "Roboto[wght].ttf")
FONT_RUSSO = os.path.join(os.path.dirname(__file__), "RussoOne-Regular.ttf")
FONT_ORBITRON = os.path.join(os.path.dirname(__file__), "Orbitron[wght].ttf")
FONT_OUTFIT = os.path.join(os.path.dirname(__file__), "Outfit[wght].ttf")
FONT_BLACK = os.path.join(os.path.dirname(__file__), "Montserrat-Black.ttf")
FONT_EXBOLD = os.path.join(os.path.dirname(__file__), "Montserrat-ExtraBold.ttf")
FONT_BOLD = os.path.join(os.path.dirname(__file__), "Montserrat-Bold.ttf")
FONT_SEMIBOLD = os.path.join(os.path.dirname(__file__), "Montserrat-SemiBold.ttf")
FONT_MEDIUM = os.path.join(os.path.dirname(__file__), "Montserrat-Medium.ttf")
FONT_REGULAR = os.path.join(os.path.dirname(__file__), "Montserrat-Regular.ttf")
SOUNDTRACK_PATH = os.path.join(os.path.dirname(__file__), "soundtrack_master_sfx.wav")
OUTPUT_VIDEO_PATH = os.path.join(os.path.dirname(__file__), "respondo_promo.mp4")

WIDTH = 1920
HEIGHT = 1080
FPS = 30
TOTAL_DURATION = 34.0
TOTAL_FRAMES = int(TOTAL_DURATION * FPS)

# Colors
COLOR_BG_DARK = (5, 5, 8)
COLOR_BG_CARD = (14, 15, 22)
COLOR_RED = (206, 32, 41)       # ResponDo Flame Red #CE2029
COLOR_RED_GLOW = (255, 60, 70)
COLOR_BLUE = (30, 136, 229)     # Bystander Blue #1E88E5
COLOR_GREEN = (16, 185, 129)    # BFP Dispatched Relief Green #10B981
COLOR_WHITE = (255, 255, 255)
COLOR_MUTED = (165, 168, 185)
COLOR_GOLD = (245, 158, 11)

def get_font(size, bold=False, semibold=False, regular=False, black=False, exbold=False, medium=False,
             anton=False, bebas=False, roboto=False, russo=False, orbitron=False, outfit=False, **kwargs):
    if anton:
        return ImageFont.truetype(FONT_ANTON, size)
    elif bebas:
        return ImageFont.truetype(FONT_BEBAS, size)
    elif roboto:
        return ImageFont.truetype(FONT_ROBOTO, size)
    elif russo:
        return ImageFont.truetype(FONT_RUSSO, size)
    elif orbitron:
        return ImageFont.truetype(FONT_ORBITRON, size)
    elif outfit:
        return ImageFont.truetype(FONT_OUTFIT, size)
    elif black:
        return ImageFont.truetype(FONT_BLACK, size)
    elif exbold:
        return ImageFont.truetype(FONT_EXBOLD, size)
    elif bold:
        return ImageFont.truetype(FONT_BOLD, size)
    elif semibold:
        return ImageFont.truetype(FONT_SEMIBOLD, size)
    elif medium:
        return ImageFont.truetype(FONT_MEDIUM, size)
    elif regular:
        return ImageFont.truetype(FONT_REGULAR, size)
    return ImageFont.truetype(FONT_BOLD, size)

def ease_in_out(t):
    return t * t * (3.0 - 2.0 * t)

def ease_out(t):
    return 1.0 - (1.0 - t) ** 3

def get_text_anim(rel_sec, dur, in_dur=0.32, out_dur=0.28):
    """Kinetic text animation providing smooth in-slide and out-slide transitions."""
    # In-animation (first 0.32s)
    in_prog = min(1.0, max(0.0, rel_sec / in_dur))
    in_ease = ease_out(in_prog)
    y_in = int((1.0 - in_ease) * 28)
    alpha_in = in_ease

    # Out-animation (last 0.28s)
    out_start = max(0.0, dur - out_dur)
    if rel_sec >= out_start and dur > 0.6:
        out_prog = min(1.0, (rel_sec - out_start) / out_dur)
        out_ease = out_prog * out_prog
        y_out = int(-out_ease * 24)
        alpha_out = 1.0 - out_ease
    else:
        y_out = 0
        alpha_out = 1.0

    y_shift = y_in + y_out
    total_alpha = max(0.0, min(1.0, alpha_in * alpha_out))
    return y_shift, total_alpha

def blend_color(base_col, alpha):
    return tuple(int(c * alpha) for c in base_col)

def draw_check_badge(draw, cx, cy, radius=10, bg_col=COLOR_GREEN, check_col=(255, 255, 255)):
    draw.ellipse([(cx - radius, cy - radius), (cx + radius, cy + radius)], fill=bg_col)
    p1 = (cx - radius * 0.45, cy + radius * 0.05)
    p2 = (cx - radius * 0.1, cy + radius * 0.45)
    p3 = (cx + radius * 0.5, cy - radius * 0.35)
    draw.line([p1, p2], fill=check_col, width=2)
    draw.line([p2, p3], fill=check_col, width=2)

def make_rounded_logo(logo_img, target_size, corner_radius=None):
    """Transforms square logo into a sleek rounded squircle with metallic red accent border."""
    if corner_radius is None:
        corner_radius = int(target_size * 0.22)
    resized = logo_img.resize((target_size, target_size), Image.Resampling.LANCZOS)
    mask = Image.new("L", (target_size, target_size), 0)
    mdraw = ImageDraw.Draw(mask)
    mdraw.rounded_rectangle([(0, 0), (target_size, target_size)], radius=corner_radius, fill=255)

    rounded = Image.new("RGBA", (target_size, target_size), (0, 0, 0, 0))
    rounded.paste(resized, (0, 0), mask)

    rdraw = ImageDraw.Draw(rounded)
    rdraw.rounded_rectangle([(1, 1), (target_size - 1, target_size - 1)], radius=corner_radius,
                            outline=(COLOR_RED[0], COLOR_RED[1], COLOR_RED[2], 200), width=3)
    return rounded

CURRENT_FRAME_IDX = 0

# Continuous Gaussian background field to eliminate all rectangular boundary boxes
Y_GRID, X_GRID = np.ogrid[:HEIGHT, :WIDTH]

def make_gaussian_mask(cx, cy, sigma):
    dist_sq = (X_GRID - cx)**2 + (Y_GRID - cy)**2
    return np.exp(-dist_sq / (2.0 * sigma**2)).astype(np.float32)

MASK_CENTER = make_gaussian_mask(WIDTH // 2, HEIGHT // 2, 520)
MASK_TOP_RIGHT = make_gaussian_mask(WIDTH - 380, 220, 360)
MASK_VIGNETTE = (1.0 - make_gaussian_mask(WIDTH // 2, HEIGHT // 2, 850) * 0.45).astype(np.float32)

# Precomputed Static HUD Layer (Micro Crosshairs + Dotted/Faded Grid + Corner Brackets)
STATIC_HUD_LAYER = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
_sdraw = ImageDraw.Draw(STATIC_HUD_LAYER)
_cx, _cy = WIDTH // 2, HEIGHT // 2
_grid_spacing = 96

for x in range(0, WIDTH + 1, _grid_spacing):
    dist_x = abs(x - _cx) / float(_cx)
    alpha = int(32 * (1.0 - dist_x * 0.6))
    _sdraw.line([(x, 0), (x, HEIGHT)], fill=(28, 30, 44, alpha), width=1)

for y in range(0, HEIGHT + 1, _grid_spacing):
    dist_y = abs(y - _cy) / float(_cy)
    alpha = int(32 * (1.0 - dist_y * 0.6))
    _sdraw.line([(0, y), (WIDTH, y)], fill=(28, 30, 44, alpha), width=1)

for x in range(_grid_spacing, WIDTH, _grid_spacing * 2):
    for y in range(_grid_spacing, HEIGHT, _grid_spacing * 2):
        d_center = math.hypot(x - _cx, y - _cy)
        if d_center < 750:
            c_alpha = int(55 * (1.0 - d_center / 850.0))
            _sdraw.line([(x - 3, y), (x + 3, y)], fill=(206, 32, 41, c_alpha), width=1)
            _sdraw.line([(x, y - 3), (x, y + 3)], fill=(206, 32, 41, c_alpha), width=1)

_bracket_len = 16
_bracket_col = (206, 32, 41, 75)
for bx, by in [(45, 45), (WIDTH - 45, 45), (45, HEIGHT - 45), (WIDTH - 45, HEIGHT - 45)]:
    dx = _bracket_len if bx < _cx else -_bracket_len
    dy = _bracket_len if by < _cy else -_bracket_len
    _sdraw.line([(bx, by), (bx + dx, by)], fill=_bracket_col, width=2)
    _sdraw.line([(bx, by), (bx, by + dy)], fill=_bracket_col, width=2)

# Precomputed Floating Particle Seeds
NUM_PARTICLES = 36
np.random.seed(42)
PARTICLE_SEEDS = [
    {
        "base_x": float(np.random.uniform(80, WIDTH - 80)),
        "base_y": float(np.random.uniform(80, HEIGHT - 80)),
        "speed_y": float(np.random.uniform(18, 48)),
        "speed_x": float(np.random.uniform(-12, 12)),
        "size": float(np.random.choice([1.5, 2.0, 2.5, 3.0])),
        "alpha": float(np.random.uniform(0.3, 0.75)),
        "color": str(np.random.choice(["red", "warm_white", "amber"]))
    }
    for _ in range(NUM_PARTICLES)
]

def create_base_bg(pulse=0.0, red_tint=0.0, blue_tint=0.0, green_tint=0.0, frame_idx=None):
    if frame_idx is None:
        frame_idx = CURRENT_FRAME_IDX
    t_sec = frame_idx / 30.0
    
    # 1. Base dark obsidian field with center slate lift
    base = np.zeros((HEIGHT, WIDTH, 3), dtype=np.float32)
    center_lift = MASK_CENTER[:, :, None] * 7.0
    base[:, :] = [COLOR_BG_DARK[0], COLOR_BG_DARK[1], COLOR_BG_DARK[2]] + center_lift
    
    if red_tint > 0.01:
        a = (red_tint * (0.85 + 0.25 * pulse) * MASK_CENTER)[:, :, None]
        tint = np.array(COLOR_RED, dtype=np.float32)
        base = base * (1.0 - a) + tint * a
        
    if blue_tint > 0.01:
        a = (blue_tint * MASK_TOP_RIGHT)[:, :, None]
        tint = np.array(COLOR_BLUE, dtype=np.float32)
        base = base * (1.0 - a) + tint * a
        
    if green_tint > 0.01:
        a = (green_tint * MASK_CENTER)[:, :, None]
        tint = np.array(COLOR_GREEN, dtype=np.float32)
        base = base * (1.0 - a) + tint * a
        
    vig = (1.0 - MASK_VIGNETTE * 0.45)[:, :, None]
    base = base * vig
    
    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")
    
    # 2. Composite precomputed static HUD (Grid + Crosshairs + Brackets)
    img = Image.alpha_composite(img, STATIC_HUD_LAYER)
    
    # 3. Dynamic Tactical Elements
    dynamic_layer = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    ddraw = ImageDraw.Draw(dynamic_layer)
    cx, cy = WIDTH // 2, HEIGHT // 2
    
    # Tactical radar range rings
    angle_rad = (t_sec * 0.15) % (2 * math.pi)
    for r in [260, 520, 780]:
        r_alpha = int(22 + 8 * math.sin(t_sec * 1.5 + r))
        ddraw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(206, 32, 41, r_alpha), width=1)
        for deg in [0, 45, 90, 135, 180, 225, 270, 315]:
            rad = math.radians(deg) + angle_rad * 0.08
            tx1 = cx + int((r - 5) * math.cos(rad))
            ty1 = cy + int((r - 5) * math.sin(rad))
            tx2 = cx + int((r + 5) * math.cos(rad))
            ty2 = cy + int((r + 5) * math.sin(rad))
            ddraw.line([(tx1, ty1), (tx2, ty2)], fill=(206, 32, 41, int(r_alpha * 1.5)), width=1)
            
    # Floating particles
    for p in PARTICLE_SEEDS:
        px = (p["base_x"] + p["speed_x"] * t_sec) % WIDTH
        py = (p["base_y"] - p["speed_y"] * t_sec) % HEIGHT
        p_pulse = 0.6 + 0.4 * math.sin(t_sec * 2.5 + p["base_x"])
        p_alpha = int(255 * p["alpha"] * p_pulse)
        sz = p["size"]
        if p["color"] == "red":
            col = (206, 32, 41, p_alpha)
        elif p["color"] == "warm_white":
            col = (255, 230, 220, int(p_alpha * 0.8))
        else:
            col = (245, 158, 11, int(p_alpha * 0.7))
        ddraw.ellipse([px - sz, py - sz, px + sz, py + sz], fill=col)
        
    # Telemetry footer
    try:
        font_micro = ImageFont.truetype(FONT_MEDIUM, 11)
        telemetry_text = "RESPONDO BFP // COMMAND NET ACTIVE // LAT 14.1128° N  LON 122.9553° E"
        ddraw.text((65, HEIGHT - 48), telemetry_text, fill=(165, 168, 185, 45), font=font_micro)
        time_str = f"SYS_T+{t_sec:05.2f}s"
        ddraw.text((WIDTH - 160, HEIGHT - 48), time_str, fill=(206, 32, 41, 55), font=font_micro)
    except Exception:
        pass
        
    img = Image.alpha_composite(img, dynamic_layer)
    return img

class MediaCache:
    def __init__(self):
        self.videos = {}
        self.s15_dict = {}
        self.logo = None
        self.scene16_img = None
        self.scene12_frames = []
        self.preload()

    def preload_video(self, key, filename):
        path = os.path.join(MAT_DIR, filename)
        if not os.path.exists(path):
            print(f"Warning: file {path} not found")
            return
        cap = cv2.VideoCapture(path)
        frames = []
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            frames.append(Image.fromarray(rgb))
        cap.release()
        self.videos[key] = frames
        print(f"Cached video '{key}': {len(frames)} frames")

    def preload(self):
        print("Preloading media files...")
        self.preload_video("sos", "For scene9 and scene14.mp4")
        self.preload_video("medical", "For scene10.mp4")
        self.preload_video("bystander", "For scene11Bystander.mp4")
        self.preload_video("victim", "For scene11Victim.mp4")

        # Specific replacement image for Scene 16 (uploaded by user)
        s16_path = os.path.join(MAT_DIR, "scene16_enroute.jpg")
        if os.path.exists(s16_path):
            self.scene16_img = Image.open(s16_path).convert("RGB")
            print("Cached uploaded Scene 16 image:", s16_path)

        # 1x Real-Time Speed Video for Scene 12 / PINPOINTED (starting at 0:00:05.0)
        s12_path = os.path.join(MAT_DIR, "For scene12.mp4")
        if os.path.exists(s12_path):
            print("Preloading For scene12.mp4 at 1x real-time speed starting at 0:00:05.0...")
            cap = cv2.VideoCapture(s12_path)
            fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
            start_frame = int(5.0 * fps)
            cap.set(cv2.CAP_PROP_POS_FRAMES, start_frame)
            vw, vh = 1724, 836
            for _ in range(90):
                ret, frame = cap.read()
                if not ret:
                    break
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                resized = cv2.resize(rgb, (vw, vh), interpolation=cv2.INTER_AREA)
                self.scene12_frames.append(Image.fromarray(resized))
            cap.release()
            print(f"Cached Scene 12 (1x real-time starting @ 5.0s): {len(self.scene12_frames)} frames")

        # Explicit mapping for Scene 15 (Ecosystem Fanout)
        s15_items = [
            ("sos", "For scene15(3).jpg"),    # One-Touch SOS Radar Screen
            ("med", "For scene15.jpg"),       # Medical Profile & Details Screen
            ("wit", "For scene15(1).jpg"),    # Bystander Witness Accident Report
            ("aid", "For scene15(2).jpg"),    # First Aid Hub & Categories
            ("cpr", "For scene15(4).jpg")     # Step-by-Step CPR Guide
        ]
        for key, fname in s15_items:
            p = os.path.join(MAT_DIR, fname)
            if os.path.exists(p):
                self.s15_dict[key] = Image.open(p).convert("RGB")
                print(f"Cached Scene 15 image: {key} -> {fname}")

        # Official Logo
        logo_path = os.path.join(MAT_DIR, "logoreal.png")
        if os.path.exists(logo_path):
            self.logo = Image.open(logo_path).convert("RGBA")
            print("Cached official logo (RGBA)")

    def get_frame(self, key, sec, loop=True):
        frames = self.videos.get(key, [])
        if not frames:
            return Image.new("RGB", (720, 1624), (20, 20, 25))
        idx = int(sec * 24.0)
        if loop:
            idx = idx % len(frames)
        else:
            idx = min(idx, len(frames) - 1)
        return frames[idx]

CACHE = None

def render_phone_mockup(screen_pil, target_w=340, target_h=720, glow_color=(206, 32, 41), glow_alpha=70):
    screen_resized = screen_pil.resize((target_w, target_h), Image.Resampling.LANCZOS)
    bezel = 10
    pw = target_w + bezel * 2
    ph = target_h + bezel * 2
    corner_r = 34

    screen_mask = Image.new("L", (target_w, target_h), 0)
    d = ImageDraw.Draw(screen_mask)
    d.rounded_rectangle([(0, 0), (target_w, target_h)], radius=22, fill=255)

    pad = 40
    cw = pw + pad * 2
    ch = ph + pad * 2
    canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    cd = ImageDraw.Draw(canvas)

    if glow_color and glow_alpha > 0:
        glow_layer = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow_layer)
        gd.rounded_rectangle([(pad - 4, pad - 4), (pad + pw + 4, pad + ph + 4)],
                             radius=corner_r + 4, fill=(*glow_color, int(glow_alpha)))
        glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(26))
        canvas.paste(glow_layer, (0, 0), glow_layer)

    cd.rounded_rectangle([(pad - 2, pad - 2), (pad + pw + 2, pad + ph + 2)],
                         radius=corner_r + 2, fill=(40, 40, 48))
    cd.rounded_rectangle([(pad, pad), (pad + pw, pad + ph)],
                         radius=corner_r, fill=(18, 18, 22), outline=(75, 75, 88), width=2)

    canvas.paste(screen_resized, (pad + bezel, pad + bezel), screen_mask)

    notch_w = 76
    notch_h = 16
    notch_x = pad + pw // 2 - notch_w // 2
    notch_y = pad + bezel + 6
    cd.rounded_rectangle([(notch_x, notch_y), (notch_x + notch_w, notch_y + notch_h)],
                         radius=8, fill=(8, 8, 10))
    cd.ellipse([(notch_x + notch_w - 16, notch_y + 4), (notch_x + notch_w - 8, notch_y + 12)], fill=(25, 35, 55))

    return canvas

def render_esp32_mockup(target_w=320, target_h=460, pulse=0.0, time_sec=0.0):
    """Ultra-sleek AMOLED Smartwatch & ESP32 Wearable Mockup with animated ECG sweep and pulsing BLE mesh beacon."""
    pad_x = 40
    pad_y = 60
    cw = target_w + pad_x * 2
    ch = target_h + pad_y * 2
    canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    cd = ImageDraw.Draw(canvas)
    
    # 1. Textured Silicon Watch Straps (Top & Bottom)
    strap_w = int(target_w * 0.65)
    strap_x = pad_x + (target_w - strap_w) // 2
    strap_col = (18, 19, 24)
    strap_groove = (12, 13, 16)
    
    # Top strap
    cd.rounded_rectangle([(strap_x, 8), (strap_x + strap_w, pad_y + 10)], radius=10, fill=strap_col)
    for gy in range(16, pad_y + 5, 8):
        cd.line([(strap_x + 8, gy), (strap_x + strap_w - 8, gy)], fill=strap_groove, width=2)
        
    # Bottom strap
    cd.rounded_rectangle([(strap_x, pad_y + target_h - 10), (strap_x + strap_w, ch - 8)], radius=10, fill=strap_col)
    for gy in range(pad_y + target_h - 5, ch - 12, 8):
        cd.line([(strap_x + 8, gy), (strap_x + strap_w - 8, gy)], fill=strap_groove, width=2)

    # 2. Outer Titanium Body with subtle chamfered highlights
    cd.rounded_rectangle([(pad_x - 14, pad_y - 14), (pad_x + target_w + 14, pad_y + target_h + 14)],
                         radius=32, fill=(28, 30, 38), outline=(65, 70, 85), width=2)
    cd.rounded_rectangle([(pad_x - 8, pad_y - 8), (pad_x + target_w + 8, pad_y + target_h + 8)],
                         radius=26, fill=(16, 17, 22), outline=(*COLOR_RED, int(120 + pulse * 80)), width=2)
                         
    # Side crown / tactical SOS hardware button
    btn_y = pad_y + target_h // 2 - 35
    cd.rounded_rectangle([(pad_x + target_w + 14, btn_y), (pad_x + target_w + 24, btn_y + 70)],
                         radius=4, fill=(45, 48, 58), outline=(*COLOR_RED, 200), width=1)
                         
    # 3. OLED Glass Display (Deep Obsidian Screen)
    lcd = Image.new("RGBA", (target_w, target_h), (6, 7, 10, 255))
    ld = ImageDraw.Draw(lcd)
    ld.polygon([(0, 0), (target_w // 2, 0), (0, target_h // 2)], fill=(255, 255, 255, 10))
    
    f_micro = get_font(13, bold=True)
    f_small = get_font(17, bold=True)
    f_mid = get_font(22, bold=True)
    
    # Status Header with pulsing green beacon LED
    led_alpha = int(180 + 75 * math.sin(time_sec * 8.0))
    ld.ellipse([(18, 18), (28, 28)], fill=(16, 185, 129, led_alpha))
    ld.text((36, 16), "BLE 5.2 MESH", font=f_micro, fill=(16, 185, 129))
    
    bx = target_w - 60
    by = 17
    ld.rounded_rectangle([(bx, by), (bx + 38, by + 18)], radius=4, outline=(220, 220, 220), width=2)
    ld.rectangle([(bx + 38, by + 5), (bx + 41, by + 13)], fill=(220, 220, 220))
    ld.rectangle([(bx + 3, by + 3), (bx + 30, by + 15)], fill=(16, 185, 129))
    ld.text((bx - 42, by + 1), "98%", font=f_micro, fill=(200, 200, 200))
    
    ld.text((target_w // 2 - 55, 52), "ResponDo", font=f_mid, fill=COLOR_WHITE)
    ld.text((target_w // 2 - 58, 80), "SMART WEARABLE", font=f_micro, fill=COLOR_RED)
    
    # 4. Central Telemetry Card with LIVE Animated Sweeping ECG
    card_y = 108
    card_h = 135
    ld.rounded_rectangle([(16, card_y), (target_w - 16, card_y + card_h)],
                         radius=14, fill=(15, 17, 24), outline=(42, 48, 64), width=1)
                         
    ld.text((28, card_y + 14), "STATUS: SYNC ACTIVE", font=f_small, fill=(16, 185, 129))
    ld.text((28, card_y + 44), "1-TOUCH DIRECT RESCUE LINK", font=f_micro, fill=(190, 195, 210))
    
    bpm_val = int(76 + 5 * math.sin(time_sec * 3.5))
    ld.text((28, card_y + 75), f"VITAL SENSOR: {bpm_val} BPM", font=f_micro, fill=(245, 158, 11))
    
    ecg_base_y = card_y + 115
    ecg_w = target_w - 56
    ld.line([(28, ecg_base_y), (target_w - 28, ecg_base_y)], fill=(12, 55, 38), width=1)
    
    pulse_cycle = (time_sec * 1.8) % 1.0
    px = 28 + int(pulse_cycle * (ecg_w - 75))
    ecg_pts = [
        (28, ecg_base_y), (max(28, px - 15), ecg_base_y),
        (px, ecg_base_y),
        (px + 8, ecg_base_y - 8),
        (px + 14, ecg_base_y + 12),
        (px + 22, ecg_base_y - 24),
        (px + 30, ecg_base_y + 10),
        (px + 38, ecg_base_y - 6),
        (px + 46, ecg_base_y),
        (target_w - 28, ecg_base_y)
    ]
    for i in range(len(ecg_pts) - 1):
        ld.line([ecg_pts[i], ecg_pts[i+1]], fill=(16, 185, 129), width=2)
        
    pr = int(12 + pulse * 10)
    ld.ellipse([(target_w - 55 - pr, card_y + 45 - pr), (target_w - 55 + pr, card_y + 45 + pr)],
               outline=(*COLOR_RED, 140), width=2)
    ld.ellipse([(target_w - 55 - 5, card_y + 45 - 5), (target_w - 55 + 5, card_y + 45 + 5)], fill=COLOR_RED)
    
    # 5. Tactile High-Contrast Action Pads
    btn_w = (target_w - 44) // 2
    btn_h = 150
    btn_y = target_h - btn_h - 22
    
    bx = 16
    ld.rounded_rectangle([(bx, btn_y), (bx + btn_w, btn_y + btn_h)], radius=16,
                         fill=(14, 30, 60), outline=(30, 100, 220), width=2)
    ld.ellipse([(bx + btn_w // 2 - 20, btn_y + 20), (bx + btn_w // 2 + 20, btn_y + 60)],
               fill=(20, 50, 110), outline=(60, 140, 255), width=2)
    ld.ellipse([(bx + btn_w // 2 - 8, btn_y + 32), (bx + btn_w // 2 + 8, btn_y + 48)], fill=COLOR_WHITE)
    ld.text((bx + btn_w // 2 - 38, btn_y + 75), "WITNESS", font=f_small, fill=COLOR_WHITE)
    ld.text((bx + btn_w // 2 - 40, btn_y + 105), "EVIDENCE", font=f_micro, fill=(140, 180, 255))
    
    rx = bx + btn_w + 12
    ld.rounded_rectangle([(rx, btn_y), (rx + btn_w, btn_y + btn_h)], radius=16,
                         fill=(75, 15, 20), outline=(*COLOR_RED, 230), width=2)
    ld.ellipse([(rx + btn_w // 2 - 20, btn_y + 20), (rx + btn_w // 2 + 20, btn_y + 60)],
               fill=(140, 20, 25), outline=(255, 80, 80), width=2)
    ld.text((rx + btn_w // 2 - 16, btn_y + 28), "SOS", font=get_font(16, bold=True), fill=COLOR_WHITE)
    ld.text((rx + btn_w // 2 - 32, btn_y + 75), "VICTIM", font=f_small, fill=COLOR_WHITE)
    ld.text((rx + btn_w // 2 - 38, btn_y + 105), "SOS NOW", font=f_micro, fill=(255, 170, 180))
    
    canvas.paste(lcd, (pad_x, pad_y))
    return canvas

def draw_centered_badge(draw, box_x, box_y, box_w, box_h, text, font, text_color, fill_col, outline_col, outline_width=2, dot_color=None, dot_r=6, radius=12):
    """Draws a pill or badge with pixel-perfect vertical and horizontal group centering."""
    draw.rounded_rectangle([(box_x, box_y), (box_x + box_w, box_y + box_h)], radius=radius, fill=fill_col, outline=outline_col, width=outline_width)
    tb = font.getbbox(text)
    tw = tb[2] - tb[0]
    th = tb[3] - tb[1]
    
    # Exact geometric vertical centering in Pillow
    text_y = box_y + (box_h - th) // 2 - tb[1]
    
    if dot_color:
        gap = 12
        dot_diam = dot_r * 2
        total_w = dot_diam + gap + tw
        start_x = box_x + (box_w - total_w) // 2
        dot_cy = box_y + box_h // 2
        draw.ellipse([(start_x, dot_cy - dot_r), (start_x + dot_diam, dot_cy + dot_r)], fill=dot_color)
        text_x = start_x + dot_diam + gap
        draw.text((text_x, text_y), text, font=font, fill=text_color)
    else:
        text_x = box_x + (box_w - tw) // 2
        draw.text((text_x, text_y), text, font=font, fill=text_color)

# ============================================================================
# 34-SECOND BEAT-SYNCED SCENE RENDERERS (With Kinetic In/Out Word Animation)
# ============================================================================

def draw_cinematic_fire(canvas, t_sec, intensity=1.0, base_y=HEIGHT):
    """
    Renders realistic procedural fire flames and rising glowing ember sparks.
    """
    overlay = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    odraw = ImageDraw.Draw(overlay)

    # 1. Rising fire embers & glowing ash sparks (50 turbulent particles)
    for i in range(55):
        seed = (i * 137.5)
        speed_y = 70.0 + (i % 8) * 26.0
        speed_x = math.sin(t_sec * 4.5 + seed) * 35.0
        
        px = int((seed * 19.3 + speed_x * t_sec * 1.5) % WIDTH)
        py = int(base_y - ((seed * 11.7 + speed_y * t_sec) % (HEIGHT * 0.70)))
        
        life = 1.0 - (base_y - py) / float(HEIGHT * 0.70)
        ember_alpha = int(255 * math.sin(life * math.pi) * min(1.0, intensity) * (0.65 + 0.35 * math.sin(t_sec * 14.0 + seed)))
        
        if ember_alpha > 8:
            ember_sz = 1.8 + (i % 3) * 1.6
            if i % 3 == 0:
                col = (255, 235, 120, ember_alpha) # Hot white-yellow spark
            elif i % 3 == 1:
                col = (255, 110, 25, ember_alpha)  # Fiery orange
            else:
                col = (215, 30, 40, ember_alpha)   # Crimson flame ember
                
            odraw.ellipse([(px - ember_sz, py - ember_sz), (px + ember_sz, py + ember_sz)], fill=col)
            if ember_sz > 2.5:
                halo_sz = ember_sz * 2.6
                odraw.ellipse([(px - halo_sz, py - halo_sz), (px + halo_sz, py + halo_sz)],
                              fill=(*col[:3], int(ember_alpha * 0.35)))

    # 2. Bottom Fire Horizon Flame Tongue Waves
    flame_h = int(145 * intensity)
    if flame_h > 10:
        for col, wave_freq, amp, speed in [
            ((206, 32, 41, int(115 * intensity)), 0.015, flame_h * 0.85, 6.0),
            ((255, 80, 20, int(135 * intensity)), 0.022, flame_h * 0.60, 8.5),
            ((255, 180, 30, int(155 * intensity)), 0.032, flame_h * 0.35, 11.0),
            ((255, 240, 150, int(165 * intensity)), 0.045, flame_h * 0.18, 14.0),
        ]:
            flame_poly = [(0, base_y)]
            for x in range(0, WIDTH + 1, 16):
                wave = amp * (math.sin(x * wave_freq + t_sec * speed) * 0.6 +
                              math.sin(x * wave_freq * 2.1 - t_sec * speed * 1.3) * 0.4)
                flame_poly.append((x, int(base_y - flame_h * 0.35 - wave)))
            flame_poly.append((WIDTH, base_y))
            odraw.polygon(flame_poly, fill=col)

    return Image.alpha_composite(canvas.convert("RGBA"), overlay).convert("RGB")

def draw_rushing_firetruck(draw, x, y, scale=1.0, siren_phase=0.0):
    """Draws a stylized BFP Fire Engine / Firetruck rushing across the screen."""
    w = int(320 * scale)
    h = int(120 * scale)
    
    # 1. Motion Blur / Speed Lines behind the truck
    for i, offset_y in enumerate([h * 0.25, h * 0.5, h * 0.75]):
        line_len = int((80 + (i % 2) * 50) * scale)
        alpha = int(160 - i * 30)
        draw.line([(x - line_len, y + offset_y), (x - 10, y + offset_y)], fill=(206, 32, 41, alpha), width=int(3 * scale))
        draw.line([(x - line_len * 0.7, y + offset_y - 4), (x - 15, y + offset_y - 4)], fill=(255, 255, 255, int(alpha * 0.6)), width=int(1.5 * scale))

    # 2. Main Red Truck Body
    draw.rounded_rectangle([(x, y + int(20 * scale)), (x + w, y + h - int(15 * scale))],
                           radius=int(10 * scale), fill=(206, 32, 41), outline=(255, 80, 80), width=int(2 * scale))
    
    cab_w = int(90 * scale)
    cab_x = x + w - cab_w
    draw.rounded_rectangle([(cab_x, y + int(20 * scale)), (x + w, y + h - int(15 * scale))],
                           radius=int(8 * scale), fill=(185, 25, 35))
                           
    draw.rounded_rectangle([(x + w - int(8 * scale), y + h - int(35 * scale)), (x + w + int(10 * scale), y + h - int(15 * scale))],
                           radius=int(4 * scale), fill=(180, 185, 195))

    # 3. Windshield & Cab Windows
    draw.rounded_rectangle([(cab_x + int(15 * scale), y + int(26 * scale)), (x + w - int(12 * scale), y + int(60 * scale))],
                           radius=int(4 * scale), fill=(25, 35, 50), outline=(100, 140, 180), width=int(1.5 * scale))
                           
    # BFP Reflective Stripe
    stripe_y = y + int(65 * scale)
    draw.rectangle([(x + int(10 * scale), stripe_y), (x + w - int(10 * scale), stripe_y + int(18 * scale))], fill=(255, 255, 255))
    draw.text((x + int(25 * scale), stripe_y + int(2 * scale)), "BFP RESCUE // ENGINE 7", fill=(206, 32, 41))

    # Equipment Roller Shutters
    for sx in [x + int(15 * scale), x + int(85 * scale), x + int(155 * scale)]:
        draw.rounded_rectangle([(sx, y + int(30 * scale)), (sx + int(55 * scale), stripe_y - int(4 * scale))],
                               radius=int(3 * scale), fill=(70, 75, 85), outline=(110, 115, 125))
        for gy in range(int(y + 35 * scale), int(stripe_y - 6 * scale), int(5 * scale)):
            draw.line([(sx + int(4 * scale), gy), (sx + int(51 * scale), gy)], fill=(45, 48, 55), width=1)

    # 4. Roof Ladder & Siren Light Bar
    draw.line([(x + int(10 * scale), y + int(14 * scale)), (x + w - int(70 * scale), y + int(14 * scale))], fill=(190, 195, 205), width=int(3 * scale))
    draw.line([(x + int(10 * scale), y + int(8 * scale)), (x + w - int(70 * scale), y + int(8 * scale))], fill=(190, 195, 205), width=int(3 * scale))
    for lx in range(int(x + 20 * scale), int(x + w - 75 * scale), int(16 * scale)):
        draw.line([(lx, y + int(8 * scale)), (lx, y + int(14 * scale))], fill=(190, 195, 205), width=int(2 * scale))

    siren_x = cab_x + int(20 * scale)
    siren_y = y + int(10 * scale)
    draw.rounded_rectangle([(siren_x, siren_y), (siren_x + int(50 * scale), siren_y + int(10 * scale))],
                           radius=int(3 * scale), fill=(40, 42, 50))
                           
    red_flash = int(math.sin(siren_phase * math.pi * 2) > 0)
    col_l = (255, 30, 40) if red_flash else (80, 10, 15)
    col_r = (30, 140, 255) if not red_flash else (10, 30, 80)
    draw.ellipse([(siren_x + int(4 * scale), siren_y - int(4 * scale)), (siren_x + int(18 * scale), siren_y + int(8 * scale))], fill=col_l)
    draw.ellipse([(siren_x + int(32 * scale), siren_y - int(4 * scale)), (siren_x + int(46 * scale), siren_y + int(8 * scale))], fill=col_r)

    flare_alpha = int(180 + 70 * math.sin(siren_phase * math.pi * 4))
    if red_flash:
        draw.ellipse([(siren_x - int(10 * scale), siren_y - int(15 * scale)), (siren_x + int(32 * scale), siren_y + int(15 * scale))],
                     outline=(255, 60, 60, flare_alpha), width=int(2 * scale))
    else:
        draw.ellipse([(siren_x + int(18 * scale), siren_y - int(15 * scale)), (siren_x + int(60 * scale), siren_y + int(15 * scale))],
                     outline=(60, 160, 255, flare_alpha), width=int(2 * scale))

    # 5. Headlights
    hl_y = y + int(65 * scale)
    draw.ellipse([(x + w - int(4 * scale), hl_y), (x + w + int(8 * scale), hl_y + int(18 * scale))], fill=(255, 255, 220))

    # 6. Wheels
    wheel_r = int(18 * scale)
    wheel_y = y + h - int(12 * scale)
    for wx in [x + int(55 * scale), x + int(125 * scale), x + w - int(40 * scale)]:
        draw.ellipse([(wx - wheel_r, wheel_y - wheel_r), (wx + wheel_r, wheel_y + wheel_r)], fill=(20, 22, 28), outline=(60, 65, 75), width=int(3 * scale))
        draw.ellipse([(wx - wheel_r // 2, wheel_y - wheel_r // 2), (wx + wheel_r // 2, wheel_y + wheel_r // 2)], fill=(160, 165, 175))
        draw.ellipse([(wx - int(4 * scale), wheel_y - int(4 * scale)), (wx + int(4 * scale), wheel_y + int(4 * scale))], fill=(40, 42, 50))

def render_scene_1(frame_idx, rel_sec, rel_progress):
    # Scene 1: 0.0s - 1.8s: "SECONDS." - Clean, High-Impact Kinetic Hook
    dur = 1.8
    y_shift, txt_alpha = get_text_anim(rel_sec, dur)
    pulse = math.exp(-rel_sec * 3.5) * math.sin(rel_sec * 10.0)

    bg = create_base_bg(pulse=max(0.0, pulse), red_tint=0.35 + max(0.0, pulse) * 0.45, frame_idx=frame_idx)
    draw = ImageDraw.Draw(bg)

    ring_radius = int(80 + rel_progress * 480)
    ring_alpha = int(max(0, (1.0 - rel_progress) * 160 * txt_alpha))
    if ring_alpha > 0:
        draw.ellipse([(WIDTH // 2 - ring_radius, HEIGHT // 2 - ring_radius),
                     (WIDTH // 2 + ring_radius, HEIGHT // 2 + ring_radius)],
                    outline=(*COLOR_RED, ring_alpha), width=3)

    scale = 0.92 + 0.16 * ease_out(min(1.0, rel_progress * 3.0)) + max(0.0, pulse) * 0.08
    font_size = int(140 * scale)
    f_main = get_font(font_size, anton=True)
    text = "SECONDS."
    bbox = f_main.getbbox(text)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]

    text_y = 440 - th // 2 + y_shift
    draw.text((WIDTH // 2 - tw // 2 + 4, text_y + 4), text, font=f_main, fill=blend_color(COLOR_RED, txt_alpha * 0.5))
    draw.text((WIDTH // 2 - tw // 2, text_y), text, font=f_main, fill=blend_color(COLOR_WHITE, txt_alpha))

    f_sub = get_font(24, semibold=True)
    sub = "WHEN AN EMERGENCY STRIKES"
    sbbox = f_sub.getbbox(sub)
    draw.text((WIDTH // 2 - (sbbox[2] - sbbox[0]) // 2, 575 + y_shift), sub, font=f_sub, fill=blend_color(COLOR_RED, txt_alpha))

    bg = draw_cinematic_fire(bg, rel_sec, intensity=0.75)
    return bg.convert("RGB")

def render_scene_2(frame_idx, rel_sec, rel_progress):
    # Scene 2: 1.8s - 3.8s: "Every emergency is a race against time." - Clean Original Layout
    dur = 2.0
    y_shift, txt_alpha = get_text_anim(rel_sec, dur)

    bg = create_base_bg(red_tint=0.25, frame_idx=frame_idx)
    draw = ImageDraw.Draw(bg)

    f_head1 = get_font(52, roboto=True)
    f_head2 = get_font(68, anton=True)
    f_timer = get_font(24, bold=True)

    rem_ms = max(10, int((1.0 - rel_progress) * 14200))
    timer_str = f"COUNTDOWN: 00:00:{rem_ms // 100:02d}.{rem_ms % 100:02d}"
    t_box_w = 400
    t_box_h = 46
    t_x = WIDTH // 2 - t_box_w // 2
    t_y = 310 + y_shift
    draw.rounded_rectangle([(t_x, t_y), (t_x + t_box_w, t_y + t_box_h)], radius=10, fill=COLOR_BG_CARD, outline=(*COLOR_RED, int(180 * txt_alpha)), width=2)
    tbbox = f_timer.getbbox(timer_str)
    draw.text((WIDTH // 2 - (tbbox[2] - tbbox[0]) // 2, t_y + 10), timer_str, font=f_timer, fill=blend_color(COLOR_RED, txt_alpha))

    t1 = "Every emergency"
    t2 = "is a race against time."

    b1 = f_head1.getbbox(t1)
    b2 = f_head2.getbbox(t2)
    w1 = b1[2] - b1[0]
    w2 = b2[2] - b2[0]

    draw.text((WIDTH // 2 - w1 // 2, 410 + y_shift), t1, font=f_head1, fill=blend_color(COLOR_WHITE, txt_alpha))
    draw.text((WIDTH // 2 - w2 // 2, 490 + y_shift), t2, font=f_head2, fill=blend_color(COLOR_RED, txt_alpha))

    line_w = int(min(1.0, rel_progress * 2.2) * (w2 + 80))
    lx = WIDTH // 2 - line_w // 2
    draw.rectangle([(lx, 595 + y_shift), (lx + line_w, 599 + y_shift)], fill=blend_color(COLOR_RED, txt_alpha))

    bg = draw_cinematic_fire(bg, rel_sec, intensity=0.70)
    return bg.convert("RGB")

def render_scene_3(frame_idx, rel_sec, rel_progress):
    # Scene 3: 3.8s - 5.8s: "Whether you're the victim or a bystander." - Clean Layout + Rushing Firetruck
    dur = 2.0
    y_shift, txt_alpha = get_text_anim(rel_sec, dur)

    strobe_freq = rel_sec * 8.0
    red_f = 0.5 + 0.5 * math.sin(strobe_freq * math.pi * 2)
    blue_f = 0.5 + 0.5 * math.cos(strobe_freq * math.pi * 2)

    bg = create_base_bg(red_tint=red_f * 0.45, blue_tint=blue_f * 0.45, frame_idx=frame_idx)
    draw = ImageDraw.Draw(bg)

    f_sub = get_font(20, semibold=True)
    f_main = get_font(52, roboto=True)
    f_pill = get_font(22, bold=True)

    header = "WHOEVER ENCOUNTERS THE CRISIS"
    hb = f_sub.getbbox(header)
    draw.text((WIDTH // 2 - (hb[2] - hb[0]) // 2, 290 + y_shift), header, font=f_sub, fill=blend_color(COLOR_MUTED, txt_alpha))

    pill_w = 460
    pill_h = 96
    y_pills = 370 + y_shift

    vx = WIDTH // 2 - pill_w - 25
    draw_centered_badge(draw, vx, y_pills, pill_w, pill_h, "VICTIM SOS", f_pill,
                        blend_color(COLOR_WHITE, txt_alpha), (35, 12, 16), COLOR_RED, outline_width=3,
                        dot_color=COLOR_RED, dot_r=10, radius=18)

    bx = WIDTH // 2 + 25
    draw_centered_badge(draw, bx, y_pills, pill_w, pill_h, "BYSTANDER WITNESS", f_pill,
                        blend_color(COLOR_WHITE, txt_alpha), (12, 25, 45), COLOR_BLUE, outline_width=3,
                        dot_color=COLOR_BLUE, dot_r=10, radius=18)

    s_text = "Whether you're the victim or a bystander."
    sb = f_main.getbbox(s_text)
    draw.text((WIDTH // 2 - (sb[2] - sb[0]) // 2, 530 + y_shift), s_text, font=f_main, fill=blend_color(COLOR_WHITE, txt_alpha))

    # RUSHING BFP FIRETRUCK AT THE BOTTOM
    truck_x = int(-450 + rel_progress * (WIDTH + 650))
    truck_y = 800 + y_shift
    draw_rushing_firetruck(draw, truck_x, truck_y, scale=1.35, siren_phase=rel_sec * 6.0)

    bg = draw_cinematic_fire(bg, rel_sec, intensity=0.55)
    return bg.convert("RGB")

def render_scene_4(frame_idx, rel_sec, rel_progress):
    # Scene 4: 5.8s - 8.0s: "Getting BFP to the scene should only take..." - Clean Original Layout
    dur = 2.2
    y_shift, txt_alpha = get_text_anim(rel_sec, dur)
    rise = ease_in_out(min(1.0, rel_progress * 1.15))

    bg = create_base_bg(pulse=rise * 0.8, red_tint=rise * 0.45, frame_idx=frame_idx)
    draw = ImageDraw.Draw(bg)

    f_sup = get_font(20, bold=True)
    f_text = get_font(52, roboto=True)
    f_bar = get_font(20, bold=True)

    header_proto = "CRITICAL RESPONSE PROTOCOL"
    hb = f_sup.getbbox(header_proto)
    draw.text((WIDTH // 2 - (hb[2] - hb[0]) // 2, 350 + y_shift), header_proto, font=f_sup, fill=blend_color(COLOR_RED, txt_alpha))

    line1 = "Getting BFP to the scene"
    line2 = "should only take..."
    b1 = f_text.getbbox(line1)
    b2 = f_text.getbbox(line2)
    draw.text((WIDTH // 2 - (b1[2] - b1[0]) // 2, 410 + y_shift), line1, font=f_text, fill=blend_color(COLOR_WHITE, txt_alpha))
    draw.text((WIDTH // 2 - (b2[2] - b2[0]) // 2, 490 + y_shift), line2, font=f_text, fill=blend_color((240, 240, 255), txt_alpha))

    bar_w = 640
    bar_h = 16
    bx = WIDTH // 2 - bar_w // 2
    by = 590 + y_shift
    draw.rounded_rectangle([(bx, by), (bx + bar_w, by + bar_h)], radius=8, fill=(25, 25, 32), outline=(60, 60, 75))
    fill_w = int(bar_w * rise)
    if fill_w > 4:
        draw.rounded_rectangle([(bx, by), (bx + fill_w, by + bar_h)], radius=8, fill=COLOR_RED)

    pct_str = f"TRANSMITTING: {int(rise * 100)}%"
    pb = f_bar.getbbox(pct_str)
    draw.text((WIDTH // 2 - (pb[2] - pb[0]) // 2, by + 26), pct_str, font=f_bar, fill=blend_color(COLOR_MUTED, txt_alpha))

    return bg.convert("RGB")

def render_scene_5(frame_idx, rel_sec, rel_progress):
    # Scene 5: 8.0s - 10.4s: Pre-drop tension "...one touch. ...one instant life-saving signal." - Hero Button Press
    dur = 2.4
    y_shift, txt_alpha = get_text_anim(rel_sec, dur)
    pulse = math.sin(rel_sec * 6.0)

    bg = create_base_bg(pulse=pulse, red_tint=0.55, frame_idx=frame_idx)
    draw = ImageDraw.Draw(bg)

    f_huge = get_font(98, anton=True)
    f_sub = get_font(30, roboto=True)
    f_sos = get_font(56, anton=True)
    f_micro = get_font(16, bold=True)

    # Top Headline with kinetic punch (Lowered and vertically balanced)
    t1 = "...one touch."
    b1 = f_huge.getbbox(t1)
    w1 = b1[2] - b1[0]
    draw.text((WIDTH // 2 - w1 // 2 + 4, 195 + y_shift + 4), t1, font=f_huge, fill=blend_color(COLOR_RED, txt_alpha * 0.5))
    draw.text((WIDTH // 2 - w1 // 2, 195 + y_shift), t1, font=f_huge, fill=blend_color(COLOR_WHITE, txt_alpha))

    t2 = "...one instant life-saving signal."
    b2 = f_sub.getbbox(t2)
    w2 = b2[2] - b2[0]
    draw.text((WIDTH // 2 - w2 // 2, 305 + y_shift), t2, font=f_sub, fill=blend_color(COLOR_RED_GLOW, txt_alpha))

    # Center Hero Animated SOS Button
    cx, cy = WIDTH // 2, 615 + y_shift

    press_val = min(1.0, max(0.0, (rel_sec - 0.7) / 0.5))
    press_scale = 1.0 - 0.10 * math.sin(press_val * math.pi)
    btn_r = int(140 * press_scale)

    # Outer Radar Shockwave Rings (strictly capped below subtitle)
    for r_base in [150, 185, 220]:
        r_dyn = int(r_base + rel_progress * 45)
        r_alpha = int(max(0, (1.0 - (r_dyn / 245.0)) * 190 * txt_alpha))
        if r_alpha > 0 and r_dyn < 240:
            draw.ellipse([(cx - r_dyn, cy - r_dyn), (cx + r_dyn, cy + r_dyn)],
                         outline=(*COLOR_RED, r_alpha), width=3)

    # Glowing Halo Base
    halo_layer = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    hdraw = ImageDraw.Draw(halo_layer)
    hdraw.ellipse([(cx - btn_r - 28, cy - btn_r - 28), (cx + btn_r + 28, cy + btn_r + 28)],
                  fill=(206, 32, 41, int(140 * txt_alpha)))
    bg = Image.alpha_composite(bg, halo_layer)
    draw = ImageDraw.Draw(bg)

    # Titanium Outer Ring
    draw.ellipse([(cx - btn_r - 12, cy - btn_r - 12), (cx + btn_r + 12, cy + btn_r + 12)],
                 fill=(24, 25, 32), outline=(65, 70, 85), width=3)

    # Circular Progress Arc (Charges up into beat drop)
    arc_deg = int(rel_progress * 360)
    draw.arc([(cx - btn_r - 6, cy - btn_r - 6), (cx + btn_r + 6, cy + btn_r + 6)],
             start=-90, end=-90 + arc_deg, fill=(255, 255, 255), width=5)

    # Core Crimson SOS Button
    core_col = (235, 32, 42) if press_val > 0.4 else (185, 25, 35)
    draw.ellipse([(cx - btn_r, cy - btn_r), (cx + btn_r, cy + btn_r)],
                 fill=core_col, outline=(255, 100, 110), width=4)

    # Inner Glow & Text
    sos_text = "SOS"
    sb = f_sos.getbbox(sos_text)
    draw.text((cx - (sb[2] - sb[0]) // 2, cy - 44), sos_text, font=f_sos, fill=COLOR_WHITE)
    draw.text((cx - 65, cy + 24), "HOLD TO ALERT", font=f_micro, fill=(255, 220, 225))

    # Virtual Touch Contact Reticle
    if press_val > 0.15:
        touch_alpha = int(240 * math.sin(press_val * math.pi))
        touch_layer = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
        tdraw = ImageDraw.Draw(touch_layer)
        tdraw.ellipse([(cx - 45, cy - 45), (cx + 45, cy + 45)], outline=(255, 255, 255, touch_alpha), width=3)
        tdraw.ellipse([(cx - 75, cy - 75), (cx + 75, cy + 75)], outline=(206, 32, 41, int(touch_alpha * 0.8)), width=2)
        tdraw.ellipse([(cx - 16, cy - 16), (cx + 16, cy + 16)], fill=(255, 255, 255, int(touch_alpha * 0.7)))
        bg = Image.alpha_composite(bg, touch_layer)
        draw = ImageDraw.Draw(bg)

    # Centered bottom status pill
    card_w = 400
    card_h = 44
    draw_centered_badge(draw, cx - card_w // 2, cy + btn_r + 35, card_w, card_h,
                        "SIGNAL LOCK: TRANSMITTING TO BFP", f_micro, (16, 185, 129),
                        (15, 17, 24), COLOR_RED, outline_width=1, dot_color=(16, 185, 129), dot_r=5, radius=10)

    return bg.convert("RGB")

    return bg.convert("RGB")

def render_scene_6(frame_idx, rel_sec, rel_progress):
    # Scene 6: 10.4s - 13.8s: MAJOR BEAT DROP (10.4s)! ROUNDED SQUIRCLE LOGO REVEAL
    dur = 3.4
    y_shift, txt_alpha = get_text_anim(rel_sec, dur, in_dur=0.28, out_dur=0.28)
    hit_pulse = math.exp(-rel_sec * 4.0)

    bg = create_base_bg(pulse=hit_pulse, red_tint=0.6 + hit_pulse * 0.4)
    draw = ImageDraw.Draw(bg)

    shock_r = int(rel_progress * 900)
    shock_a = int(max(0, (1.0 - rel_progress) * 220))
    if shock_a > 0:
        draw.ellipse([(WIDTH // 2 - shock_r, HEIGHT // 2 - shock_r), (WIDTH // 2 + shock_r, HEIGHT // 2 + shock_r)],
                     outline=(*COLOR_RED, shock_a), width=4)

    center_y = 330
    if CACHE.logo:
        logo_sz = int(260 * (0.92 + 0.08 * ease_out(min(1.0, rel_progress * 3.0))))
        rounded_logo = make_rounded_logo(CACHE.logo, logo_sz)
        bg.paste(rounded_logo, (WIDTH // 2 - logo_sz // 2, center_y - logo_sz // 2 + y_shift), rounded_logo)

    f_title = get_font(84, anton=True)
    f_tag = get_font(28, roboto=True)

    t_title = "ResponDo BFP"
    tb = f_title.getbbox(t_title)
    draw.text((WIDTH // 2 - (tb[2] - tb[0]) // 2, 500 + y_shift), t_title, font=f_title, fill=blend_color(COLOR_WHITE, txt_alpha))

    t_tag = "Your Instant Lifeline to the Bureau of Fire Protection."
    tgb = f_tag.getbbox(t_tag)
    draw.text((WIDTH // 2 - (tgb[2] - tgb[0]) // 2, 635 + y_shift), t_tag, font=f_tag, fill=blend_color(COLOR_RED_GLOW, txt_alpha))

    f_badge = get_font(17, bold=True)
    b_text = "OFFICIAL EMERGENCY DISPATCH ECOSYSTEM"
    bb = f_badge.getbbox(b_text)
    bw = (bb[2] - bb[0]) + 40
    bx = WIDTH // 2 - bw // 2
    draw.rounded_rectangle([(bx, 715 + y_shift), (bx + bw, 755 + y_shift)], radius=20, fill=(25, 25, 35), outline=COLOR_RED, width=1)
    draw.text((bx + 20, 726 + y_shift), b_text, font=f_badge, fill=blend_color(COLOR_MUTED, txt_alpha))

    bg = draw_cinematic_fire(bg, rel_sec, intensity=0.85)
    return bg.convert("RGB")

def render_scene_7(frame_idx, rel_sec, rel_progress):
    # Scene 7: 13.8s - 16.8s: ONE-TOUCH SOS (Zoomed-in Hero Phone, Clean Layout, No Cluttered Boxes)
    dur = 3.0
    y_shift, txt_alpha = get_text_anim(rel_sec, dur)

    bg = create_base_bg(red_tint=0.3)
    draw = ImageDraw.Draw(bg)

    f_pill = get_font(16, bold=True)
    f_head = get_font(68, anton=True)
    f_body = get_font(26, roboto=True)
    f_chip = get_font(19, bold=True)

    lx = 120
    draw.rounded_rectangle([(lx, 160 + y_shift), (lx + 220, 202 + y_shift)], radius=12, fill=(35, 15, 18), outline=COLOR_RED, width=1)
    draw.text((lx + 18, 172 + y_shift), "RAPID ACTIVATION", font=f_pill, fill=blend_color(COLOR_RED, txt_alpha))

    draw.text((lx, 225 + y_shift), "ONE-TOUCH SOS", font=f_head, fill=blend_color(COLOR_WHITE, txt_alpha))

    desc_line1 = "Hold to alert or simply shake"
    desc_line2 = "your phone when you can't"
    desc_line3 = "look at the screen."
    draw.text((lx, 325 + y_shift), desc_line1, font=f_body, fill=blend_color(COLOR_MUTED, txt_alpha))
    draw.text((lx, 365 + y_shift), desc_line2, font=f_body, fill=blend_color(COLOR_MUTED, txt_alpha))
    draw.text((lx, 405 + y_shift), desc_line3, font=f_body, fill=blend_color(COLOR_MUTED, txt_alpha))

    tags = [
        "3-SECOND RADAR HOLD LOCK",
        "BUILT-IN SHAKE-TO-SOS SENSOR",
        "DISCREET SILENT PANIC MODE",
        "WORKS UNDER HIGH DISTRESS"
    ]
    for idx, tag in enumerate(tags):
        ty = 485 + idx * 56 + y_shift
        draw.rounded_rectangle([(lx, ty), (lx + 520, ty + 46)], radius=12, fill=COLOR_BG_CARD, outline=(48, 50, 65))
        draw_check_badge(draw, lx + 28, ty + 23, radius=12, bg_col=COLOR_GREEN)
        draw.text((lx + 54, ty + 12), tag, font=f_chip, fill=blend_color(COLOR_WHITE, txt_alpha))

    # Zoomed-in, Larger, Prominent Phone Display (Centralized on the right half)
    screen_frame = CACHE.get_frame("sos", rel_sec, loop=True)
    phone_w, phone_h = 390, 840
    phone = render_phone_mockup(screen_frame, target_w=phone_w, target_h=phone_h, glow_color=COLOR_RED, glow_alpha=110)
    phone_x = 1000
    phone_y = 115
    bg.paste(phone, (phone_x, phone_y), phone)

    return bg.convert("RGB")

    return bg.convert("RGB")

def render_scene_8(frame_idx, rel_sec, rel_progress):
    # Scene 8: 16.8s - 19.8s: VITAL TELEMETRY & MEDICAL PROFILE (Zoomed-in Phone & Spacious Layout)
    dur = 3.0
    y_shift, txt_alpha = get_text_anim(rel_sec, dur)

    bg = create_base_bg(red_tint=0.25)
    draw = ImageDraw.Draw(bg)

    # Zoomed-in Hero Phone Display
    screen_frame = CACHE.get_frame("medical", rel_sec, loop=True)
    phone_w, phone_h = 390, 840
    phone = render_phone_mockup(screen_frame, target_w=phone_w, target_h=phone_h, glow_color=COLOR_RED, glow_alpha=95)
    phone_x = 120
    phone_y = 115
    bg.paste(phone, (phone_x, phone_y), phone)

    rx = 620
    card_w = 1160
    f_pill = get_font(16, bold=True)
    f_head = get_font(64, anton=True)
    f_desc = get_font(26, roboto=True)
    f_label = get_font(17, bold=True)
    f_val = get_font(24, semibold=True)

    draw.rounded_rectangle([(rx, 150 + y_shift), (rx + 250, 192 + y_shift)], radius=12, fill=(35, 15, 18), outline=COLOR_RED, width=1)
    draw.text((rx + 20, 162 + y_shift), "VITAL TELEMETRY", font=f_pill, fill=blend_color(COLOR_RED, txt_alpha))

    draw.text((rx, 210 + y_shift), "MEDICAL PROFILE", font=f_head, fill=blend_color(COLOR_WHITE, txt_alpha))

    desc1 = "Automatically transmits your exact GPS and vital medical"
    desc2 = "profile so responders arrive fully prepared."
    draw.text((rx, 305 + y_shift), desc1, font=f_desc, fill=blend_color(COLOR_MUTED, txt_alpha))
    draw.text((rx, 345 + y_shift), desc2, font=f_desc, fill=blend_color(COLOR_MUTED, txt_alpha))

    telemetry_items = [
        ("BLOOD TYPE", "O+ POSITIVE", COLOR_RED),
        ("KNOWN ALLERGIES", "PENICILLIN, SULFA", COLOR_GOLD),
        ("MEDICAL CONDITIONS", "ASTHMA (INHALER USER)", COLOR_MUTED),
        ("EMERGENCY CONTACTS", "3 CONTACTS AUTO-NOTIFIED", COLOR_GREEN),
    ]

    for idx, (label, val, col) in enumerate(telemetry_items):
        cy = 415 + idx * 78 + y_shift
        draw.rounded_rectangle([(rx, cy), (rx + card_w, cy + 66)], radius=12, fill=COLOR_BG_CARD, outline=(45, 48, 62))
        draw.text((rx + 28, cy + 10), label, font=f_label, fill=blend_color(COLOR_MUTED, txt_alpha))
        draw.text((rx + 28, cy + 32), val, font=f_val, fill=blend_color(col, txt_alpha))

        status_x = rx + card_w - 150
        draw.rounded_rectangle([(status_x, cy + 16), (status_x + 120, cy + 50)], radius=8, fill=(18, 35, 24), outline=COLOR_GREEN)
        draw_check_badge(draw, status_x + 22, cy + 33, radius=9, bg_col=COLOR_GREEN)
        draw.text((status_x + 44, cy + 22), "SENT", font=f_label, fill=blend_color(COLOR_GREEN, txt_alpha))

    draw.rounded_rectangle([(rx, 755 + y_shift), (rx + card_w, 800 + y_shift)], radius=10, fill=(20, 20, 28), outline=(COLOR_RED[0], COLOR_RED[1], COLOR_RED[2], 120))
    pulse_dot = int(rel_progress * 10) % 2 == 0
    draw.ellipse([(rx + 24, 770 + y_shift), (rx + 38, 784 + y_shift)], fill=COLOR_RED if pulse_dot else COLOR_WHITE)
    draw.text((rx + 52, 768 + y_shift), "ENCRYPTED BFP EMERGENCY TELEMETRY PACKET DISPATCHED", font=get_font(15, bold=True), fill=blend_color(COLOR_WHITE, txt_alpha))

    return bg.convert("RGB")

def render_scene_9(frame_idx, rel_sec, rel_progress):
    # Scene 9: 19.8s - 22.0s: VICTIM OR BYSTANDER (Zoomed-in Dual Phones & Centralized Symmetry)
    dur = 2.2
    y_shift, txt_alpha = get_text_anim(rel_sec, dur)

    bg = create_base_bg(red_tint=0.35, blue_tint=0.35)
    bg = draw_cinematic_fire(bg, rel_sec, intensity=0.40)
    draw = ImageDraw.Draw(bg)

    f_title = get_font(66, anton=True)
    f_sub = get_font(28, roboto=True)
    f_badge = get_font(19, bold=True)

    t1 = "Victim or Bystander."
    t2 = "Every angle, reported live."
    b1 = f_title.getbbox(t1)
    b2 = f_sub.getbbox(t2)
    draw.text((WIDTH // 2 - (b1[2] - b1[0]) // 2, 35 + y_shift), t1, font=f_title, fill=blend_color(COLOR_WHITE, txt_alpha))
    draw.text((WIDTH // 2 - (b2[2] - b2[0]) // 2, 125 + y_shift), t2, font=f_sub, fill=blend_color(COLOR_MUTED, txt_alpha))

    # Zoomed-in Dual Phones Centralized & Perfectly Symmetrical
    target_w = 340
    target_h = 730
    body_w = target_w + 20  # 360px physical phone bezel
    phone_y = 155

    # Screen center is WIDTH // 2 = 960. Symmetrical distance is 230px from center.
    c1_x = WIDTH // 2 - 230  # 730px
    c2_x = WIDTH // 2 + 230  # 1190px

    v_frame = CACHE.get_frame("victim", rel_sec, loop=True)
    v_phone = render_phone_mockup(v_frame, target_w=target_w, target_h=target_h, glow_color=COLOR_RED, glow_alpha=100)
    # v_phone has pad=40 on all sides, so width is body_w + 80. Centering paste:
    bg.paste(v_phone, (c1_x - v_phone.width // 2, phone_y), v_phone)

    b_frame = CACHE.get_frame("bystander", rel_sec, loop=True)
    b_phone = render_phone_mockup(b_frame, target_w=target_w, target_h=target_h, glow_color=COLOR_BLUE, glow_alpha=100)
    bg.paste(b_phone, (c2_x - b_phone.width // 2, phone_y), b_phone)

    # Badges matching phone body width and center down to the exact pixel
    badge_y = 955 + y_shift
    badge_h = 48
    badge_w = body_w  # exactly 360px

    draw_centered_badge(draw, c1_x - badge_w // 2, badge_y, badge_w, badge_h, "VICTIM SOS MODE", f_badge,
                        blend_color(COLOR_WHITE, txt_alpha), (35, 12, 16), COLOR_RED, outline_width=2,
                        dot_color=COLOR_RED, dot_r=6, radius=12)

    draw_centered_badge(draw, c2_x - badge_w // 2, badge_y, badge_w, badge_h, "BYSTANDER WITNESS", f_badge,
                        blend_color(COLOR_WHITE, txt_alpha), (12, 25, 45), COLOR_BLUE, outline_width=2,
                        dot_color=COLOR_BLUE, dot_r=6, radius=12)

    return bg.convert("RGB")

def render_scene_10(frame_idx, rel_sec, rel_progress):
    # Scene 10: 22.0s - 25.0s: PINPOINTED (1x Real-Time Live Web CAD Map Video starting at 0:00:05.0)
    dur = 3.0
    y_shift, txt_alpha = get_text_anim(rel_sec, dur)

    bg = create_base_bg(red_tint=0.35)
    draw = ImageDraw.Draw(bg)

    f_pill = get_font(13, bold=True)
    f_title = get_font(56, anton=True)
    f_sub = get_font(25, roboto=True)
    f_meta = get_font(14, bold=True)

    # Top Status Pill
    draw.rounded_rectangle([(98, 36 + y_shift), (340, 64 + y_shift)], radius=6, fill=(28, 14, 18), outline=(206, 32, 41), width=1)
    draw.ellipse([(110, 46 + y_shift), (118, 54 + y_shift)], fill=(206, 32, 41))
    draw.text((126, 42 + y_shift), "BFP CAD LIVE CONSOLE", font=f_pill, fill=(255, 255, 255))

    # Title & Subtitle with clean non-overlapping spacing
    t_title = "PINPOINTED."
    t_sub = "Live GPS tracking straight to BFP dispatch."
    tb = f_title.getbbox(t_title)
    tw = tb[2] - tb[0]
    
    draw.text((98, 70 + y_shift), t_title, font=f_title, fill=blend_color(COLOR_RED, txt_alpha))
    draw.text((98 + tw + 32, 86 + y_shift), t_sub, font=f_sub, fill=blend_color(COLOR_WHITE, txt_alpha))

    # Workstation Monitor Casing
    mx, my, mw, mh = 98, 138, 1724, 880
    header_h = 44
    vh = mh - header_h # 836px

    draw.rounded_rectangle([(mx, my), (mx + mw, my + mh)], radius=14, fill=(12, 14, 20), outline=(45, 55, 75), width=2)
    # Header bar
    draw.rounded_rectangle([(mx, my), (mx + mw, my + header_h)], radius=14, fill=(18, 22, 32))
    draw.rectangle([(mx, my + 24), (mx + mw, my + header_h)], fill=(18, 22, 32))

    # Window Control Dots
    draw.ellipse([(mx + 18, my + 16), (mx + 30, my + 28)], fill=(239, 68, 68))
    draw.ellipse([(mx + 38, my + 16), (mx + 50, my + 28)], fill=(245, 158, 11))
    draw.ellipse([(mx + 58, my + 16), (mx + 70, my + 28)], fill=(16, 185, 129))

    draw.text((mx + 90, my + 14), "ResponDo BFP  •  Live Map Dispatch Console (Daet, Camarines Norte)", font=f_meta, fill=(185, 200, 225))
    draw.text((mx + mw - 370, my + 14), "SPEED: 1X REAL-TIME  •  WEBSOCKET LIVE", font=f_meta, fill=(16, 185, 129))

    # Fetch preloaded 1x frame (starting at 0:00:05.0)
    local_idx = min(89, max(0, int(rel_progress * 90.0)))
    if CACHE.scene12_frames and local_idx < len(CACHE.scene12_frames):
        vid_img = CACHE.scene12_frames[local_idx]
        bg.paste(vid_img, (mx, my + header_h))

    # Live HUD Badges on bottom
    draw.rounded_rectangle([(mx + 20, my + mh - 55), (mx + 460, my + mh - 18)], radius=8, fill=(10, 12, 18), outline=(50, 60, 80), width=1)
    draw.text((mx + 36, my + mh - 46), "INCIDENT COORD: 14.11522° N, 122.95744° E", font=f_meta, fill=(255, 255, 255))

    draw.rounded_rectangle([(mx + mw - 340, my + mh - 55), (mx + mw - 20, my + mh - 18)], radius=8, fill=(10, 12, 18), outline=(16, 185, 129), width=1)
    draw.ellipse([(mx + mw - 324, my + mh - 41), (mx + mw - 314, my + mh - 31)], fill=(16, 185, 129))
    draw.text((mx + mw - 304, my + mh - 46), "DISPATCH LOCK: ACTIVE", font=f_meta, fill=(16, 185, 129))

    return bg.convert("RGB")

def render_scene_11(frame_idx, rel_sec, rel_progress):
    # Scene 11: 25.0s - 28.0s: SYNCED (Enlarged Mobile App & ESP32 Wearable Crossing)
    dur = 3.0
    y_shift, txt_alpha = get_text_anim(rel_sec, dur)

    bg = create_base_bg(red_tint=0.35, blue_tint=0.25, frame_idx=frame_idx)
    draw = ImageDraw.Draw(bg)

    f_title = get_font(68, anton=True)
    f_sub = get_font(26, roboto=True)

    t1 = "SYNCED."
    t2 = "Screen-free rescue with the ResponDo Smart Wearable."
    b1 = f_title.getbbox(t1)
    b2 = f_sub.getbbox(t2)
    draw.text((WIDTH // 2 - (b1[2] - b1[0]) // 2, 45 + y_shift), t1, font=f_title, fill=blend_color(COLOR_RED, txt_alpha))
    draw.text((WIDTH // 2 - (b2[2] - b2[0]) // 2, 135 + y_shift), t2, font=f_sub, fill=blend_color(COLOR_WHITE, txt_alpha))

    # Zoomed-in Phone & Wearable
    phone_w, phone_h = 360, 780
    wear_w, wear_h = 370, 560

    # Fast smooth entrance, then steady centralized hero float
    entry = ease_out(min(1.0, rel_progress * 3.2))
    phone_target_x = WIDTH // 2 - phone_w - 120 # 960 - 360 - 120 = 480
    wear_target_x = WIDTH // 2 + 120            # 960 + 120 = 1080
    phone_x = int(-phone_w + entry * (phone_target_x - (-phone_w)))
    wear_x = int(WIDTH + entry * (wear_target_x - WIDTH))

    # Subtle organic hovering
    phone_y = 175 + int(math.sin(rel_sec * 2.0) * 6)
    wear_y = 205 - int(math.sin(rel_sec * 2.0) * 6)

    s_frame = CACHE.get_frame("sos", rel_sec, loop=True)
    phone = render_phone_mockup(s_frame, target_w=phone_w, target_h=phone_h, glow_color=COLOR_RED, glow_alpha=95)
    bg.paste(phone, (phone_x, phone_y), phone)

    wearable = render_esp32_mockup(target_w=wear_w, target_h=wear_h, pulse=math.sin(rel_sec * 4.0), time_sec=rel_sec)
    bg.paste(wearable, (wear_x, wear_y), wearable)

    if entry > 0.35:
        sync_layer = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(sync_layer)

        p_cen_x = phone_x + phone_w
        w_cen_x = wear_x + 55
        center_y = 545
        dx_span = max(1, w_cen_x - p_cen_x)

        # 1. Concentric Radial RF Radar Waves emitting from Phone SOS & converging into Smartwatch
        for r_base in [35, 75, 115]:
            r_dyn = (r_base + int(rel_sec * 85)) % 130
            r_alpha = int(210 * (1.0 - (r_dyn / 130.0)) * min(1.0, (entry - 0.35) * 3.0) * txt_alpha)
            if r_alpha > 8:
                # Transmitting radar pulse from phone toward watch
                sdraw.arc([(p_cen_x - r_dyn, center_y - r_dyn), (p_cen_x + r_dyn, center_y + r_dyn)],
                          start=-50, end=50, fill=(16, 185, 129, r_alpha), width=3)
                # Receiving radar pulse into watch
                sdraw.arc([(w_cen_x - r_dyn, center_y - r_dyn), (w_cen_x + r_dyn, center_y + r_dyn)],
                          start=130, end=230, fill=(16, 185, 129, r_alpha), width=3)

        # 2. Dynamic Laser Energy Double-Helix Stream
        beam_alpha = min(1.0, (entry - 0.35) * 3.0) * txt_alpha
        wave_pts_1 = []
        wave_pts_2 = []
        for x in range(p_cen_x, w_cen_x + 1, 4):
            prog = (x - p_cen_x) / float(dx_span)
            env = math.sin(prog * math.pi)
            y1 = int(center_y + env * 18 * math.sin(prog * 12.0 - rel_sec * 12.0))
            y2 = int(center_y - env * 18 * math.sin(prog * 12.0 - rel_sec * 12.0))
            wave_pts_1.append((x, y1))
            wave_pts_2.append((x, y2))

        for i in range(len(wave_pts_1) - 1):
            sdraw.line([wave_pts_1[i], wave_pts_1[i+1]], fill=(16, 185, 129, int(110 * beam_alpha)), width=6)
            sdraw.line([wave_pts_2[i], wave_pts_2[i+1]], fill=(16, 185, 129, int(75 * beam_alpha)), width=4)
        for i in range(len(wave_pts_1) - 1):
            sdraw.line([wave_pts_1[i], wave_pts_1[i+1]], fill=(255, 255, 255, int(220 * beam_alpha)), width=2)
            sdraw.line([wave_pts_2[i], wave_pts_2[i+1]], fill=(200, 255, 235, int(170 * beam_alpha)), width=1)

        # 3. High-Velocity Photon Data Beads
        for k in range(4):
            pkt_prog = (rel_sec * 2.0 + k * 0.25) % 1.0
            pkt_x = int(p_cen_x + pkt_prog * dx_span)
            pkt_env = math.sin(pkt_prog * math.pi)
            pkt_y = int(center_y + pkt_env * 18 * math.sin(pkt_prog * 12.0 - rel_sec * 12.0))
            pkt_a = int(255 * pkt_env * beam_alpha)
            if pkt_a > 10:
                sdraw.ellipse([(pkt_x - 11, pkt_y - 11), (pkt_x + 11, pkt_y + 11)],
                              fill=(16, 185, 129, int(pkt_a * 0.55)))
                sdraw.ellipse([(pkt_x - 4, pkt_y - 4), (pkt_x + 4, pkt_y + 4)],
                              fill=(255, 255, 255, pkt_a))

        # 4. Central Glassmorphism Telemetry Sync Badge (Floats above the laser beam)
        mid_x = (p_cen_x + w_cen_x) // 2
        b_w = 280
        b_h = 62
        bx = mid_x - b_w // 2
        by = center_y - b_h // 2 - 78
        badge_cy = by + b_h // 2
        sdraw.rounded_rectangle([(bx, by), (bx + b_w, by + b_h)],
                                radius=14, fill=(10, 16, 24, 240), outline=(16, 185, 129, 230), width=2)

        # Pulsing active mesh beacon
        p_r = int(6 + 2 * math.sin(rel_sec * 8.0))
        sdraw.ellipse([(bx + 22 - p_r, badge_cy - p_r), (bx + 22 + p_r, badge_cy + p_r)],
                      outline=(16, 185, 129, 150), width=2)
        sdraw.ellipse([(bx + 17, badge_cy - 5), (bx + 27, badge_cy + 5)], fill=(16, 185, 129))

        sdraw.text((bx + 40, by + 12), "BLE 5.2 ACTIVE MESH", font=get_font(15, bold=True), fill=(16, 185, 129))
        sdraw.text((bx + 40, by + 34), "LATENCY: 4ms // 2.4GHz LINK", font=get_font(12, medium=True), fill=(175, 180, 200))

        bg = Image.alpha_composite(bg, sync_layer)

    return bg.convert("RGB")

def render_scene_12(frame_idx, rel_sec, rel_progress):
    # Scene 12: 28.0s - 30.8s: COMPLETE (5 screens fan-out: Images perfectly mapped to titles & all labels level/pantay)
    dur = 2.8
    y_shift, txt_alpha = get_text_anim(rel_sec, dur)

    bg = create_base_bg(red_tint=0.35)
    draw = ImageDraw.Draw(bg)

    f_title = get_font(62, anton=True)
    f_sub = get_font(26, roboto=True)
    f_label = get_font(16, bold=True)

    t1 = "COMPLETE."
    t2 = "One connected ecosystem built to save lives."
    b1 = f_title.getbbox(t1)
    b2 = f_sub.getbbox(t2)
    draw.text((WIDTH // 2 - (b1[2] - b1[0]) // 2, 35 + y_shift), t1, font=f_title, fill=blend_color(COLOR_RED, txt_alpha))
    draw.text((WIDTH // 2 - (b2[2] - b2[0]) // 2, 125 + y_shift), t2, font=f_sub, fill=blend_color(COLOR_WHITE, txt_alpha))

    cards = [
        ("sos", "ONE-TOUCH SOS"),
        ("med", "MEDICAL PROFILE"),
        ("wit", "WITNESS REPORT"),
        ("aid", "FIRST AID HUB"),
        ("cpr", "AI CPR GUIDE")
    ]

    spread = ease_out(min(1.0, rel_progress * 1.5))
    x_centers = [-580, -290, 0, 290, 580]
    y_elev = [35, 18, 0, 18, 35]

    badge_y = 925 + y_shift
    badge_h = 42
    badge_w = 230

    for i in range(5):
        key, label = cards[i]
        im = CACHE.s15_dict.get(key)
        if not im:
            continue

        cen_x = WIDTH // 2 + int(x_centers[i] * spread)
        cen_y = 180 + int(y_elev[i] * spread)
        pw = 265
        ph = 590

        p_img = render_phone_mockup(im, target_w=pw, target_h=ph,
                                    glow_color=COLOR_RED if i == 2 else (40, 50, 70),
                                    glow_alpha=100 if i == 2 else 45)
        bg.paste(p_img, (cen_x - p_img.width // 2, cen_y), p_img)

        bx = cen_x - badge_w // 2
        is_hero = (i == 2)
        bg_col = (35, 12, 16) if is_hero else COLOR_BG_CARD
        outline_col = COLOR_RED if is_hero else (50, 55, 75)
        out_w = 2 if is_hero else 1
        draw_centered_badge(draw, bx, badge_y, badge_w, badge_h, label, f_label,
                            blend_color(COLOR_WHITE, txt_alpha), bg_col, outline_col, outline_width=out_w, radius=10)

    return bg.convert("RGB")

def render_scene_13(frame_idx, rel_sec, rel_progress):
    # Scene 13: 30.8s - 34.0s: REASSURED (Help is on the way) using USER UPLOADED IMAGE ONLY!
    dur = 3.2
    fade_to_outro = max(0.0, min(1.0, (rel_sec - 1.4) / 0.6))
    final_fade = 1.0
    if rel_sec > 2.6:
        final_fade = max(0.0, 1.0 - (rel_sec - 2.6) / 0.6)

    if fade_to_outro < 0.99:
        # Part A: REASSURED (Uses user uploaded scene16_enroute.jpg inside phone mockup)
        y_shift, txt_alpha = get_text_anim(rel_sec, 1.6)

        bg = create_base_bg(pulse=0.3, green_tint=0.85, red_tint=0.15)
        draw = ImageDraw.Draw(bg)

        f_title = get_font(62, anton=True)
        f_sub = get_font(26, roboto=True)
        f_status = get_font(23, bold=True)
        f_card_t = get_font(18, bold=True)
        f_card_b = get_font(17, roboto=True)

        t1 = "REASSURED."
        t2 = "Track BFP deployment in real time from alert to rescue."
        b1 = f_title.getbbox(t1)
        b2 = f_sub.getbbox(t2)
        draw.text((WIDTH // 2 - (b1[2] - b1[0]) // 2, 30 + y_shift), t1, font=f_title, fill=blend_color(COLOR_GREEN, txt_alpha))
        draw.text((WIDTH // 2 - (b2[2] - b2[0]) // 2, 115 + y_shift), t2, font=f_sub, fill=blend_color(COLOR_WHITE, txt_alpha))

        banner_w = 680
        banner_h = 56
        bx = WIDTH // 2 - banner_w // 2
        by = 175 + y_shift
        draw.rounded_rectangle([(bx, by), (bx + banner_w, by + banner_h)], radius=12,
                               fill=(12, 38, 26), outline=COLOR_GREEN, width=3)
        draw_check_badge(draw, bx + 35, by + 28, radius=12, bg_col=COLOR_GREEN)
        draw.text((bx + 62, by + 15), "HELP IS ON THE WAY: BFP DISPATCHED", font=f_status, fill=blend_color(COLOR_WHITE, txt_alpha))

        # USER UPLOADED SCREENSHOT ONLY! (scene16_enroute.jpg) - Zoomed-in & Centralized
        s16_frame = CACHE.scene16_img if CACHE.scene16_img else CACHE.get_frame("sos", rel_sec)
        phone_w, phone_h = 380, 800
        phone = render_phone_mockup(s16_frame, target_w=phone_w, target_h=phone_h, glow_color=COLOR_GREEN, glow_alpha=130)
        bg.paste(phone, (WIDTH // 2 - phone_w // 2, 235), phone)

        card_w = 400
        card_h = 210
        card_y = 430
        draw.rounded_rectangle([(110, card_y), (110 + card_w, card_y + card_h)], radius=14, fill=COLOR_BG_CARD, outline=(40, 65, 50), width=2)
        draw.text((135, card_y + 24), "DISPATCH ACKNOWLEDGED", font=f_card_t, fill=blend_color(COLOR_GREEN, txt_alpha))
        draw.text((135, card_y + 64), "• Engine 7 Dispatched", font=f_card_b, fill=blend_color(COLOR_WHITE, txt_alpha))
        draw.text((135, card_y + 98), "• EMT Rescue Unit Active", font=f_card_b, fill=blend_color(COLOR_WHITE, txt_alpha))
        draw.text((135, card_y + 132), "• Siren Audio Beacon ON", font=f_card_b, fill=blend_color(COLOR_MUTED, txt_alpha))

        draw.rounded_rectangle([(WIDTH - 110 - card_w, card_y), (WIDTH - 110, card_y + card_h)], radius=14, fill=COLOR_BG_CARD, outline=(40, 65, 50), width=2)
        draw.text((WIDTH - 110 - card_w + 25, card_y + 24), "LIVE TELEMETRY UPLINK", font=f_card_t, fill=blend_color(COLOR_GREEN, txt_alpha))
        draw.text((WIDTH - 110 - card_w + 25, card_y + 64), "• GPS Distance: 850m", font=f_card_b, fill=blend_color(COLOR_WHITE, txt_alpha))
        draw.text((WIDTH - 110 - card_w + 25, card_y + 98), "• ETA: < 2 Minutes", font=f_card_b, fill=blend_color(COLOR_GOLD, txt_alpha))
        draw.text((WIDTH - 110 - card_w + 25, card_y + 132), "• Direct Radio Contact Open", font=f_card_b, fill=blend_color(COLOR_MUTED, txt_alpha))

        if fade_to_outro > 0.01:
            part_b = render_outro_frame(rel_sec - 1.4, final_fade)
            bg = Image.blend(bg.convert("RGB"), part_b, fade_to_outro)
        return bg.convert("RGB")
    else:
        return render_outro_frame(rel_sec - 1.4, final_fade)

def render_outro_frame(rel_sec, final_fade):
    dur = 1.8
    y_shift, txt_alpha = get_text_anim(rel_sec, dur, in_dur=0.25, out_dur=0.4)
    comb_alpha = txt_alpha * final_fade

    bg = create_base_bg(pulse=0.3, red_tint=0.45 * final_fade)
    draw = ImageDraw.Draw(bg)

    if CACHE.logo:
        logo_sz = 230
        rounded_logo = make_rounded_logo(CACHE.logo, logo_sz)
        bg.paste(rounded_logo, (WIDTH // 2 - logo_sz // 2, 160 + y_shift), rounded_logo)

    f_hero = get_font(84, anton=True)
    f_tag = get_font(30, roboto=True)
    f_inst = get_font(22, roboto=True)
    f_cta = get_font(20, bold=True)

    t_title = "ResponDo BFP"
    tb = f_hero.getbbox(t_title)
    draw.text((WIDTH // 2 - (tb[2] - tb[0]) // 2, 440 + y_shift), t_title, font=f_hero, fill=blend_color(COLOR_WHITE, comb_alpha))

    t_tag = "Fast. Connected. Life-Saving."
    tgb = f_tag.getbbox(t_tag)
    draw.text((WIDTH // 2 - (tgb[2] - tgb[0]) // 2, 575 + y_shift), t_tag, font=f_tag, fill=blend_color(COLOR_RED_GLOW, comb_alpha))

    t_inst = "Bureau of Fire Protection Emergency Response System"
    tib = f_inst.getbbox(t_inst)
    draw.text((WIDTH // 2 - (tib[2] - tib[0]) // 2, 645 + y_shift), t_inst, font=f_inst, fill=blend_color(COLOR_MUTED, comb_alpha))

    cta_w = 540
    cta_h = 56
    cx = WIDTH // 2 - cta_w // 2
    cy = 735 + y_shift
    draw.rounded_rectangle([(cx, cy), (cx + cta_w, cy + cta_h)], radius=28, fill=(35, 12, 16), outline=COLOR_RED, width=2)
    t_cta = "AVAILABLE ON ANDROID & ESP32 WEARABLE"
    cb = f_cta.getbbox(t_cta)
    draw.text((WIDTH // 2 - (cb[2] - cb[0]) // 2, cy + 18), t_cta, font=f_cta, fill=blend_color(COLOR_WHITE, comb_alpha))

    if final_fade < 0.99:
        fade_layer = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, int((1.0 - final_fade) * 255)))
        bg = Image.alpha_composite(bg, fade_layer)

    return bg.convert("RGB")

# ============================================================================
# CINEMATIC TRANSITIONS SYSTEM
# ============================================================================

def ease_in_out_cubic(x):
    return 4.0 * x * x * x if x < 0.5 else 1.0 - math.pow(-2.0 * x + 2.0, 3.0) / 2.0

def transition_flash(img_a, img_b, p, flash_color=(255, 255, 255)):
    """Kinetic optical strobe flash peaking at midpoint."""
    if p < 0.5:
        u = p / 0.5
        base = img_a.copy()
        scale = 1.0 + 0.04 * u
        if scale > 1.0:
            sw, sh = int(WIDTH * scale), int(HEIGHT * scale)
            scaled = base.resize((sw, sh), Image.Resampling.BILINEAR)
            x0 = (sw - WIDTH) // 2
            y0 = (sh - HEIGHT) // 2
            base = scaled.crop((x0, y0, x0 + WIDTH, y0 + HEIGHT))
        
        flash_alpha = int(255 * (u ** 1.8) * 0.95)
        flash_layer = Image.new("RGBA", (WIDTH, HEIGHT), (*flash_color, flash_alpha))
        base = base.convert("RGBA")
        return Image.alpha_composite(base, flash_layer).convert("RGB")
    else:
        u = (p - 0.5) / 0.5
        base = img_b.copy()
        scale = 1.04 - 0.04 * (1.0 - (1.0 - u) ** 2)
        if scale > 1.0:
            sw, sh = int(WIDTH * scale), int(HEIGHT * scale)
            scaled = base.resize((sw, sh), Image.Resampling.BILINEAR)
            x0 = (sw - WIDTH) // 2
            y0 = (sh - HEIGHT) // 2
            base = scaled.crop((x0, y0, x0 + WIDTH, y0 + HEIGHT))
        
        flash_alpha = int(255 * ((1.0 - u) ** 1.8) * 0.95)
        flash_layer = Image.new("RGBA", (WIDTH, HEIGHT), (*flash_color, flash_alpha))
        base = base.convert("RGBA")
        return Image.alpha_composite(base, flash_layer).convert("RGB")

def transition_push_left(img_a, img_b, p):
    """Kinetic whip-pan push left with glowing laser red & white seam line."""
    e = ease_in_out_cubic(p)
    offset = int(e * WIDTH)
    
    out = Image.new("RGBA", (WIDTH, HEIGHT), (5, 5, 8, 255))
    out.paste(img_a, (-offset, 0))
    out.paste(img_b, (WIDTH - offset, 0))
    
    seam_x = WIDTH - offset
    if 0 < seam_x < WIDTH:
        glow_layer = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
        glow_draw = ImageDraw.Draw(glow_layer)
        glow_draw.line([(seam_x, 0), (seam_x, HEIGHT)], fill=(206, 32, 41, 140), width=8)
        glow_draw.line([(seam_x, 0), (seam_x, HEIGHT)], fill=(255, 255, 255, 220), width=2)
        out = Image.alpha_composite(out, glow_layer)
        
    return out.convert("RGB")

def transition_radar_wipe(img_a, img_b, p):
    """Signature ResponDo circular radar iris expansion with glowing red perimeter pulse ring."""
    diag = math.hypot(WIDTH / 2, HEIGHT / 2)
    r = int((p ** 1.25) * (diag + 80))
    cx, cy = WIDTH // 2, HEIGHT // 2
    
    mask = Image.new("L", (WIDTH, HEIGHT), 0)
    dmask = ImageDraw.Draw(mask)
    dmask.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
    
    composite = Image.composite(img_b, img_a, mask)
    
    if 10 < r < diag + 60:
        ring_layer = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
        dring = ImageDraw.Draw(ring_layer)
        alpha = int(230 * (1.0 - (p ** 3)))
        dring.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(206, 32, 41, alpha), width=7)
        dring.ellipse([cx - r - 2, cy - r - 2, cx + r + 2, cy + r + 2], outline=(255, 100, 100, int(alpha * 0.7)), width=2)
        composite = Image.alpha_composite(composite.convert("RGBA"), ring_layer).convert("RGB")
        
    return composite

def transition_shockwave_flash(img_a, img_b, p):
    """Heavy beat-drop transition combining optical strobe flare and expanding shockwave ring."""
    base = transition_flash(img_a, img_b, p, flash_color=(255, 255, 255))
    diag = math.hypot(WIDTH / 2, HEIGHT / 2)
    r = int((p ** 1.1) * diag)
    cx, cy = WIDTH // 2, HEIGHT // 2
    if 10 < r < diag + 50:
        ring_layer = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
        dring = ImageDraw.Draw(ring_layer)
        alpha = int(255 * math.sin(p * math.pi))
        dring.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(206, 32, 41, alpha), width=12)
        dring.ellipse([cx - r - 3, cy - r - 3, cx + r + 3, cy + r + 3], outline=(255, 255, 255, int(alpha * 0.85)), width=3)
        base = Image.alpha_composite(base.convert("RGBA"), ring_layer).convert("RGB")
    return base

def transition_zoom_punch(img_a, img_b, p):
    """Dynamic zoom punch transition with vignette fade."""
    if p < 0.5:
        u = p / 0.5
        scale = 1.0 + 0.15 * (u ** 1.5)
        sw, sh = int(WIDTH * scale), int(HEIGHT * scale)
        scaled = img_a.resize((sw, sh), Image.Resampling.BILINEAR)
        x0 = (sw - WIDTH) // 2
        y0 = (sh - HEIGHT) // 2
        base = scaled.crop((x0, y0, x0 + WIDTH, y0 + HEIGHT)).convert("RGBA")
        fade_alpha = int(255 * (u ** 1.5) * 0.55)
        fade_layer = Image.new("RGBA", (WIDTH, HEIGHT), (5, 5, 8, fade_alpha))
        return Image.alpha_composite(base, fade_layer).convert("RGB")
    else:
        u = (p - 0.5) / 0.5
        scale = 1.15 - 0.15 * ease_in_out_cubic(u)
        sw, sh = int(WIDTH * scale), int(HEIGHT * scale)
        scaled = img_b.resize((sw, sh), Image.Resampling.BILINEAR)
        x0 = (sw - WIDTH) // 2
        y0 = (sh - HEIGHT) // 2
        base = scaled.crop((x0, y0, x0 + WIDTH, y0 + HEIGHT)).convert("RGBA")
        fade_alpha = int(255 * ((1.0 - u) ** 1.5) * 0.55)
        fade_layer = Image.new("RGBA", (WIDTH, HEIGHT), (5, 5, 8, fade_alpha))
        return Image.alpha_composite(base, fade_layer).convert("RGB")

def transition_crossfade_glow(img_a, img_b, p):
    """Filmic cross-dissolve with warm red ambient highlight bloom."""
    blended = Image.blend(img_a, img_b, p)
    glow_strength = math.sin(p * math.pi)
    if glow_strength > 0.05:
        glow_alpha = int(glow_strength * 60)
        glow_layer = Image.new("RGBA", (WIDTH, HEIGHT), (206, 50, 40, glow_alpha))
        blended = Image.alpha_composite(blended.convert("RGBA"), glow_layer).convert("RGB")
    return blended

def apply_transition(img_a, img_b, trans_type, p):
    if trans_type == "flash":
        return transition_flash(img_a, img_b, p, (255, 255, 255))
    elif trans_type == "flash_police":
        tint = (255, 80, 80) if p < 0.5 else (80, 160, 255)
        return transition_flash(img_a, img_b, p, tint)
    elif trans_type == "push_left":
        return transition_push_left(img_a, img_b, p)
    elif trans_type == "radar_wipe":
        return transition_radar_wipe(img_a, img_b, p)
    elif trans_type == "shockwave_flash":
        return transition_shockwave_flash(img_a, img_b, p)
    elif trans_type == "zoom_punch":
        return transition_zoom_punch(img_a, img_b, p)
    elif trans_type == "crossfade_glow":
        return transition_crossfade_glow(img_a, img_b, p)
    else:
        return img_b if p >= 0.5 else img_a

# ============================================================================
# 34-SECOND TIMELINE DEFINITIONS
# ============================================================================

SCENES = [
    {"num": 1,  "start": 0.0,  "end": 1.8,  "render": render_scene_1,  "trans": "flash"},
    {"num": 2,  "start": 1.8,  "end": 3.8,  "render": render_scene_2,  "trans": "flash_police"},
    {"num": 3,  "start": 3.8,  "end": 5.8,  "render": render_scene_3,  "trans": "push_left"},
    {"num": 4,  "start": 5.8,  "end": 8.0,  "render": render_scene_4,  "trans": "radar_wipe"},
    {"num": 5,  "start": 8.0,  "end": 10.4, "render": render_scene_5,  "trans": "shockwave_flash"}, # 10.4s BEAT DROP
    {"num": 6,  "start": 10.4, "end": 13.8, "render": render_scene_6,  "trans": "radar_wipe"},
    {"num": 7,  "start": 13.8, "end": 16.8, "render": render_scene_7,  "trans": "push_left"},
    {"num": 8,  "start": 16.8, "end": 19.8, "render": render_scene_8,  "trans": "zoom_punch"},
    {"num": 9,  "start": 19.8, "end": 22.0, "render": render_scene_9,  "trans": "push_left"},
    {"num": 10, "start": 22.0, "end": 25.0, "render": render_scene_10, "trans": "zoom_punch"},
    {"num": 11, "start": 25.0, "end": 28.0, "render": render_scene_11, "trans": "push_left"},
    {"num": 12, "start": 28.0, "end": 30.8, "render": render_scene_12, "trans": "crossfade_glow"},
    {"num": 13, "start": 30.8, "end": 34.0, "render": render_scene_13, "trans": "none"},
]

TRANS_HALF = 0.11 # 0.22s total transition (~7 frames)

def render_frame(frame_idx):
    global CURRENT_FRAME_IDX
    CURRENT_FRAME_IDX = frame_idx
    current_sec = frame_idx / float(FPS)
    
    # Check if frame falls within transition window between scene i and scene i+1
    for i in range(len(SCENES) - 1):
        sc_a = SCENES[i]
        sc_b = SCENES[i + 1]
        t_b = sc_a["end"]
        
        if (t_b - TRANS_HALF) <= current_sec < (t_b + TRANS_HALF):
            p = (current_sec - (t_b - TRANS_HALF)) / (2.0 * TRANS_HALF)
            p = min(1.0, max(0.0, p))
            
            # Render Scene A
            rel_sec_a = min(sc_a["end"] - sc_a["start"], current_sec - sc_a["start"])
            dur_a = sc_a["end"] - sc_a["start"]
            rel_prog_a = min(1.0, max(0.0, rel_sec_a / dur_a))
            img_a = sc_a["render"](frame_idx, rel_sec_a, rel_prog_a)
            
            # Render Scene B
            rel_sec_b = max(0.0, current_sec - sc_b["start"])
            dur_b = sc_b["end"] - sc_b["start"]
            rel_prog_b = min(1.0, max(0.0, rel_sec_b / dur_b))
            img_b = sc_b["render"](frame_idx, rel_sec_b, rel_prog_b)
            
            trans_type = sc_a.get("trans", "flash")
            return apply_transition(img_a, img_b, trans_type, p)
            
    # Outside transition window: standard single-scene render
    for sc in SCENES:
        if sc["start"] <= current_sec < sc["end"]:
            rel_sec = current_sec - sc["start"]
            dur = sc["end"] - sc["start"]
            rel_prog = min(1.0, max(0.0, rel_sec / dur))
            return sc["render"](frame_idx, rel_sec, rel_prog)
            
    return render_scene_13(frame_idx, 3.1, 1.0)

def main():
    global CACHE
    CACHE = MediaCache()

    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    print(f"FFmpeg binary: {ffmpeg_exe}")
    print(f"Rendering {TOTAL_FRAMES} frames ({TOTAL_DURATION}s @ {FPS}fps) to {OUTPUT_VIDEO_PATH}...")

    cmd = [
        ffmpeg_exe,
        "-y",
        "-f", "rawvideo",
        "-pix_fmt", "rgb24",
        "-s", f"{WIDTH}x{HEIGHT}",
        "-r", str(FPS),
        "-i", "-",                         # Video from stdin
        "-i", SOUNDTRACK_PATH,              # Uploaded user audio (34.0s)
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "18",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "256k",
        "-shortest",
        OUTPUT_VIDEO_PATH
    ]

    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    t_start = time.time()
    for f in range(TOTAL_FRAMES):
        img_rgb = render_frame(f)
        raw_bytes = img_rgb.tobytes()
        proc.stdin.write(raw_bytes)

        if f % 60 == 0 or f == TOTAL_FRAMES - 1:
            elapsed = time.time() - t_start
            fps_render = (f + 1) / elapsed if elapsed > 0 else 0
            eta = (TOTAL_FRAMES - f - 1) / fps_render if fps_render > 0 else 0
            pct = ((f + 1) / TOTAL_FRAMES) * 100
            print(f"Progress: [{f+1}/{TOTAL_FRAMES}] {pct:.1f}% | Render Speed: {fps_render:.1f} fps | ETA: {eta:.0f}s")

    proc.stdin.close()
    out, err = proc.communicate()

    if proc.returncode != 0:
        print("FFmpeg error:", err.decode("utf-8", errors="ignore"))
        sys.exit(proc.returncode)

    file_size_mb = os.path.getsize(OUTPUT_VIDEO_PATH) / (1024 * 1024)
    print(f"SUCCESS: Rendered 34-second Promo Video to {OUTPUT_VIDEO_PATH} ({file_size_mb:.2f} MB)")

if __name__ == "__main__":
    main()
