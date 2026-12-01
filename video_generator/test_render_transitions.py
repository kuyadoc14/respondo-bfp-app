import os
from render_video import render_frame, MediaCache
import render_video

render_video.CACHE = MediaCache()

test_frames = [
    (54, "trans_cut1_flash_1_8s.jpg"),
    (312, "trans_beat_drop_10_4s.jpg"),
    (414, "trans_radar_wipe_13_8s.jpg"),
    (504, "trans_push_left_16_8s.jpg"),
    (594, "trans_zoom_punch_19_8s.jpg"),
    (924, "trans_crossfade_glow_30_8s.jpg")
]

print("Rendering test transition frames...")
for f, name in test_frames:
    img = render_frame(f)
    out_path = os.path.join(r"C:\Users\kerby\.gemini\antigravity\brain\b6d60b3f-3590-413e-9e6c-3166b508cb91", name)
    img.save(out_path, quality=92)
    print(f"Saved {out_path} (frame {f})")

print("All test frames generated successfully!")
