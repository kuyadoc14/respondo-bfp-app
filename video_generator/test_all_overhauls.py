import os
import render_video
from render_video import render_frame, MediaCache

render_video.CACHE = MediaCache()

test_cuts = [
    (15, "final_scene1_seconds.jpg"),
    (75, "final_scene2_race.jpg"),
    (135, "final_scene3_emergency_happened.jpg"),
    (200, "final_scene4_network_uplink.jpg"),
    (270, "final_scene5_one_touch_press.jpg"),
    (480, "final_scene7_one_touch_sos.jpg"),
    (800, "final_scene11_synced_wearable.jpg")
]

artifact_dir = r"C:\Users\kerby\.gemini\antigravity\brain\b6d60b3f-3590-413e-9e6c-3166b508cb91"

print("Rendering test frames for all overhauled scenes...")
for f, name in test_cuts:
    img = render_frame(f)
    out_path = os.path.join(artifact_dir, name)
    img.save(out_path, quality=92)
    print(f"Saved {name} (frame {f})")

print("All overhaul snapshots generated successfully!")
