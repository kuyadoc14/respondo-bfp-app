import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont

WIDTH = 1920
HEIGHT = 1080

def draw_rushing_firetruck(draw, x, y, scale=1.0, siren_phase=0.0):
    """
    Draws a stylized, high-tech BFP Fire Engine / Firetruck rushing across the screen.
    x, y: Top-left position of the truck.
    scale: Size scale factor.
    siren_phase: Phase for flashing red & blue emergency roof lights.
    """
    w = int(320 * scale)
    h = int(120 * scale)
    
    # 1. Motion Blur / Speed Lines behind the truck
    for i, offset_y in enumerate([h * 0.25, h * 0.5, h * 0.75]):
        line_len = int((80 + (i % 2) * 50) * scale)
        alpha = int(160 - i * 30)
        draw.line([(x - line_len, y + offset_y), (x - 10, y + offset_y)], fill=(206, 32, 41, alpha), width=int(3 * scale))
        draw.line([(x - line_len * 0.7, y + offset_y - 4), (x - 15, y + offset_y - 4)], fill=(255, 255, 255, int(alpha * 0.6)), width=int(1.5 * scale))

    # 2. Main Red Truck Body
    # Main cab & body
    draw.rounded_rectangle([(x, y + int(20 * scale)), (x + w, y + h - int(15 * scale))],
                           radius=int(10 * scale), fill=(206, 32, 41), outline=(255, 80, 80), width=int(2 * scale))
    
    # Cab front bumper & hood (Right side = front of truck)
    cab_w = int(90 * scale)
    cab_x = x + w - cab_w
    draw.rounded_rectangle([(cab_x, y + int(20 * scale)), (x + w, y + h - int(15 * scale))],
                           radius=int(8 * scale), fill=(185, 25, 35))
                           
    # Front bumper
    draw.rounded_rectangle([(x + w - int(8 * scale), y + h - int(35 * scale)), (x + w + int(10 * scale), y + h - int(15 * scale))],
                           radius=int(4 * scale), fill=(180, 185, 195))

    # 3. Windshield & Cab Windows (Tinted dark glass)
    draw.rounded_rectangle([(cab_x + int(15 * scale), y + int(26 * scale)), (x + w - int(12 * scale), y + int(60 * scale))],
                           radius=int(4 * scale), fill=(25, 35, 50), outline=(100, 140, 180), width=int(1.5 * scale))
                           
    # Rear / Equipment body stripe (White reflective BFP chevron stripe)
    stripe_y = y + int(65 * scale)
    draw.rectangle([(x + int(10 * scale), stripe_y), (x + w - int(10 * scale), stripe_y + int(18 * scale))],
                   fill=(255, 255, 255))
    draw.text((x + int(25 * scale), stripe_y + int(2 * scale)), "BFP RESCUE // ENGINE 7", fill=(206, 32, 41))

    # Equipment Roller Shutters (Silver rollup doors)
    for sx in [x + int(15 * scale), x + int(85 * scale), x + int(155 * scale)]:
        draw.rounded_rectangle([(sx, y + int(30 * scale)), (sx + int(55 * scale), stripe_y - int(4 * scale))],
                               radius=int(3 * scale), fill=(70, 75, 85), outline=(110, 115, 125))
        for gy in range(int(y + 35 * scale), int(stripe_y - 6 * scale), int(5 * scale)):
            draw.line([(sx + int(4 * scale), gy), (sx + int(51 * scale), gy)], fill=(45, 48, 55), width=1)

    # 4. Top Ladder & Siren Light Bar
    # Ladder
    draw.line([(x + int(10 * scale), y + int(14 * scale)), (x + w - int(70 * scale), y + int(14 * scale))], fill=(190, 195, 205), width=int(3 * scale))
    draw.line([(x + int(10 * scale), y + int(8 * scale)), (x + w - int(70 * scale), y + int(8 * scale))], fill=(190, 195, 205), width=int(3 * scale))
    for lx in range(int(x + 20 * scale), int(x + w - 75 * scale), int(16 * scale)):
        draw.line([(lx, y + int(8 * scale)), (lx, y + int(14 * scale))], fill=(190, 195, 205), width=int(2 * scale))

    # Roof Siren Light Bar (Flashing Red & Blue)
    siren_x = cab_x + int(20 * scale)
    siren_y = y + int(10 * scale)
    draw.rounded_rectangle([(siren_x, siren_y), (siren_x + int(50 * scale), siren_y + int(10 * scale))],
                           radius=int(3 * scale), fill=(40, 42, 50))
                           
    red_flash = int(math.sin(siren_phase * math.pi * 2) > 0)
    col_l = (255, 30, 40) if red_flash else (80, 10, 15)
    col_r = (30, 140, 255) if not red_flash else (10, 30, 80)
    
    draw.ellipse([(siren_x + int(4 * scale), siren_y - int(4 * scale)), (siren_x + int(18 * scale), siren_y + int(8 * scale))], fill=col_l)
    draw.ellipse([(siren_x + int(32 * scale), siren_y - int(4 * scale)), (siren_x + int(46 * scale), siren_y + int(8 * scale))], fill=col_r)

    # Siren Light Glow Flares
    flare_alpha = int(180 + 70 * math.sin(siren_phase * math.pi * 4))
    if red_flash:
        draw.ellipse([(siren_x - int(10 * scale), siren_y - int(15 * scale)), (siren_x + int(32 * scale), siren_y + int(15 * scale))],
                     outline=(255, 60, 60, flare_alpha), width=int(2 * scale))
    else:
        draw.ellipse([(siren_x + int(18 * scale), siren_y - int(15 * scale)), (siren_x + int(60 * scale), siren_y + int(15 * scale))],
                     outline=(60, 160, 255, flare_alpha), width=int(2 * scale))

    # 5. Headlights Beaming Forward
    hl_y = y + int(65 * scale)
    draw.ellipse([(x + w - int(4 * scale), hl_y), (x + w + int(8 * scale), hl_y + int(18 * scale))], fill=(255, 255, 220))
    # Beam
    beam_len = int(140 * scale)
    beam_poly = [
        (x + w + int(8 * scale), hl_y + int(4 * scale)),
        (x + w + beam_len, hl_y - int(20 * scale)),
        (x + w + beam_len, hl_y + int(50 * scale)),
        (x + w + int(8 * scale), hl_y + int(14 * scale))
    ]
    # Draw transparent beam on overlay if needed

    # 6. Wheels (High-detail tires with rims)
    wheel_r = int(18 * scale)
    wheel_y = y + h - int(12 * scale)
    for wx in [x + int(55 * scale), x + int(125 * scale), x + w - int(40 * scale)]:
        draw.ellipse([(wx - wheel_r, wheel_y - wheel_r), (wx + wheel_r, wheel_y + wheel_r)], fill=(20, 22, 28), outline=(60, 65, 75), width=int(3 * scale))
        draw.ellipse([(wx - wheel_r // 2, wheel_y - wheel_r // 2), (wx + wheel_r // 2, wheel_y + wheel_r // 2)], fill=(160, 165, 175))
        draw.ellipse([(wx - int(4 * scale), wheel_y - int(4 * scale)), (wx + int(4 * scale), wheel_y + int(4 * scale))], fill=(40, 42, 50))

if __name__ == "__main__":
    img = Image.new("RGBA", (WIDTH, HEIGHT), (5, 5, 8, 255))
    draw = ImageDraw.Draw(img)
    # Test firetruck at bottom
    draw_rushing_firetruck(draw, x=750, y=860, scale=1.35, siren_phase=0.25)
    img.convert("RGB").save(r"C:\Users\kerby\.gemini\antigravity\brain\b6d60b3f-3590-413e-9e6c-3166b508cb91\test_firetruck.jpg", quality=95)
    print("Firetruck test saved!")
