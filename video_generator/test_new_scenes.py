import os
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
COLOR_WHITE = (255, 255, 255)
COLOR_MUTED = (165, 168, 185)

import render_video
from render_video import (
    get_font, ease_in_out, ease_out, get_text_anim, blend_color,
    create_base_bg, render_phone_mockup, MediaCache
)

render_video.CACHE = MediaCache()

def render_sleek_esp32_wearable(target_w=340, target_h=460, pulse=0.0):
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
    # Subtle inner bevel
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
    f_bold = get_font(26, anton=True)
    
    # Status Header
    ld.ellipse([(18, 18), (28, 28)], fill=(16, 185, 129))
    ld.text((36, 16), "BLE 5.2 MESH", font=f_micro, fill=(16, 185, 129))
    
    bx = target_w - 60
    by = 17
    ld.rounded_rectangle([(bx, by), (bx + 38, by + 18)], radius=4, outline=(220, 220, 220), width=2)
    ld.rectangle([(bx + 38, by + 5), (bx + 41, by + 13)], fill=(220, 220, 220))
    ld.rectangle([(bx + 3, by + 3), (bx + 30, by + 15)], fill=(16, 185, 129))
    ld.text((bx - 42, by + 1), "98%", font=f_micro, fill=(200, 200, 200))
    
    ld.text((target_w // 2 - 55, 52), "ResponDo", font=f_mid, fill=COLOR_WHITE)
    ld.text((target_w // 2 - 58, 80), "SMART WEARABLE", font=f_micro, fill=COLOR_RED)
    
    # 4. Central Telemetry Card
    card_y = 108
    card_h = 135
    ld.rounded_rectangle([(16, card_y), (target_w - 16, card_y + card_h)],
                         radius=14, fill=(15, 17, 24), outline=(42, 48, 64), width=1)
                         
    ld.text((28, card_y + 14), "STATUS: SYNC ACTIVE", font=f_small, fill=(16, 185, 129))
    ld.text((28, card_y + 44), "1-TOUCH DIRECT RESCUE LINK", font=f_micro, fill=(190, 195, 210))
    
    bpm_val = int(76 + 6 * math.sin(pulse * 3.0))
    ld.text((28, card_y + 75), f"VITAL SENSOR: {bpm_val} BPM", font=f_micro, fill=(245, 158, 11))
    
    ecg_x = 28
    ecg_y = card_y + 115
    ecg_points = [
        (ecg_x, ecg_y), (ecg_x + 25, ecg_y),
        (ecg_x + 32, ecg_y - 12), (ecg_x + 40, ecg_y + 14),
        (ecg_x + 48, ecg_y - 18), (ecg_x + 55, ecg_y + 6),
        (ecg_x + 65, ecg_y), (ecg_x + 110, ecg_y)
    ]
    for i in range(len(ecg_points) - 1):
        ld.line([ecg_points[i], ecg_points[i+1]], fill=(16, 185, 129), width=2)
        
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

def render_test_synced():
    rel_sec = 1.5
    dur = 3.0
    y_shift, txt_alpha = get_text_anim(rel_sec, dur)
    
    bg = create_base_bg(red_tint=0.35, blue_tint=0.25, frame_idx=800)
    draw = ImageDraw.Draw(bg)
    
    f_title = get_font(68, anton=True)
    f_sub = get_font(26, roboto=True)
    
    t1 = "SYNCED."
    t2 = "Screen-free rescue with the ResponDo Smart Wearable."
    b1 = f_title.getbbox(t1)
    b2 = f_sub.getbbox(t2)
    draw.text((WIDTH // 2 - (b1[2] - b1[0]) // 2, 45 + y_shift), t1, font=f_title, fill=blend_color(COLOR_RED, txt_alpha))
    draw.text((WIDTH // 2 - (b2[2] - b2[0]) // 2, 135 + y_shift), t2, font=f_sub, fill=blend_color(COLOR_WHITE, txt_alpha))
    
    phone_x = WIDTH // 2 - 450
    wear_x = WIDTH // 2 + 90
    phone_y = 230 + int(math.sin(rel_sec * 2.0) * 6)
    wear_y = 210 - int(math.sin(rel_sec * 2.0) * 6)
    
    s_frame = render_video.CACHE.get_frame("sos", rel_sec, loop=True)
    phone = render_phone_mockup(s_frame, target_w=310, target_h=680, glow_color=COLOR_RED, glow_alpha=90)
    bg.paste(phone, (phone_x, phone_y), phone)
    
    wearable = render_sleek_esp32_wearable(target_w=320, target_h=490, pulse=math.sin(rel_sec * 4.0))
    bg.paste(wearable, (wear_x, wear_y), wearable)
    
    sync_layer = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(sync_layer)
    p_cen_x = phone_x + 310
    w_cen_x = wear_x + 50
    center_y = 570
    
    # 1. Concentric RF Data Wave Arcs
    for wave_offset in [0.0, 0.33, 0.66]:
        w_prog = (rel_sec * 1.5 + wave_offset) % 1.0
        wave_x = int(p_cen_x + w_prog * (w_cen_x - p_cen_x))
        wave_alpha = int(220 * math.sin(w_prog * math.pi))
        sdraw.arc([(wave_x - 30, center_y - 45), (wave_x + 30, center_y + 45)],
                  start=280, end=440, fill=(16, 185, 129, wave_alpha), width=3)
                  
    sdraw.line([(p_cen_x, center_y), (w_cen_x, center_y)], fill=(16, 185, 129, 90), width=2)
    
    mid_x = (p_cen_x + w_cen_x) // 2
    b_w = 260
    b_h = 56
    sdraw.rounded_rectangle([(mid_x - b_w // 2, center_y - b_h // 2), (mid_x + b_w // 2, center_y + b_h // 2)],
                            radius=12, fill=(10, 16, 22, 230), outline=(16, 185, 129, 200), width=2)
                            
    sdraw.ellipse([(mid_x - b_w // 2 + 16, center_y - 6), (mid_x - b_w // 2 + 28, center_y + 6)], fill=(16, 185, 129))
    sdraw.text((mid_x - b_w // 2 + 36, center_y - 18), "BLE 5.2 ACTIVE LINK", font=get_font(13, bold=True), fill=(16, 185, 129))
    sdraw.text((mid_x - b_w // 2 + 36, center_y + 1), "LATENCY: 8ms // 2.4GHz", font=get_font(11, medium=True), fill=(165, 168, 185))
    
    bg = Image.alpha_composite(bg, sync_layer)
    return bg.convert("RGB")

def render_test_emergency_happened():
    """Scene 3 Overhaul: Mini animation of an emergency occurring (Victim vs Bystander)."""
    rel_sec = 1.0
    dur = 2.0
    y_shift, txt_alpha = get_text_anim(rel_sec, dur)
    
    strobe_freq = rel_sec * 8.0
    red_f = 0.5 + 0.5 * math.sin(strobe_freq * math.pi * 2)
    blue_f = 0.5 + 0.5 * math.cos(strobe_freq * math.pi * 2)
    
    bg = create_base_bg(red_tint=red_f * 0.45, blue_tint=blue_f * 0.45, frame_idx=120)
    draw = ImageDraw.Draw(bg)
    
    f_sub = get_font(18, bold=True)
    f_title = get_font(56, roboto=True)
    f_card_title = get_font(26, anton=True)
    f_body = get_font(16, semibold=True)
    f_micro = get_font(13, medium=True)
    
    # 1. Top Emergency Incident Banner
    top_w = 640
    top_h = 44
    top_x = WIDTH // 2 - top_w // 2
    top_y = 60 + y_shift
    draw.rounded_rectangle([(top_x, top_y), (top_x + top_w, top_y + top_h)], radius=10,
                           fill=(35, 10, 15, 230), outline=COLOR_RED, width=2)
    # Siren blinking dot
    siren_col = COLOR_RED if int(rel_sec * 10) % 2 == 0 else (255, 255, 255)
    draw.ellipse([(top_x + 18, top_y + 14), (top_x + 34, top_y + 30)], fill=siren_col)
    draw.text((top_x + 48, top_y + 12), "CRITICAL INCIDENT DETECTED // EMERGENCY REPORT ACTIVE", font=f_sub, fill=COLOR_WHITE)
    
    # 2. Headline
    head_text = "Whether you're the victim or a bystander."
    hb = f_title.getbbox(head_text)
    draw.text((WIDTH // 2 - (hb[2] - hb[0]) // 2, 130 + y_shift), head_text, font=f_title, fill=blend_color(COLOR_WHITE, txt_alpha))
    
    # Subtitle prompt
    sub_prompt = "Two specialized modes engineered to instantly connect you to the Bureau of Fire Protection."
    sb = f_micro.getbbox(sub_prompt)
    draw.text((WIDTH // 2 - (sb[2] - sb[0]) // 2, 210 + y_shift), sub_prompt, font=f_micro, fill=blend_color(COLOR_MUTED, txt_alpha))
    
    # 3. Two Large Simulated Emergency Scenario Cards
    card_w = 480
    card_h = 490
    card_y = 265 + y_shift
    
    # LEFT CARD: VICTIM IN CRISIS SCENARIO
    vx = WIDTH // 2 - card_w - 30
    draw.rounded_rectangle([(vx, card_y), (vx + card_w, card_y + card_h)], radius=20,
                           fill=(22, 12, 16, 240), outline=COLOR_RED, width=2)
                           
    # Card Header Pill
    draw.rounded_rectangle([(vx + 25, card_y + 25), (vx + 220, card_y + 68)], radius=10, fill=(60, 15, 20))
    draw.ellipse([(vx + 40, card_y + 40), (vx + 54, card_y + 54)], fill=COLOR_RED)
    draw.text((vx + 66, card_y + 34), "VICTIM SOS", font=f_card_title, fill=COLOR_WHITE)
    
    # Simulated Emergency Incident Data
    draw.text((vx + 28, card_y + 90), "SCENARIO: TRAPPED / INJURED", font=f_body, fill=COLOR_RED)
    draw.text((vx + 28, card_y + 120), "One-touch triggers immediate response when seconds count.", font=f_micro, fill=COLOR_MUTED)
    
    # Heartbeat ECG Monitor Box
    ecg_box_y = card_y + 160
    draw.rounded_rectangle([(vx + 25, ecg_box_y), (vx + card_w - 25, ecg_box_y + 120)], radius=12, fill=(12, 10, 14), outline=(70, 25, 30))
    draw.text((vx + 40, ecg_box_y + 14), "VITAL TELEMETRY: HIGH HEART RATE", font=f_micro, fill=(245, 158, 11))
    draw.text((vx + 40, ecg_box_y + 36), "128 BPM // SHOCK DETECTED", font=f_sub, fill=COLOR_WHITE)
    # Animated ECG line
    base_ecg_y = ecg_box_y + 85
    points = [
        (vx + 40, base_ecg_y), (vx + 90, base_ecg_y),
        (vx + 110, base_ecg_y - 25), (vx + 125, base_ecg_y + 20),
        (vx + 140, base_ecg_y - 35), (vx + 155, base_ecg_y + 10),
        (vx + 175, base_ecg_y), (vx + 250, base_ecg_y),
        (vx + 270, base_ecg_y - 25), (vx + 285, base_ecg_y + 20),
        (vx + 300, base_ecg_y - 35), (vx + 315, base_ecg_y + 10),
        (vx + 335, base_ecg_y), (vx + card_w - 40, base_ecg_y)
    ]
    for i in range(len(points) - 1):
        draw.line([points[i], points[i+1]], fill=COLOR_RED, width=3)
        
    # Auto-transmit GPS badge
    draw.rounded_rectangle([(vx + 25, card_y + 300), (vx + card_w - 25, card_y + 380)], radius=12, fill=(14, 18, 24), outline=(45, 55, 75))
    draw.text((vx + 40, card_y + 316), "AUTO-GPS DISPATCH TRANSMIT", font=f_body, fill=COLOR_WHITE)
    draw.text((vx + 40, card_y + 346), "Exact Coordinates & Medical ID locked", font=f_micro, fill=(16, 185, 129))
    
    # Urgent Callout Button
    draw.rounded_rectangle([(vx + 25, card_y + 405), (vx + card_w - 25, card_y + 465)], radius=12, fill=COLOR_RED)
    draw.text((vx + card_w // 2 - 80, card_y + 424), "AUTO-CALL 911 / BFP", font=f_sub, fill=COLOR_WHITE)
    
    # RIGHT CARD: BYSTANDER WITNESS SCENARIO
    bx = WIDTH // 2 + 30
    draw.rounded_rectangle([(bx, card_y), (bx + card_w, card_y + card_h)], radius=20,
                           fill=(12, 18, 28, 240), outline=COLOR_BLUE, width=2)
                           
    draw.rounded_rectangle([(bx + 25, card_y + 25), (bx + 270, card_y + 68)], radius=10, fill=(15, 35, 75))
    draw.ellipse([(bx + 40, card_y + 40), (bx + 54, card_y + 54)], fill=COLOR_BLUE)
    draw.text((bx + 66, card_y + 34), "BYSTANDER WITNESS", font=f_card_title, fill=COLOR_WHITE)
    
    draw.text((bx + 28, card_y + 90), "SCENARIO: EYEWITNESS AT SCENE", font=f_body, fill=COLOR_BLUE)
    draw.text((bx + 28, card_y + 120), "Capture photos, scene video, and exact fire scale live.", font=f_micro, fill=COLOR_MUTED)
    
    # Camera Viewfinder Box
    vf_box_y = card_y + 160
    draw.rounded_rectangle([(bx + 25, vf_box_y), (bx + card_w - 25, vf_box_y + 120)], radius=12, fill=(10, 14, 22), outline=(30, 60, 110))
    # Viewfinder Corner Brackets
    vl = 15
    # TL
    draw.line([(bx + 45, vf_box_y + 20), (bx + 45 + vl, vf_box_y + 20)], fill=COLOR_BLUE, width=2)
    draw.line([(bx + 45, vf_box_y + 20), (bx + 45, vf_box_y + 20 + vl)], fill=COLOR_BLUE, width=2)
    # TR
    draw.line([(bx + card_w - 45, vf_box_y + 20), (bx + card_w - 45 - vl, vf_box_y + 20)], fill=COLOR_BLUE, width=2)
    draw.line([(bx + card_w - 45, vf_box_y + 20), (bx + card_w - 45, vf_box_y + 20 + vl)], fill=COLOR_BLUE, width=2)
    # BL
    draw.line([(bx + 45, vf_box_y + 100), (bx + 45 + vl, vf_box_y + 100)], fill=COLOR_BLUE, width=2)
    draw.line([(bx + 45, vf_box_y + 100), (bx + 45, vf_box_y + 100 - vl)], fill=COLOR_BLUE, width=2)
    # BR
    draw.line([(bx + card_w - 45, vf_box_y + 100), (bx + card_w - 45 - vl, vf_box_y + 100)], fill=COLOR_BLUE, width=2)
    draw.line([(bx + card_w - 45, vf_box_y + 100), (bx + card_w - 45, vf_box_y + 100 - vl)], fill=COLOR_BLUE, width=2)
    
    # Center reticle & text
    draw.ellipse([(bx + card_w // 2 - 12, vf_box_y + 60 - 12), (bx + card_w // 2 + 12, vf_box_y + 60 + 12)], outline=COLOR_BLUE, width=2)
    draw.text((bx + 75, vf_box_y + 50), "LIVE CAMERA EVIDENCE UPLINK", font=f_body, fill=COLOR_WHITE)
    draw.text((bx + 75, vf_box_y + 75), "RECORDING: 1080P // STREAMING TO BFP CAD", font=f_micro, fill=(16, 185, 129))
    
    # Crowd-sourced fire assessment badge
    draw.rounded_rectangle([(bx + 25, card_y + 300), (bx + card_w - 25, card_y + 380)], radius=12, fill=(14, 18, 24), outline=(45, 55, 75))
    draw.text((bx + 40, card_y + 316), "AI HAZARD TRIAGE RECOGNITION", font=f_body, fill=COLOR_WHITE)
    draw.text((bx + 40, card_y + 346), "Structural Fire // Class A & B Fire Hazard", font=f_micro, fill=(245, 158, 11))
    
    # Upload Evidence Button
    draw.rounded_rectangle([(bx + 25, card_y + 405), (bx + card_w - 25, card_y + 465)], radius=12, fill=COLOR_BLUE)
    draw.text((bx + card_w // 2 - 80, card_y + 424), "UPLOAD LIVE EVIDENCE", font=f_sub, fill=COLOR_WHITE)
    
    return bg.convert("RGB")

def render_test_one_touch():
    """Scene 5 Overhaul: Hero One-Touch SOS Button Press Animation."""
    rel_sec = 1.6
    rel_progress = 0.65
    dur = 2.4
    y_shift, txt_alpha = get_text_anim(rel_sec, dur)
    
    pulse = math.sin(rel_sec * 6.0)
    bg = create_base_bg(pulse=pulse, red_tint=0.55, frame_idx=270)
    draw = ImageDraw.Draw(bg)
    
    f_huge = get_font(104, anton=True)
    f_sub = get_font(32, roboto=True)
    f_sos = get_font(56, anton=True)
    f_micro = get_font(16, bold=True)
    
    # Top Headline with kinetic punch
    t1 = "...one touch."
    b1 = f_huge.getbbox(t1)
    w1 = b1[2] - b1[0]
    draw.text((WIDTH // 2 - w1 // 2 + 4, 110 + y_shift + 4), t1, font=f_huge, fill=blend_color(COLOR_RED, txt_alpha * 0.5))
    draw.text((WIDTH // 2 - w1 // 2, 110 + y_shift), t1, font=f_huge, fill=blend_color(COLOR_WHITE, txt_alpha))
    
    # Subtitle
    t2 = "...one instant life-saving signal."
    b2 = f_sub.getbbox(t2)
    w2 = b2[2] - b2[0]
    draw.text((WIDTH // 2 - w2 // 2, 225 + y_shift), t2, font=f_sub, fill=blend_color(COLOR_RED_GLOW, txt_alpha))
    
    # Center Hero Animated SOS Button
    cx, cy = WIDTH // 2, 570 + y_shift
    
    # Press compression effect
    press_val = min(1.0, max(0.0, (rel_sec - 0.8) / 0.4))
    press_scale = 1.0 - 0.08 * math.sin(press_val * math.pi)
    btn_r = int(145 * press_scale)
    
    # 1. Multiple Outer Radar Shockwave Rings Detonating from Touch
    for r_base in [180, 260, 360, 480]:
        r_dyn = int((r_base + rel_progress * 180))
        r_alpha = int(max(0, (1.0 - (r_dyn / 600.0)) * 200 * txt_alpha))
        draw.ellipse([(cx - r_dyn, cy - r_dyn), (cx + r_dyn, cy + r_dyn)],
                     outline=(*COLOR_RED, r_alpha), width=3)
                     
    # 2. Glowing Halo Base
    halo_layer = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    hdraw = ImageDraw.Draw(halo_layer)
    hdraw.ellipse([(cx - btn_r - 25, cy - btn_r - 25), (cx + btn_r + 25, cy + btn_r + 25)],
                  fill=(206, 32, 41, int(120 * txt_alpha)))
    bg = Image.alpha_composite(bg, halo_layer)
    draw = ImageDraw.Draw(bg)
    
    # 3. Outer Titanium Ring
    draw.ellipse([(cx - btn_r - 12, cy - btn_r - 12), (cx + btn_r + 12, cy + btn_r + 12)],
                 fill=(25, 26, 34), outline=(65, 70, 85), width=3)
                 
    # 4. Circular Progress Arc (Hold to SOS charging)
    arc_deg = int(rel_progress * 360)
    draw.arc([(cx - btn_r - 6, cy - btn_r - 6), (cx + btn_r + 6, cy + btn_r + 6)],
             start=-90, end=-90 + arc_deg, fill=(255, 255, 255), width=5)
             
    # 5. Core Crimson SOS Button
    core_col = (225, 30, 40) if press_val > 0.5 else (185, 25, 35)
    draw.ellipse([(cx - btn_r, cy - btn_r), (cx + btn_r, cy + btn_r)],
                 fill=core_col, outline=(255, 100, 110), width=4)
                 
    # Inner Radial Highlights
    draw.ellipse([(cx - btn_r + 25, cy - btn_r + 20), (cx + btn_r - 25, cy - btn_r + 80)],
                 fill=(255, 255, 255, 40))
                 
    # Flame icon / SOS text
    sos_text = "SOS"
    sb = f_sos.getbbox(sos_text)
    draw.text((cx - (sb[2] - sb[0]) // 2, cy - 45), sos_text, font=f_sos, fill=COLOR_WHITE)
    draw.text((cx - 65, cy + 25), "HOLD TO ALERT", font=f_micro, fill=(255, 220, 225))
    
    # 6. Virtual Touch Reticle (Finger Press Indicator)
    if press_val > 0.2:
        touch_alpha = int(240 * math.sin(press_val * math.pi))
        touch_layer = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
        tdraw = ImageDraw.Draw(touch_layer)
        # Touch ripple rings
        tdraw.ellipse([(cx - 45, cy - 45), (cx + 45, cy + 45)], outline=(255, 255, 255, touch_alpha), width=3)
        tdraw.ellipse([(cx - 75, cy - 75), (cx + 75, cy + 75)], outline=(206, 32, 41, int(touch_alpha * 0.8)), width=2)
        tdraw.ellipse([(cx - 15, cy - 15), (cx + 15, cy + 15)], fill=(255, 255, 255, touch_alpha))
        bg = Image.alpha_composite(bg, touch_layer)
        draw = ImageDraw.Draw(bg)
        
    # Bottom HUD Status
    draw.rounded_rectangle([(cx - 180, cy + btn_r + 45), (cx + 180, cy + btn_r + 85)], radius=10, fill=(15, 17, 24), outline=COLOR_RED)
    draw.text((cx - 150, cy + btn_r + 56), "SIGNAL LOCK: TRANSMITTING TO BFP", font=f_micro, fill=(16, 185, 129))
    
    return bg.convert("RGB")

if __name__ == "__main__":
    artifact_dir = r"C:\Users\kerby\.gemini\antigravity\brain\b6d60b3f-3590-413e-9e6c-3166b508cb91"
    
    img1 = render_test_synced()
    img1.save(os.path.join(artifact_dir, "test_synced_overhaul.jpg"), quality=95)
    print("Saved test_synced_overhaul.jpg")
    
    img2 = render_test_emergency_happened()
    img2.save(os.path.join(artifact_dir, "test_emergency_happened.jpg"), quality=95)
    print("Saved test_emergency_happened.jpg")
    
    img3 = render_test_one_touch()
    img3.save(os.path.join(artifact_dir, "test_one_touch_press.jpg"), quality=95)
    print("Saved test_one_touch_press.jpg")
