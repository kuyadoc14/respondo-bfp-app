import os
from render_video import render_frame, MediaCache
import render_video

render_video.CACHE = MediaCache()

test_frames = [
    (15, "snapshot_bg_seconds.jpg"),
    (90, "snapshot_bg_race.jpg"),
    (312, "snapshot_bg_beat_drop.jpg"),
    (360, "snapshot_bg_logo.jpg"),
    (480, "snapshot_bg_sos.jpg"),
    (660, "snapshot_bg_cad.jpg"),
    (900, "snapshot_bg_complete.jpg"),
    (960, "snapshot_bg_reassured.jpg"),
    (1010, "snapshot_bg_outro.jpg")
]

artifact_dir = r"C:\Users\kerby\.gemini\antigravity\brain\b6d60b3f-3590-413e-9e6c-3166b508cb91"

print("Rendering test frames with enhanced background...")
for f, name in test_frames:
    img = render_frame(f)
    out_path = os.path.join(artifact_dir, name)
    img.save(out_path, quality=92)
    print(f"Saved {name} (frame {f})")

print("All snapshots created successfully!")
