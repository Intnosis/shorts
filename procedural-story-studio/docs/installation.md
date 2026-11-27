# Installation

Ubuntu steps are in the [README](../README.md).

## Windows 10/11 (untested)
1. Install Python 3.12, Blender 5.2 LTS and FFmpeg.
2. `python scripts\setup_environment.py`, then `.venv\Scripts\activate`.
3. `python -m app.main`, and set the Blender and FFmpeg paths in Settings.

eSpeak NG must be on PATH, or use Piper, otherwise the video has no speech.

## Where data lives
Settings, projects, voices and logs are in the user data folder
(`PSS_HOME` overrides it), separate from the source code.

## Packaged build
`python scripts/build_application.py` creates `dist/ProceduralStoryStudio/`.
Blender, FFmpeg, eSpeak NG / Piper are not bundled and must be installed on the
target computer. In a packaged build, Piper is found only as a `piper` program
on PATH.
