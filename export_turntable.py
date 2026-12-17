"""
export_turntable.py

Draws the finished lily bouquet from many camera angles, all the way around
(a full 360 degrees), and saves each one as a small WebP picture.
These pictures will be used by the drag-to-rotate web page.

Run it from the project folder:   python export_turntable.py
"""

import os
import time

import cv2
import numpy as np

# Import the original animation script as a module, so we can reuse render_frame().
import errorythm_lily_neon_purple as lily

# ---- Settings you can change ----
NUM_ANGLES = 72          # 72 pictures = one every 5 degrees
OUT_WIDTH = 720          # output size (the original is 1080 x 1920)
OUT_HEIGHT = 1280
WEBP_QUALITY = 80        # 0-100: higher = sharper but bigger files
OUT_DIR = os.path.join("web", "frames")

# The camera angle (in radians) that the intro video ends on. These come from the
# camera formulas inside render_frame at the very last frame. We start rotating
# from this angle so the hand-off from video to rotation looks seamless.
START_AZIMUTH = 0.24
ELEVATION = 0.13

# The last frame of the video: the bouquet is fully built and fully visible.
FINAL_FRAME = lily.TOTAL_FRAMES - 1


def main():
    os.makedirs(OUT_DIR, exist_ok=True)

    # Build the 3D flowers once, so every frame can reuse them.
    lily.init_worker()

    # Sanity check: with our START angles, we should get the same picture as the
    # video's real last frame. A difference of 0 (or 1-2) means the angles match.
    original = lily.render_frame(FINAL_FRAME)
    ours = lily.render_frame(
        FINAL_FRAME, azimuth_override=START_AZIMUTH, elevation_override=ELEVATION
    )
    diff = int(np.abs(original.astype(np.int16) - ours.astype(np.int16)).max())
    print(f"Sanity check: biggest pixel difference vs the video's last frame = {diff}")
    if diff > 10:
        print("WARNING: START_AZIMUTH / ELEVATION do not match the video's last frame.")

    step = 2.0 * np.pi / NUM_ANGLES  # angle between two neighbouring pictures
    t_start = time.time()

    for i in range(NUM_ANGLES):
        azimuth = START_AZIMUTH + i * step
        frame = lily.render_frame(
            FINAL_FRAME, azimuth_override=azimuth, elevation_override=ELEVATION
        )
        small = cv2.resize(frame, (OUT_WIDTH, OUT_HEIGHT), interpolation=cv2.INTER_AREA)
        path = os.path.join(OUT_DIR, f"frame_{i:03d}.webp")
        cv2.imwrite(path, small, [cv2.IMWRITE_WEBP_QUALITY, WEBP_QUALITY])
        print(f"  [{i + 1:2d}/{NUM_ANGLES}] azimuth {np.degrees(azimuth):6.1f} deg -> {path}")

    print(f"Done: {NUM_ANGLES} pictures saved in {OUT_DIR} in {time.time() - t_start:.1f}s")


if __name__ == "__main__":
    main()