# Lilium Orientalis: Interactive 3D Bouquet

[![CI](https://github.com/CataclysmSpiral/lily-flower/actions/workflows/ci.yml/badge.svg)](https://github.com/CataclysmSpiral/lily-flower/actions/workflows/ci.yml)

An interactive web experience built from a procedurally rendered 3D lily bouquet. A 13-second intro plays once, then the page switches to a drag-to-rotate viewer while music loops in the background. It runs on phones, tablets and laptops.

<p align="center">
  <img src="preview.png" alt="Preview of the maroon bouquet" width="320">
</p>

## Background

The original project renders the bouquet into a single MP4 video, made for posting on Reels or YouTube Shorts. A video is a fixed, passive format: it plays from start to finish, you can't look at the bouquet from another side, and sharing it means sending a large file. The renderer itself is a software rasterizer that takes about 0.3 seconds to draw each frame, so it can't rotate the bouquet live in a browser.

This project builds on that foundation and adds what a video can't do:

- **Interaction.** You can turn the finished bouquet and look at it from any side.
- **Sharing as a link.** It runs as a small web page (a few megabytes, plus music). Anyone can open it on a phone, tablet or laptop with nothing to install, and you can serve it locally with one command or share it through a temporary tunnel.
- **A designed experience.** A start screen, looping music with a sound toggle, and a replay button turn a clip into something you can explore.

It does this without rewriting the renderer. The original code draws the bouquet from 72 viewpoints ahead of time, and the browser flips through those pictures as you drag, so every interaction runs instantly.

## Features

- **Cinematic intro.** A vertical (9:16) video builds the bouquet in five stages, from stems to petals to stamens, and plays once.
- **Drag to rotate.** Mouse, touch and stylus all turn the finished bouquet through a full 360 degrees, with inertia after release. Left and right arrow keys work on desktop.
- **Seamless hand-off.** The first rotation picture is pixel-identical to the last frame of the intro, so the switch from video to viewer is invisible.
- **Music.** A "Tap to begin" screen starts the video and a looping soundtrack together, which is how browsers allow sound to start. A button toggles the sound, and the music pauses when the tab is hidden.
- **Replay.** One button restarts both the intro and the music.
- **Responsive.** The 9:16 stage scales to any screen using pointer events and dynamic viewport units.

## How it works

The original renderer is a pure Python and OpenCV software rasterizer. It draws about three frames per second at full size, which is too slow for live rotation. So the project separates drawing from interaction:

1. `errorythm_lily_neon_purple.py` renders the 390-frame intro video.
2. `export_turntable.py` imports the same renderer and draws the finished bouquet from 72 camera angles (one every 5 degrees) as small WebP pictures.
3. `web/index.html` plays the intro, decodes all 72 pictures in the background, then maps horizontal drag distance to a picture number on a canvas. Dragging only swaps between pictures that are already decoded, so it stays smooth on phones.

## Project structure

```
.
├── errorythm_lily_neon_purple.py   # Renderer and intro video (modified from the original)
├── export_turntable.py             # Draws the 72 rotation pictures
├── requirements.txt                # numpy, opencv-python
├── preview.png                     # Preview image used in this README
└── web/
    ├── index.html                  # The interactive page
    ├── intro.mp4                   # Web version of the intro (720x1280)
    ├── frames/                     # 72 WebP pictures, frame_000 to frame_071
    └── music.mp3                   # Not included. Add your own (see below)
```

## Quick start

The generated assets are included, so you only need Python to view the page:

```bash
python3 -m http.server 8000 --directory web
```

Then open <http://localhost:8000>. Tested in Chrome on macOS, including its mobile device emulation.

## Rebuilding the assets

Run these if you change the colors or camera settings. Developed on macOS (Apple Silicon) with Python 3.12 and FFmpeg.

```bash
brew install python@3.12 ffmpeg
python3.12 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 1. Render the full intro video (about 80 seconds on an M1 Mac)
python errorythm_lily_neon_purple.py

# 2. Draw the 72 rotation pictures into web/frames (about 30 seconds)
python export_turntable.py

# 3. Make the small web version of the video
ffmpeg -y -i lily_3d_botanical_animation.mp4 -vf scale=720:1280 -an \
  -c:v libx264 -preset slow -crf 23 -pix_fmt yuv420p -movflags +faststart web/intro.mp4
```

## Customization

| What | Where | Notes |
| --- | --- | --- |
| Color theme | `apply_neon_purple_grade()` in `errorythm_lily_neon_purple.py` | A six-stop color list that maps brightness to color. Colors are in BGR order (OpenCV). The function name comes from the original project. |
| On-screen text | `SHOW_TEXT_OVERLAY` near the top of the same file | `False` hides the title, captions and progress bar. |
| Number of angles | `NUM_ANGLES` in `export_turntable.py` | If you change it, change `N` in `web/index.html` to match. |
| Rotation feel | `TURN_PER_WIDTH`, `DRAG_DIRECTION`, `FRICTION` in `web/index.html` | Set `DRAG_DIRECTION` to `-1` to reverse the drag. |
| Welcome message | `SPLASH_NOTE` in `web/index.html` | A short line shown above the "Tap to begin" button. |
| Music | `web/music.mp3` | Not included. Without it, the page runs silently and the sound button is hidden. |

## Sharing a local copy

To show it to someone without deploying, serve the page and expose it with a free Cloudflare quick tunnel:

```bash
python3 -m http.server 8000 --directory web
cloudflared tunnel --url http://localhost:8000
```

The link works only while both commands are running, and anyone with the link can open it.

## Limitations

- The rotation is a viewer of pre-drawn pictures, not real-time 3D, so it turns in 5-degree steps.
- The renderer was designed for a front-facing camera. From behind the bouquet, some petals show bright patches where their inner surfaces appear.
- Browsers block sound that starts by itself, which is why the "Tap to begin" screen exists.
- No music is included, because the soundtrack I use is a commercial recording. Add your own MP3 as `web/music.mp3`, or the page runs silently.

## Acknowledgements

The original idea come from [neon-purple-lily-flower](https://github.com/aisha-errorythm/neon-purple-lily-flower) by **aisha-errorythm**, whose 3D geometry, shading and animation timeline are the base of `errorythm_lily_neon_purple.py`. Thank you, Aisha, for letting me build on it and publish this version.

My changes are the maroon recolor, the text-overlay switch, the camera-angle override in `render_frame()`, `export_turntable.py`, and the entire web page in `web/`.