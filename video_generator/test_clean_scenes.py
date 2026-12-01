import os
import sys

# Ensure video_generator is in path
sys.path.insert(0, os.path.abspath("video_generator"))
import render_video
from render_video import (
    MediaCache, render_scene_1, render_scene_2, render_scene_3,
    render_scene_4, render_scene_5, render_scene_7, render_scene_8,
    render_scene_9, render_scene_11, render_scene_13
)

render_video.CACHE = MediaCache()
# MediaCache already preloads during __init__

# Frames to snapshot:
# Scene 1: frame 30 (1.0s)
# Scene 2: frame 70 (2.3s)
# Scene 3: frame 135 (4.5s) - with rushing firetruck!
# Scene 4: frame 200 (6.6s)
# Scene 5: frame 270 (9.0s)
# Scene 7: frame 460 (15.3s) - enlarged phone
# Scene 8: frame 550 (18.3s) - enlarged phone
# Scene 9: frame 630 (21.0s) - dual enlarged phones
# Scene 11: frame 800 (26.6s) - zoomed synced wearable
# Scene 13: frame 940 (31.3s) - enlarged reassured phone

snapshots = [
    ("snap_clean_s1.jpg", render_scene_1, 30, 1.0, 1.0 / 1.8),
    ("snap_clean_s2.jpg", render_scene_2, 70, 0.5, 0.5 / 2.0),
    ("snap_clean_s3_firetruck.jpg", render_scene_3, 135, 1.0, 1.0 / 2.2),
    ("snap_clean_s4.jpg", render_scene_4, 200, 1.0, 1.0 / 2.0),
    ("snap_clean_s5.jpg", render_scene_5, 270, 1.0, 1.0 / 2.4),
    ("snap_clean_s7_phone.jpg", render_scene_7, 460, 1.5, 1.5 / 3.0),
    ("snap_clean_s8_phone.jpg", render_scene_8, 550, 1.5, 1.5 / 3.0),
    ("snap_clean_s9_phones.jpg", render_scene_9, 630, 1.2, 1.2 / 2.2),
    ("snap_clean_s11_synced.jpg", render_scene_11, 800, 1.6, 1.6 / 3.0),
    ("snap_clean_s13_reassured.jpg", render_scene_13, 940, 0.5, 0.5 / 3.2),
]

for filename, func, f_idx, rel_sec, rel_prog in snapshots:
    img = func(f_idx, rel_sec, rel_prog)
    out_path = os.path.join(r"C:\Users\kerby\.gemini\antigravity\brain\b6d60b3f-3590-413e-9e6c-3166b508cb91", filename)
    img.save(out_path, quality=92)
    print(f"Saved: {filename}")
