import sys
import os
sys.path.append(os.path.dirname(__file__))
import render_video
from PIL import Image, ImageDraw

img = Image.new('RGB', (1920, 1080), (0,0,0))
d = ImageDraw.Draw(img)

def check_scene(name, elements):
    print(f"=== {name} ===")
    boxes = []
    for text, font, pos in elements:
        bbox = d.textbbox(pos, text, font=font)
        boxes.append((text, pos, bbox))
        print(f"  [{text[:28]}...] pos_y={pos[1]} -> actual bbox: top={bbox[1]}, bottom={bbox[3]}")
    for i in range(len(boxes) - 1):
        t1, p1, b1 = boxes[i]
        t2, p2, b2 = boxes[i+1]
        gap = b2[1] - b1[3]
        status = 'OVERLAP!' if gap <= 0 else f'OK (gap={gap}px)'
        print(f"    Gap between '{t1[:18]}' and '{t2[:18]}': {status}")

# Scene 8
f_head8 = render_video.get_font(58, anton=True)
f_desc8 = render_video.get_font(24, roboto=True)
check_scene('Scene 8 (Adjusted)', [
    ('VITAL TELEMETRY', render_video.get_font(15, bold=True), (780, 175)),
    ('MEDICAL PROFILE', f_head8, (780, 225)),
    ('Automatically transmits your exact GPS and vital medical', f_desc8, (780, 315)),
    ('profile so responders arrive fully prepared.', f_desc8, (780, 350))
])

# Scene 9
f_title9 = render_video.get_font(62, anton=True)
f_sub9 = render_video.get_font(26, roboto=True)
check_scene('Scene 9 (Adjusted)', [
    ('Victim or Bystander.', f_title9, (960, 40)),
    ('Every angle, reported live.', f_sub9, (960, 135))
])

# Scene 11
f_title11 = render_video.get_font(62, anton=True)
f_sub11 = render_video.get_font(26, roboto=True)
check_scene('Scene 11 (Adjusted)', [
    ('SYNCED.', f_title11, (960, 45)),
    ('Screen-free rescue with the ResponDo Smart Wearable.', f_sub11, (960, 135))
])

# Scene 12
f_title12 = render_video.get_font(62, anton=True)
f_sub12 = render_video.get_font(26, roboto=True)
check_scene('Scene 12 (Adjusted)', [
    ('COMPLETE.', f_title12, (960, 35)),
    ('One connected ecosystem built to save lives.', f_sub12, (960, 125))
])

# Scene 13
f_title13 = render_video.get_font(62, anton=True)
f_sub13 = render_video.get_font(26, roboto=True)
f_status13 = render_video.get_font(23, bold=True)
check_scene('Scene 13 (Adjusted)', [
    ('REASSURED.', f_title13, (960, 30)),
    ('Track BFP deployment in real time from alert to rescue.', f_sub13, (960, 115)),
    ('HELP IS ON THE WAY: BFP DISPATCHED', f_status13, (960, 175))
])
