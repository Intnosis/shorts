# Procedural Story Studio

Local-first desktop software that turns a short English prompt into a narrated,
captioned, blocky 3D story video (MP4). Blender renders, FFmpeg assembles, and
speech is generated on your computer. No cloud AI services.

## 1. Install (Ubuntu 24.04)

```bash
sudo apt update
sudo apt install ffmpeg espeak-ng python3-venv libxcb-cursor0 fonts-dejavu-core
```

Install Blender. Download 5.2 LTS from https://www.blender.org/download/ and
extract it, for example to `~/blender-5.2`. (`sudo apt install blender` gives
4.0, which also works.)

Unzip this project, then:

```bash
cd procedural-story-studio
python3 scripts/setup_environment.py      # creates .venv and installs packages
source .venv/bin/activate
export PSS_BLENDER_PATH=~/blender-5.2/blender/blender   # adjust to your folder
python scripts/check_dependencies.py
```

`PSS_BLENDER_PATH` is not needed if `blender` is already on your PATH, or if you
set the path in the app's **Settings** tab.

Every `[FAIL]` line must be fixed. `[WARN]` lines are optional features.

## 2. Open the desktop app

```bash
source .venv/bin/activate
python -m app.main
```

1. **New project**: type your story, then **Generate storyboard**.
2. **Storyboard**: change locations, cameras and script lines; **Preview scene**.
3. **Characters**: change names, colours, hair and voice.
4. **Audio & export**: choose quality and format, then **Render video**.
5. **Open video** when it finishes. **Projects** reopens earlier work.

Start with **Draft** quality. You can cancel and render again later; finished
frames are reused.

## 3. Or use the command line

```bash
python -m app.cli make "Create a funny story about a poor kid who gets bullied at school, works hard and becomes rich" --quality draft
python -m app.cli list
python -m app.cli show  PROJECT_ID
python -m app.cli still PROJECT_ID 2
python -m app.cli render PROJECT_ID --quality final
python -m app.cli doctor
```

## 4. Better voices (optional)

eSpeak NG sounds robotic. For neural voices:

```bash
pip install piper-tts
python scripts/download_voice_models.py en_US-lessac-medium
```

Read the downloaded model card before publishing videos; each voice has its own
license. With one model installed, all characters share it. To differ them, add
more models and set **Piper voice** per character (the narrator uses the first
model in alphabetical order).

## What it can and cannot do

- Prompts are matched by **keywords**, not understood. There are five built-in
  plots (underdog, friendship, competition, mystery, adventure) with written
  dialogue. Details outside them are ignored. Edit the script in the Storyboard
  tab, or add plots in `engine/story/story_rules.py`.
- Recognised extras: "named Mia", "30 seconds", "landscape", "red hoodie", and a
  location for the opening scene.
- Videos are 15-60 s requested; long speech makes a scene longer.
- Output files are in the project folder under `output/` (MP4, SRT, JSON check).
  The project folder is printed by `new`/`make`; by default it is under
  `~/.local/share/ProceduralStoryStudio/projects/`.

## Verification status

Tested on Linux (CPU only): complete draft videos from the example prompt with
Blender 4.0.2 (EEVEE) and Blender 5.2.5 LTS through its `bpy` module (Cycles);
single frames with all three engines; eSpeak NG; the PySide6 app off-screen.
Preview and final quality full renders were not run.
**Not tested:** NVIDIA GPU, Piper with a real voice, Windows, the 5.2 desktop
executable, installing on a clean machine. See `docs/development_roadmap.md`.

## Troubleshooting

| Problem | Fix |
|---|---|
| Blender not found | Set its path in Settings or `PSS_BLENDER_PATH` |
| EEVEE / graphics error | Use `--engine cycles` or choose cycles in Settings |
| Qt "xcb" plugin error | `sudo apt install libxcb-cursor0` |
| No voice | `sudo apt install espeak-ng` |
| Disk filling up | `python scripts/cleanup_cache.py` |
| Anything else | `logs/studio.log` in the data folder, and `blender.log` beside the frames |

## Tests and packaging

```bash
pytest                       # Blender tests skip if Blender is missing
ruff check .
pip install pyinstaller && python scripts/build_application.py
```

Your original specification is in `docs/original_plan.md`.
