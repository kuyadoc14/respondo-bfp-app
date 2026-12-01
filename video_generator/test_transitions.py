import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance

WIDTH = 1920
HEIGHT = 1080

def ease_in_out_cubic(x):
    return 4 * x * x * x if x < 0.5 else 1 - math.pow(-2 * x + 2, 3) / 2

def transition_flash(img_a, img_b, p, flash_color=(255, 240, 240)):
    """
    Kinetic optical strobe flash.
    p in [0, 1]. Peaking at p = 0.5 with high intensity white/tinted bloom.
    """
    if p < 0.5:
        u = p / 0.5 # 0 -> 1
        base = img_a.copy()
        # Scale up slightly for impact zoom
        scale = 1.0 + 0.04 * u
        if scale > 1.0:
            sw, sh = int(WIDTH * scale), int(HEIGHT * scale)
            scaled = base.resize((sw, sh), Image.BILINEAR)
            x0 = (sw - WIDTH) // 2
            y0 = (sh - HEIGHT) // 2
            base = scaled.crop((x0, y0, x0 + WIDTH, y0 + HEIGHT))
        
        flash_alpha = int(255 * (u ** 1.8) * 0.95)
        flash_layer = Image.new("RGBA", (WIDTH, HEIGHT), (*flash_color, flash_alpha))
        base = base.convert("RGBA")
        return Image.alpha_composite(base, flash_layer).convert("RGB")
    else:
        u = (p - 0.5) / 0.5 # 0 -> 1
        base = img_b.copy()
        # Settle from slight scale
        scale = 1.04 - 0.04 * (1.0 - (1.0 - u)**2)
        if scale > 1.0:
            sw, sh = int(WIDTH * scale), int(HEIGHT * scale)
            scaled = base.resize((sw, sh), Image.BILINEAR)
            x0 = (sw - WIDTH) // 2
            y0 = (sh - HEIGHT) // 2
            base = scaled.crop((x0, y0, x0 + WIDTH, y0 + HEIGHT))
        
        flash_alpha = int(255 * ((1.0 - u) ** 1.8) * 0.95)
        flash_layer = Image.new("RGBA", (WIDTH, HEIGHT), (*flash_color, flash_alpha))
        base = base.convert("RGBA")
        return Image.alpha_composite(base, flash_layer).convert("RGB")

def transition_push_left(img_a, img_b, p):
    """
    Kinetic whip-pan push left with red glowing seam line.
    """
    e = ease_in_out_cubic(p)
    offset = int(e * WIDTH)
    
    out = Image.new("RGBA", (WIDTH, HEIGHT), (5, 5, 8, 255))
    out.paste(img_a, (-offset, 0))
    out.paste(img_b, (WIDTH - offset, 0))
    
    # Draw sleek glowing red seam line at transition boundary
    seam_x = WIDTH - offset
    if 0 < seam_x < WIDTH:
        draw = ImageDraw.Draw(out)
        # Translucent glow
        glow_layer = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
        glow_draw = ImageDraw.Draw(glow_layer)
        glow_draw.line([(seam_x, 0), (seam_x, HEIGHT)], fill=(206, 32, 41, 140), width=8)
        glow_draw.line([(seam_x, 0), (seam_x, HEIGHT)], fill=(255, 255, 255, 220), width=2)
        out = Image.alpha_composite(out, glow_layer)
        
    return out.convert("RGB")

def transition_radar_wipe(img_a, img_b, p):
    """
    Signature ResponDo circular radar iris expansion with glowing red perimeter shockwave.
    """
    diag = math.hypot(WIDTH / 2, HEIGHT / 2) # ~1102
    r = int(p ** 1.25 * (diag + 80))
    cx, cy = WIDTH // 2, HEIGHT // 2
    
    # Mask for img_b
    mask = Image.new("L", (WIDTH, HEIGHT), 0)
    dmask = ImageDraw.Draw(mask)
    dmask.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
    
    composite = Image.composite(img_b, img_a, mask)
    
    # Add glowing shockwave ring at boundary
    if 10 < r < diag + 60:
        ring_layer = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
        dring = ImageDraw.Draw(ring_layer)
        alpha = int(220 * (1.0 - (p ** 3)))
        dring.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(206, 32, 41, alpha), width=6)
        dring.ellipse([cx - r - 2, cy - r - 2, cx + r + 2, cy + r + 2], outline=(255, 80, 80, int(alpha * 0.7)), width=2)
        composite = Image.alpha_composite(composite.convert("RGBA"), ring_layer).convert("RGB")
        
    return composite

def transition_zoom_punch(img_a, img_b, p):
    """
    Dynamic zoom punch transition with luminous center bloom.
    """
    if p < 0.5:
        u = p / 0.5
        scale = 1.0 + 0.15 * (u ** 1.5)
        sw, sh = int(WIDTH * scale), int(HEIGHT * scale)
        scaled = img_a.resize((sw, sh), Image.BILINEAR)
        x0 = (sw - WIDTH) // 2
        y0 = (sh - HEIGHT) // 2
        base = scaled.crop((x0, y0, x0 + WIDTH, y0 + HEIGHT)).convert("RGBA")
        # Fade out
        fade_alpha = int(255 * (u ** 1.5) * 0.6)
        fade_layer = Image.new("RGBA", (WIDTH, HEIGHT), (5, 5, 8, fade_alpha))
        return Image.alpha_composite(base, fade_layer).convert("RGB")
    else:
        u = (p - 0.5) / 0.5
        scale = 1.15 - 0.15 * ease_in_out_cubic(u)
        sw, sh = int(WIDTH * scale), int(HEIGHT * scale)
        scaled = img_b.resize((sw, sh), Image.BILINEAR)
        x0 = (sw - WIDTH) // 2
        y0 = (sh - HEIGHT) // 2
        base = scaled.crop((x0, y0, x0 + WIDTH, y0 + HEIGHT)).convert("RGBA")
        fade_alpha = int(255 * ((1.0 - u) ** 1.5) * 0.6)
        fade_layer = Image.new("RGBA", (WIDTH, HEIGHT), (5, 5, 8, fade_alpha))
        return Image.alpha_composite(base, fade_layer).convert("RGB")

def transition_crossfade_glow(img_a, img_b, p):
    """
    Luminous filmic cross-dissolve with ambient red/orange warm glow.
    """
    blended = Image.blend(img_a, img_b, p)
    # Peak glow at p = 0.5
    glow_strength = math.sin(p * math.pi)
    if glow_strength > 0.05:
        glow_alpha = int(glow_strength * 60)
        glow_layer = Image.new("RGBA", (WIDTH, HEIGHT), (206, 50, 40, glow_alpha))
        blended = Image.alpha_composite(blended.convert("RGBA"), glow_layer).convert("RGB")
    return blended

if __name__ == "__main__":
    import time
    a = Image.new("RGB", (WIDTH, HEIGHT), (20, 20, 30))
    b = Image.new("RGB", (WIDTH, HEIGHT), (120, 20, 20))
    
    t0 = time.time()
    for p in [0.1, 0.3, 0.5, 0.7, 0.9]:
        transition_flash(a, b, p)
        transition_push_left(a, b, p)
        transition_radar_wipe(a, b, p)
        transition_zoom_punch(a, b, p)
        transition_crossfade_glow(a, b, p)
    t1 = time.time()
    print(f"25 transition frames rendered in {t1 - t0:.3f}s ({(t1-t0)/25*1000:.1f}ms per frame)")
