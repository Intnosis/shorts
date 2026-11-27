# Architecture

```
prompt -> interpreter -> story generator -> Story (story.json)
Story -> speech -> timeline -> scene job (JSON) -> Blender -> PNG frames
frames + captions -> FFmpeg clips -> join + master audio -> FFprobe check -> MP4
```

| Folder | Role |
|---|---|
| `engine/models.py` | Pydantic models shared by all subsystems |
| `engine/prompt`, `story` | Keyword interpreter and plot data |
| `engine/characters`, `world` | Geometry described as data |
| `engine/animation`, `camera` | Per-frame poses and camera keys (pure Python) |
| `engine/audio` | Speech, timing, captions, synthesised effects, mixing |
| `engine/rendering` | Jobs, Blender process, encoding, export pipeline |
| `blender_scripts` | Turns a job into Blender objects; no app imports |
| `app` | PySide6 interface and CLI over the same engine functions |
| `core` | Settings, errors, progress, cancellation, processes |

## Decisions
- **All creative logic is outside Blender.** It can be unit tested without
  Blender, and the Blender scripts stay small and version tolerant.
- **Speech is generated before animation**, so scene lengths and mouth movement
  follow real audio.
- **Rigid skinning to a real armature.** Each block follows one bone. Poses are
  direct rotations; inverse kinematics is not used.
- **Frame cache by hash** of the job and Blender scripts gives resume after
  cancel or failure.
- **Captions are drawn with Pillow**, so FFmpeg does not need libass.
- **One seed per location**, so a revisited set looks the same.
- **Fewer files and libraries than the plan.** Empty modules were not created.
  pydub, librosa, OpenCV, MoviePy, SciPy and Rich were not needed.

## Extending
- Plot: add beats to `story_rules.py` and its keywords to `intent_detector.py`.
- Location: add a function to `world_generator.py` and a name to `LOCATIONS`.
- Action: add a pose function to `movement.py` and a name to `ACTIONS`.
- Local NLP later: produce the same `PromptRequest` from a new interpreter.
