import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont

WIDTH = 1920
HEIGHT = 1080

COLOR_BG_DARK = (4, 4, 7)
COLOR_RED = (206, 32, 41)
COLOR_RED_GLOW = (255, 60, 70)
COLOR_BLUE = (30, 136, 229)
COLOR_GREEN = (16, 185, 129)

Y_GRID, X_GRID = np.ogrid[:HEIGHT, :WIDTH]

def make_gaussian_mask(cx, cy, sigma):
    dist_sq = (X_GRID - cx)**2 + (Y_GRID - cy)**2
    return np.exp(-dist_sq / (2.0 * sigma**2)).astype(np.float32)

MASK_CENTER = make_gaussian_mask(WIDTH // 2, HEIGHT // 2, 480)
MASK_VIGNETTE = 1.0 - make_gaussian_mask(WIDTH // 2, HEIGHT // 2, 850) * 0.4
MASK_TOP_RIGHT = make_gaussian_mask(WIDTH - 380, 220, 360)

# Precompute floating particles
NUM_PARTICLES = 36
np.random.seed(42)
PARTICLE_SEEDS = [
    {
        "base_x": float(np.random.uniform(100, WIDTH - 100)),
        "base_y": float(np.random.uniform(100, HEIGHT - 100)),
        "speed_y": float(np.random.uniform(15, 45)),
        "speed_x": float(np.random.uniform(-10, 10)),
        "size": float(np.random.choice([1.5, 2.0, 2.5, 3.0])),
        "alpha": float(np.random.uniform(0.25, 0.75)),
        "color": str(np.random.choice(["red", "warm_white", "amber"]))
    }
    for _ in range(NUM_PARTICLES)
]

def create_enhanced_bg(frame_idx=0, pulse=0.0, red_tint=0.0, blue_tint=0.0, green_tint=0.0, show_telemetry=True):
    t_sec = frame_idx / 30.0
    
    # Base obsidian dark field
    base = np.zeros((HEIGHT, WIDTH, 3), dtype=np.float32)
    center_lift = make_gaussian_mask(WIDTH // 2, HEIGHT // 2, 600)[:, :, None] * 8.0
    base[:, :] = [COLOR_BG_DARK[0], COLOR_BG_DARK[1], COLOR_BG_DARK[2]] + center_lift
    
    # Red accent glow
    if red_tint > 0.01:
        a = (red_tint * (0.85 + 0.25 * pulse) * MASK_CENTER)[:, :, None]
        tint = np.array(COLOR_RED, dtype=np.float32)
        base = base * (1.0 - a) + tint * a
        
    # Blue accent glow
    if blue_tint > 0.01:
        a = (blue_tint * MASK_TOP_RIGHT)[:, :, None]
        tint = np.array(COLOR_BLUE, dtype=np.float32)
        base = base * (1.0 - a) + tint * a
        
    # Green relief glow
    if green_tint > 0.01:
        a = (green_tint * MASK_CENTER)[:, :, None]
        tint = np.array(COLOR_GREEN, dtype=np.float32)
        base = base * (1.0 - a) + tint * a
        
    # Dark corner vignette
    vig = (1.0 - MASK_VIGNETTE * 0.5)[:, :, None]
    base = base * vig
    
    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")
    draw = ImageDraw.Draw(img)
    
    # 1. High-Tech Grid with micro crosshairs at intersections
    grid_spacing = 96
    cx, cy = WIDTH // 2, HEIGHT // 2
    
    for x in range(0, WIDTH + 1, grid_spacing):
        dist_x = abs(x - cx) / float(cx)
        alpha = int(32 * (1.0 - dist_x * 0.6))
        draw.line([(x, 0), (x, HEIGHT)], fill=(28, 30, 44, alpha), width=1)
        
    for y in range(0, HEIGHT + 1, grid_spacing):
        dist_y = abs(y - cy) / float(cy)
        alpha = int(32 * (1.0 - dist_y * 0.6))
        draw.line([(0, y), (WIDTH, y)], fill=(28, 30, 44, alpha), width=1)
        
    # Micro crosshairs '+' at grid intersections
    cross_layer = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    cdraw = ImageDraw.Draw(cross_layer)
    for x in range(grid_spacing, WIDTH, grid_spacing * 2):
        for y in range(grid_spacing, HEIGHT, grid_spacing * 2):
            d_center = math.hypot(x - cx, y - cy)
            if d_center < 750:
                c_alpha = int(55 * (1.0 - d_center / 850.0))
                cdraw.line([(x - 3, y), (x + 3, y)], fill=(206, 32, 41, c_alpha), width=1)
                cdraw.line([(x, y - 3), (x, y + 3)], fill=(206, 32, 41, c_alpha), width=1)
    img = Image.alpha_composite(img, cross_layer)
    
    # 2. Concentric Tactical Radar Range Rings
    radar_layer = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    rdraw = ImageDraw.Draw(radar_layer)
    angle_rad = (t_sec * 0.15) % (2 * math.pi)
    
    for r in [260, 520, 780]:
        r_alpha = int(24 + 10 * math.sin(t_sec * 1.5 + r))
        rdraw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(206, 32, 41, r_alpha), width=1)
        for deg in [0, 45, 90, 135, 180, 225, 270, 315]:
            rad = math.radians(deg) + angle_rad * 0.1
            tx1 = cx + int((r - 5) * math.cos(rad))
            ty1 = cy + int((r - 5) * math.sin(rad))
            tx2 = cx + int((r + 5) * math.cos(rad))
            ty2 = cy + int((r + 5) * math.sin(rad))
            rdraw.line([(tx1, ty1), (tx2, ty2)], fill=(206, 32, 41, int(r_alpha * 1.5)), width=1)
            
    img = Image.alpha_composite(img, radar_layer)
    
    # 3. Floating Cinematic Dust / Rescue Ember Particles
    particle_layer = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    pdraw = ImageDraw.Draw(particle_layer)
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
            
        pdraw.ellipse([px - sz, py - sz, px + sz, py + sz], fill=col)
        
    img = Image.alpha_composite(img, particle_layer)
    
    # 4. Subtle Tactical Corner Brackets & Telemetry
    if show_telemetry:
        hud_layer = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
        hdraw = ImageDraw.Draw(hud_layer)
        
        bracket_len = 16
        bracket_col = (206, 32, 41, 65)
        # Top-Left
        hdraw.line([(45, 45), (45 + bracket_len, 45)], fill=bracket_col, width=2)
        hdraw.line([(45, 45), (45, 45 + bracket_len)], fill=bracket_col, width=2)
        # Top-Right
        hdraw.line([(WIDTH - 45, 45), (WIDTH - 45 - bracket_len, 45)], fill=bracket_col, width=2)
        hdraw.line([(WIDTH - 45, 45), (WIDTH - 45, 45 + bracket_len)], fill=bracket_col, width=2)
        # Bottom-Left
        hdraw.line([(45, HEIGHT - 45), (45 + bracket_len, HEIGHT - 45)], fill=bracket_col, width=2)
        hdraw.line([(45, HEIGHT - 45), (45, HEIGHT - 45 - bracket_len)], fill=bracket_col, width=2)
        # Bottom-Right
        hdraw.line([(WIDTH - 45, HEIGHT - 45), (WIDTH - 45 - bracket_len, HEIGHT - 45)], fill=bracket_col, width=2)
        hdraw.line([(WIDTH - 45, HEIGHT - 45), (WIDTH - 45, HEIGHT - 45 - bracket_len)], fill=bracket_col, width=2)
        
        try:
            font_path = r"video_generator\Montserrat-Medium.ttf"
            font_micro = ImageFont.truetype(font_path, 11)
            telemetry_text = "RESPONDO BFP // COMMAND NET ACTIVE // LAT 14.1128° N  LON 122.9553° E"
            hdraw.text((65, HEIGHT - 48), telemetry_text, fill=(165, 168, 185, 45), font=font_micro)
            time_str = f"SYS_T+{t_sec:05.2f}s"
            hdraw.text((WIDTH - 160, HEIGHT - 48), time_str, fill=(206, 32, 41, 55), font=font_micro)
        except Exception:
            pass
            
        img = Image.alpha_composite(img, hud_layer)
        
    return img

if __name__ == "__main__":
    test_img = create_enhanced_bg(frame_idx=150, pulse=0.4, red_tint=0.25)
    test_img.convert("RGB").save(r"C:\Users\kerby\.gemini\antigravity\brain\b6d60b3f-3590-413e-9e6c-3166b508cb91\sample_enhanced_bg.jpg", quality=95)
    print("Sample enhanced background saved successfully!")
