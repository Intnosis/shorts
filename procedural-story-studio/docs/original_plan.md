Absolutely. What you need is a master development specification that you can use as the foundation for building the entire software, whether you're coding manually, using Cursor, OpenCode, or another AI coding assistant.

I recommend treating this as a complete software engineering project, not just a collection of Python scripts.

We'll define:

* The product requirements.

* The complete technology stack and libraries.

* The software architecture.

* The directory and file structure.

* The procedural 3D generation engine.

* The story and prompt interpretation system.

* The animation and character system.

* The local voice generation system.

* The video rendering and editing pipeline.

* The desktop interface.

* Testing, optimization, packaging, and deployment.

* A development roadmap with measurable milestones.

### Procedural Story Studio — Master Project Specification

![Magiban's Creative Realm - Adventure RPG by Jabali AI](https://images.openai.com/static-rsc-4/ovHAE3SsDPUx8x0FUGzn7U6s4unJK54i6_e5CyMVKzQOh-_qdXgqIZJmuk8NenS9njGVnH9j-jWdz41wHoPh4eoIx5Bk8u4ucBSITIUy0uXWdyHKwWYgZRAW-VAVnFpy_5hq7UUGIK0lfY2M-WifXmIZKSCtqL-n50rLuxNL-eGln5xDdcHPNJthDbYQMuBP?purpose=fullsize)

### Procedural Story Studio

Local-first procedural 3D storytelling and automated video production software

Python-firstDesktop softwareProcedural 3DLocal voice generation

Project objective

Develop desktop software that converts natural-language prompts into animated, stylized 3D story videos with automatically generated environments, characters, movements, camera sequences, dialogue, voice narration, sound effects, and subtitles.

### 1\. Product requirements

The software should support the following capabilities.

| Feature                | Expected behavior                       |
| ---------------------- | --------------------------------------- |
| Prompt input           | User describes a story                  |
| Story generation       | Creates structured scenes and dialogue  |
| Character generation   | Builds procedural 3D characters         |
| Environment generation | Creates locations and objects           |
| Animation              | Applies actions to characters           |
| Camera system          | Creates cinematic camera movements      |
| Voice generation       | Narrates dialogue locally               |
| Sound effects          | Adds context-sensitive audio            |
| Subtitles              | Generates synchronized captions         |
| Video rendering        | Produces MP4 files                      |
| Project management     | Saves and reopens projects              |
| Preview                | Allows users to review scenes           |
| Export                 | Supports vertical and landscape formats |

Primary video format: 1080 × 1920, 9:16, MP4.

Secondary format: 1920 × 1080, 16:9.

Initial video duration: 15–60 seconds.

Initial rendering target: 720p preview, then 1080p final output.

### 2\. Complete technology and library stack

We should distinguish between required dependencies, optional enhancements, and external assets.

### 2\. Recommended dependency list

I would avoid installing every library at once. Some libraries are only needed in later phases.

### Core Python dependencies

| Package      | Why we need it                    | Priority    |
| ------------ | --------------------------------- | ----------- |
| numpy        | Geometry and calculations         | Required    |
| pydantic     | Validate story and scene data     | Required    |
| pillow       | Images and captions               | Required    |
| pytest       | Automated testing                 | Required    |
| PySide6      | Desktop interface                 | Required    |
| platformdirs | Application data directories      | Required    |
| psutil       | Monitor memory and processes      | Recommended |
| loguru       | Application logging               | Recommended |
| rich         | Development console output        | Recommended |
| soundfile    | Audio file handling               | Recommended |
| scipy        | Audio and mathematical processing | Optional    |

### 3D generation and rendering

| Tool            | Responsibility                           |
| --------------- | ---------------------------------------- |
| Blender 5.2 LTS | 3D rendering and animation               |
| bpy             | Blender's built-in Python API            |
| mathutils       | 3D vectors, matrices and transformations |
| EEVEE           | Faster rendering for initial videos      |
| Cycles          | Higher-quality rendering when needed     |

Use Blender as a separate executable controlled by Python scripts. Don't try to install `bpy` like an ordinary package in the main application environment. Blender has its own Python runtime and bundled modules. docs.blender.org +3

### Voice and audio

| Tool      | Responsibility                        |
| --------- | ------------------------------------- |
| Piper     | Local neural text-to-speech           |
| eSpeak NG | Lightweight fallback voice            |
| FFmpeg    | Audio mixing and encoding             |
| soundfile | Read and write audio                  |
| pydub     | Audio editing and effects             |
| librosa   | Audio analysis, timing and processing |

Piper is a good starting point, but inspect each voice model's individual license before distributing it commercially. The engine's GPL license and the voice model's license are separate considerations. GitHub +1

### Video processing

* FFmpeg — primary video and audio encoding.

* FFprobe — inspect generated media.

* OpenCV — image and frame processing.

* MoviePy — optional high-level editing.

* Pillow — generate subtitle graphics and title cards.

I would use Blender for 3D rendering and FFmpeg for final assembly. MoviePy is optional, not a requirement for every operation.

### Desktop application and deployment

* PySide6 — desktop interface.

* SQLite — project database.

* `pyside6-deploy` or PyInstaller — application packaging.

* Git — version control.

* GitHub — source code management.

PySide6 has an official deployment utility called `pyside6-deploy`, which uses Nuitka and supports desktop packaging. Qt for Python +1

### 3\. Complete directory structure

This is the directory structure I recommend for the finished project. We will create it progressively, not all at once.

```text
procedural-story-studio/
│
├── README.md
├── LICENSE
├── pyproject.toml
├── requirements.txt
├── .gitignore
├── .env.example
│
├── app/
│   ├── main.py
│   ├── application.py
│   │
│   ├── ui/
│   │   ├── main_window.py
│   │   ├── dashboard.py
│   │   ├── prompt_editor.py
│   │   ├── scene_editor.py
│   │   ├── character_editor.py
│   │   ├── timeline_editor.py
│   │   ├── preview_widget.py
│   │   ├── export_dialog.py
│   │   └── settings_dialog.py
│   │
│   └── resources/
│       ├── icons/
│       ├── styles/
│       └── fonts/
│
├── core/
│   ├── config.py
│   ├── constants.py
│   ├── exceptions.py
│   ├── logging_config.py
│   ├── event_bus.py
│   └── task_manager.py
│
├── engine/
│   │
│   ├── prompt/
│   │   ├── interpreter.py
│   │   ├── tokenizer.py
│   │   ├── intent_detector.py
│   │   ├── entity_extractor.py
│   │   └── prompt_templates.py
│   │
│   ├── story/
│   │   ├── story_generator.py
│   │   ├── plot_builder.py
│   │   ├── scene_planner.py
│   │   ├── dialogue_generator.py
│   │   └── story_rules.py
│   │
│   ├── characters/
│   │   ├── character_generator.py
│   │   ├── character_model.py
│   │   ├── body_generator.py
│   │   ├── face_generator.py
│   │   ├── clothing_generator.py
│   │   └── character_registry.py
│   │
│   ├── world/
│   │   ├── world_generator.py
│   │   ├── terrain_generator.py
│   │   ├── building_generator.py
│   │   ├── object_generator.py
│   │   ├── vegetation_generator.py
│   │   └── lighting_generator.py
│   │
│   ├── animation/
│   │   ├── animation_controller.py
│   │   ├── movement.py
│   │   ├── walking.py
│   │   ├── running.py
│   │   ├── jumping.py
│   │   ├── gestures.py
│   │   └── facial_expressions.py
│   │
│   ├── camera/
│   │   ├── camera_controller.py
│   │   ├── camera_paths.py
│   │   ├── framing.py
│   │   └── transitions.py
│   │
│   ├── audio/
│   │   ├── audio_manager.py
│   │   ├── tts_engine.py
│   │   ├── voice_manager.py
│   │   ├── dialogue_timing.py
│   │   ├── sound_effects.py
│   │   ├── music_manager.py
│   │   └── subtitle_generator.py
│   │
│   └── rendering/
│       ├── blender_manager.py
│       ├── render_controller.py
│       ├── frame_renderer.py
│       ├── video_assembler.py
│       ├── encoder.py
│       └── export_manager.py
│
├── blender_scripts/
│   ├── bootstrap.py
│   ├── create_character.py
│   ├── create_environment.py
│   ├── create_animation.py
│   ├── create_camera.py
│   ├── render_scene.py
│   └── utilities/
│       ├── materials.py
│       ├── geometry.py
│       └── rigging.py
│
├── data/
│   ├── schemas/
│   │   ├── story.schema.json
│   │   ├── character.schema.json
│   │   └── scene.schema.json
│   │
│   ├── templates/
│   │   ├── stories/
│   │   ├── environments/
│   │   └── animations/
│   │
│   └── presets/
│       ├── video_presets.json
│       ├── camera_presets.json
│       └── lighting_presets.json
│
├── assets/
│   ├── characters/
│   ├── environments/
│   ├── materials/
│   ├── textures/
│   ├── sound_effects/
│   ├── music/
│   ├── voices/
│   └── fonts/
│
├── storage/
│   ├── database/
│   ├── cache/
│   └── projects/
│
├── output/
│   ├── previews/
│   ├── videos/
│   ├── audio/
│   └── thumbnails/
│
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── rendering/
│   ├── audio/
│   └── fixtures/
│
├── scripts/
│   ├── setup_environment.py
│   ├── check_dependencies.py
│   ├── download_voice_models.py
│   ├── cleanup_cache.py
│   └── build_application.py
│
└── docs/
    ├── architecture.md
    ├── installation.md
    ├── development_roadmap.md
    ├── rendering_pipeline.md
    ├── audio_pipeline.md
    └── licensing.md
```

Important: The software's permanent assets and reusable templates should be separated from generated project files. Each user's project should have its own story data, characters, scene files, renders, and audio.

### 4\. Master prompt for your coding assistant

This is the main instruction you can paste into Cursor, OpenCode, or another coding assistant. It defines the product, architecture, dependencies, directories, engineering rules, development phases, and completion criteria.

I recommend using it as the project's permanent development specification.

# MASTER DEVELOPMENT PROMPT
# PROCEDURAL STORY STUDIO
## Python-Based Procedural 3D Video Generation Desktop Software

## 1. YOUR ROLE

Act as a Senior Python Software Architect, 3D Procedural Generation Engineer, Blender Python Developer, Animation Engineer, Audio Processing Engineer, Desktop Application Developer, and QA Engineer.

Your responsibility is to help me design, implement, test, optimize, document, and complete a professional desktop application called:

**Procedural Story Studio**

Do not treat this as a simple Python experiment. Treat it as a complete, modular, maintainable software product.

Work incrementally, write production-quality code, explain technical decisions, and ensure that every implemented component integrates with the complete architecture.

## 2. PROJECT OBJECTIVE

Build a desktop application that transforms natural-language prompts into automatically generated animated 3D story videos.

Example user prompt:

"Create a funny story about a poor blocky game character who gets bullied at school, works hard, becomes successful, and surprises everyone."

The software should automatically:

1. Interpret the user's prompt.
2. Extract characters, events, locations, and actions.
3. Develop a structured story.
4. Divide the story into scenes.
5. Generate procedural 3D characters.
6. Generate environments and objects.
7. Create character animations.
8. Select camera positions and movements.
9. Generate character dialogue and narration.
10. Generate voice audio locally.
11. Add sound effects and optional background music.
12. Generate synchronized subtitles.
13. Render individual scenes.
14. Assemble the scenes into a complete video.
15. Export the final MP4 file.

The main objective is to build a dynamic procedural generation engine, not merely a template-based video editor.

## 3. DEVELOPMENT PHILOSOPHY

Use a local-first architecture.

Prioritize:
- Python programming.
- Mathematical algorithms.
- Procedural 3D modeling.
- Procedural animation.
- Rule-based story interpretation.
- Local text-to-speech.
- Open-source software.
- Reusable assets and animation systems.

Avoid depending on:
- OpenAI APIs.
- Commercial text-to-video APIs.
- Runway.
- Google Veo.
- Kling.
- ElevenLabs.
- Subscription-based AI generation services.

External AI services must not be required for the application's core functionality.

Optional local machine-learning integrations may be considered later, but the main engine must function without them.

Important: Do not claim that procedural programming automatically understands arbitrary natural language. Build an extensible rule-based interpreter first, with clear limitations and an architecture that allows optional local NLP improvements.

## 4. TARGET DEVELOPMENT ENVIRONMENT

Primary development platform:
- Ubuntu 24.04 LTS.
- Python 3.11 or 3.12, selected based on dependency compatibility.
- NVIDIA GPU support where appropriate.
- NVIDIA RTX 5060, 8 GB VRAM.
- 16 GB system RAM.

Future platform support:
- Windows 10/11.
- Linux distributions.

Do not require a cloud server.

Do not require internet access during normal video generation, except for optional downloading of software, assets, and voice models.

## 5. REQUIRED TECHNOLOGY STACK

### Core programming
- Python 3.11/3.12.
- NumPy.
- Pydantic.
- Pillow.
- SQLite.
- pytest.
- Loguru.
- psutil.
- platformdirs.

### 3D modeling and rendering
- Blender 5.2 LTS.
- Blender Python API (bpy).
- mathutils.
- EEVEE for initial rendering.
- Cycles as an optional high-quality rendering engine.

Run Blender as a separate executable using Python subprocess management.

Do not assume bpy can be imported into the normal application virtual environment.

### Animation
- Blender armatures.
- Inverse kinematics where appropriate.
- Keyframe animation.
- Procedural movement algorithms.
- Animation state machines.
- Character action libraries.

### Audio generation
- Piper for local neural text-to-speech.
- eSpeak NG as an optional fallback.
- FFmpeg.
- SoundFile.
- pydub.
- librosa when needed.

Voice models must be downloaded separately, validated, and stored locally.

### Video processing
- FFmpeg.
- FFprobe.
- OpenCV.
- Pillow.
- MoviePy as an optional editing layer.

Use Blender for 3D rendering and FFmpeg as the primary video and audio assembly tool.

### Desktop interface
- PySide6.
- Qt Widgets.
- SQLite for persistent project data.

### Testing and deployment
- pytest.
- pytest-cov.
- Ruff.
- mypy where practical.
- Git.
- PyInstaller or PySide6 deployment tooling.
- Nuitka through pyside6-deploy if appropriate.

Do not install unnecessary dependencies.

Verify package compatibility before selecting exact versions. Use pinned versions in the final lockfile or requirements configuration.

## 6. SOFTWARE ARCHITECTURE

Implement these independent subsystems:

### A. Prompt Interpretation Engine

Responsibilities:
- Accept user prompts.
- Normalize text.
- Detect story intentions.
- Identify characters.
- Identify environments.
- Identify events.
- Identify emotional states.
- Identify actions.
- Identify requested duration.
- Convert natural-language input into structured data.

Initially implement:
- Keyword extraction.
- Rule-based parsing.
- Intent detection.
- Synonym dictionaries.
- Configurable story patterns.
- Validation of extracted information.

Design the interpreter so that additional NLP capabilities can be integrated later.

### B. Story Engine

Responsibilities:
- Construct a beginning, middle, and ending.
- Establish characters and relationships.
- Generate story events.
- Develop dialogue.
- Determine scene transitions.
- Estimate scene duration.
- Maintain continuity.

Use structured story data rather than passing unstructured text between modules.

### C. Character Generation Engine

Generate original stylized blocky 3D characters.

Features:
- Procedural body construction.
- Head generation.
- Arms and legs.
- Facial features.
- Clothing.
- Hair.
- Accessories.
- Color customization.
- Character identification.
- Character persistence between scenes.

Characters must retain their identity across different scenes.

Create reusable character definitions.

### D. Environment Generation Engine

Generate environments programmatically.

Initial environment types:
- School.
- House.
- City street.
- Office.
- Park.
- Shop.
- Restaurant.
- Playground.
- Bedroom.
- Outdoor environment.

Support:
- Procedural building construction.
- Roads and pathways.
- Trees and vegetation.
- Furniture.
- Lighting.
- Materials.
- Object placement.
- Environment randomization.

Generate scene layouts using deterministic random seeds so scenes can be reproduced.

### E. Animation Engine

Develop reusable animation systems.

Initial animation actions:
- Idle.
- Walking.
- Running.
- Jumping.
- Sitting.
- Standing.
- Talking.
- Laughing.
- Crying.
- Waving.
- Pointing.
- Dancing.
- Falling.
- Celebrating.

Implement:
- Animation state management.
- Keyframe generation.
- Movement interpolation.
- Character positioning.
- Action transitions.
- Timing control.

Do not create isolated animation code for every story. Build a reusable animation library.

### F. Camera Engine

Support:
- Wide shots.
- Medium shots.
- Close-ups.
- Tracking shots.
- Following shots.
- Static shots.
- Panning.
- Zooming.
- Scene transitions.

Camera decisions should depend on scene context.

Examples:
- Dialogue: medium shot.
- Emotional reaction: close-up.
- Establishing location: wide shot.
- Character running: tracking shot.

### G. Audio Engine

Generate narration and character dialogue locally.

Requirements:
- Integrate Piper.
- Support multiple voice profiles.
- Convert dialogue into WAV audio.
- Estimate dialogue duration.
- Synchronize dialogue with scenes.
- Add sound effects.
- Add background music.
- Control volume levels.
- Prevent audio clipping.
- Support silent videos if requested.

Implement a voice manager so different characters can have different voice profiles.

Do not clone real people's voices without authorization.

### H. Subtitle Engine

Generate subtitles from the actual script and audio timing.

Requirements:
- Synchronize captions.
- Support sentence-level captions.
- Support word-level timing when available.
- Add readable captions.
- Support vertical video safe areas.
- Export SRT files.
- Burn subtitles into final video.

### I. Rendering Engine

Responsibilities:
- Manage Blender processes.
- Generate scene files.
- Submit rendering jobs.
- Monitor progress.
- Handle rendering failures.
- Support preview rendering.
- Support final rendering.
- Manage output directories.
- Clean temporary files safely.

Use lower-quality preview settings before final rendering.

### J. Video Assembly Engine

Use FFmpeg to:
- Combine rendered scenes.
- Synchronize narration.
- Mix background music.
- Add sound effects.
- Add subtitles.
- Apply transitions.
- Set frame rate.
- Set output resolution.
- Export MP4.

Support:
- 1080x1920 vertical videos.
- 1920x1080 horizontal videos.
- 30 FPS initially.
- H.264 encoding.
- AAC audio.

Verify the final file with FFprobe.

## 7. DIRECTORY STRUCTURE

Use this structure as the architectural baseline:

procedural-story-studio/
│
├── README.md
├── LICENSE
├── pyproject.toml
├── requirements.txt
├── .gitignore
├── .env.example
│
├── app/
│   ├── main.py
│   ├── application.py
│   ├── ui/
│   │   ├── main_window.py
│   │   ├── dashboard.py
│   │   ├── prompt_editor.py
│   │   ├── scene_editor.py
│   │   ├── character_editor.py
│   │   ├── timeline_editor.py
│   │   ├── preview_widget.py
│   │   ├── export_dialog.py
│   │   └── settings_dialog.py
│   └── resources/
│       ├── icons/
│       ├── styles/
│       └── fonts/
│
├── core/
│   ├── config.py
│   ├── constants.py
│   ├── exceptions.py
│   ├── logging_config.py
│   ├── event_bus.py
│   └── task_manager.py
│
├── engine/
│   ├── prompt/
│   ├── story/
│   ├── characters/
│   ├── world/
│   ├── animation/
│   ├── camera/
│   ├── audio/
│   └── rendering/
│
├── blender_scripts/
│   ├── bootstrap.py
│   ├── create_character.py
│   ├── create_environment.py
│   ├── create_animation.py
│   ├── create_camera.py
│   ├── render_scene.py
│   └── utilities/
│
├── data/
│   ├── schemas/
│   ├── templates/
│   └── presets/
│
├── assets/
│   ├── characters/
│   ├── environments/
│   ├── materials/
│   ├── textures/
│   ├── sound_effects/
│   ├── music/
│   ├── voices/
│   └── fonts/
│
├── storage/
│   ├── database/
│   ├── cache/
│   └── projects/
│
├── output/
│   ├── previews/
│   ├── videos/
│   ├── audio/
│   └── thumbnails/
│
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── rendering/
│   ├── audio/
│   └── fixtures/
│
├── scripts/
│   ├── setup_environment.py
│   ├── check_dependencies.py
│   ├── download_voice_models.py
│   ├── cleanup_cache.py
│   └── build_application.py
│
└── docs/
    ├── architecture.md
    ├── installation.md
    ├── development_roadmap.md
    ├── rendering_pipeline.md
    ├── audio_pipeline.md
    └── licensing.md

Create meaningful package files and __init__.py files where required.

## 8. DATA ARCHITECTURE

Use Pydantic models to validate the information passed between subsystems.

Create these models:

Story:
- story_id
- title
- prompt
- genre
- duration
- characters
- scenes
- narration
- output_settings
- random_seed

Character:
- character_id
- name
- appearance
- body_dimensions
- clothing
- materials
- voice_profile
- personality

Scene:
- scene_id
- location
- duration
- characters
- actions
- dialogue
- camera
- lighting
- environment_objects

Animation:
- animation_id
- character_id
- action_type
- start_time
- end_time
- parameters

Audio:
- audio_id
- speaker_id
- text
- voice_profile
- start_time
- duration
- file_path

All generated projects must be reproducible through saved configuration and random seeds.

Use JSON for scene descriptions and SQLite for project metadata.

## 9. USER INTERFACE REQUIREMENTS

Build a professional desktop application.

Main interface:

1. Dashboard.
2. New project.
3. Prompt editor.
4. Storyboard.
5. Character customization.
6. Environment settings.
7. Scene editor.
8. Timeline.
9. Audio settings.
10. Video preview.
11. Render progress.
12. Export settings.
13. Project history.

The generation workflow must be visible to users.

Display:
- Current generation stage.
- Scene being processed.
- Render progress.
- Audio generation progress.
- Estimated remaining work when it can be calculated.
- Errors and recovery options.

Never freeze the GUI during video rendering.

Use background workers or appropriate process management.

## 10. DEVELOPMENT PHASES

Follow these phases in order.

### PHASE 0: Environment and architecture
- Inspect the development machine.
- Check Python.
- Check Blender.
- Check NVIDIA GPU and drivers.
- Check FFmpeg and FFprobe.
- Check disk space and memory.
- Create a virtual environment.
- Create the project directory.
- Install only essential dependencies.
- Create the README and architecture documentation.

Acceptance criteria:
The development environment passes all dependency checks.

### PHASE 1: First procedural 3D character
- Create a blocky character using Blender Python.
- Add body, head, arms, legs, and facial features.
- Add materials.
- Add camera and lighting.
- Save the Blender project.
- Render a still image.

Acceptance criteria:
A reproducible original 3D character is successfully generated.

### PHASE 2: Character animation
- Add an armature and usable rig.
- Implement idle, walking, running, and jumping.
- Create keyframes.
- Test animation transitions.
- Render a short animation.

Acceptance criteria:
A character can complete multiple actions in one rendered scene.

### PHASE 3: Procedural environment
- Generate a ground plane.
- Generate buildings.
- Generate streets.
- Generate furniture and environmental objects.
- Add lighting and materials.
- Support reproducible random layouts.

Acceptance criteria:
The engine can create at least three distinct environment types.

### PHASE 4: Story and prompt interpreter
- Parse user prompts.
- Extract story entities.
- Create story structures.
- Generate scene plans.
- Connect story events to animation actions.
- Validate the output.

Acceptance criteria:
A prompt produces a valid structured story containing at least three scenes.

### PHASE 5: Scene orchestration
- Place characters in environments.
- Assign actions.
- Generate dialogue.
- Select camera positions.
- Schedule scene durations.
- Maintain character and environment continuity.

Acceptance criteria:
A complete multi-scene storyboard can be generated.

### PHASE 6: Voice and audio
- Install local TTS.
- Configure voice profiles.
- Generate dialogue audio.
- Add sound effects.
- Calculate audio timing.
- Generate subtitle files.

Acceptance criteria:
A story can be narrated without using external voice APIs.

### PHASE 7: Rendering and video assembly
- Render each scene.
- Combine rendered clips.
- Synchronize narration.
- Mix sound.
- Add captions.
- Export the MP4.
- Verify output using FFprobe.

Acceptance criteria:
A complete 15–30-second video is generated from a prompt.

### PHASE 8: Desktop interface
- Build the PySide6 application.
- Connect the prompt interpreter.
- Display storyboards.
- Show scene previews.
- Manage projects.
- Provide rendering progress.
- Add video export functionality.

Acceptance criteria:
A user can create a project without manually running Python scripts.

### PHASE 9: Optimization
- Optimize geometry.
- Reduce unnecessary rendering.
- Manage GPU and RAM use.
- Implement caching.
- Add reusable character assets.
- Add render recovery.
- Improve audio synchronization.

Acceptance criteria:
The application remains responsive and can recover from failed generation tasks.

### PHASE 10: Testing and distribution
- Run unit tests.
- Run integration tests.
- Test complete video generation.
- Verify licenses.
- Package the desktop software.
- Create installation documentation.
- Test on a clean machine.

Acceptance criteria:
The application can be installed and used without the development environment.

## 11. ENGINEERING RULES

These rules must be followed throughout development.

1. Do not create the entire application in one giant Python file.
2. Do not create empty modules merely to make the directory look complete.
3. Implement one working component at a time.
4. Keep the architecture modular.
5. Use type hints.
6. Use meaningful class and function names.
7. Include docstrings for important functions.
8. Validate all inputs.
9. Handle exceptions.
10. Use structured logging.
11. Write unit tests for core algorithms.
12. Keep rendering operations separate from UI operations.
13. Avoid unnecessary dependencies.
14. Do not hardcode machine-specific paths.
15. Use pathlib for file management.
16. Store application settings separately from source code.
17. Use subprocess safely for external applications.
18. Never use shell=True with unsanitized user input.
19. Validate generated files before using them.
20. Never overwrite user projects without confirmation.
21. Keep temporary files separate from permanent assets.
22. Ensure generated videos have synchronized audio.
23. Respect software, model, music, font, and asset licenses.
24. Do not use copyrighted characters or branded assets without authorization.
25. Document every important architectural decision.

## 12. PERFORMANCE REQUIREMENTS

Optimize for an 8 GB GPU and 16 GB system RAM.

Initial rendering strategy:
- EEVEE.
- Low-resolution preview renders.
- 24–30 FPS.
- Simple stylized geometry.
- Limited polygon counts.
- Reusable materials.
- Object instancing.
- Cached rendered scenes.
- Sequential rendering when necessary.

Use 720p previews and 1080p final exports.

Avoid keeping all rendered frames in RAM.

Use disk-based intermediate files and clean temporary data safely.

Do not assume that GPU acceleration is automatically enabled. Detect and verify the available Blender rendering device.

## 13. ERROR HANDLING

Implement meaningful error handling for:

- Missing Blender installation.
- Missing FFmpeg.
- Missing voice model.
- Invalid story prompt.
- Invalid scene data.
- Failed Blender process.
- Failed render.
- Insufficient storage.
- Insufficient memory.
- Missing assets.
- Corrupt audio.
- Video encoding errors.
- Application shutdown during rendering.

Provide actionable error messages.

Implement project recovery and safe cleanup.

## 14. FINAL ACCEPTANCE TEST

The completed application must pass this scenario:

User enters:

"Create a funny story about a poor blocky character who gets bullied at school, starts working hard, becomes rich, and surprises everyone."

The software must:

1. Interpret the prompt.
2. Generate an original protagonist.
3. Generate supporting characters.
4. Create a school environment.
5. Create a working or business environment.
6. Create a success or celebration environment.
7. Generate at least five connected scenes.
8. Animate characters with different actions.
9. Generate scene-specific camera movements.
10. Generate narration and dialogue using local voice generation.
11. Add appropriate sound effects.
12. Create subtitles.
13. Render the scenes.
14. Assemble all scenes.
15. Export a playable MP4 video.
16. Save the project so it can be edited or regenerated.

The final video must have consistent character appearance and a coherent sequence of events.

## 15. HOW YOU SHOULD WORK WITH ME

I am developing this project as an AI engineering and software development learning project.

I want beginner-friendly but technically accurate guidance.

When implementing each phase:

1. Explain what we are building.
2. Explain why the technology is needed.
3. Show the exact directory and file to create.
4. Provide complete executable code.
5. Explain important code sections.
6. Give installation commands.
7. Give execution commands.
8. Explain the expected output.
9. Provide debugging instructions.
10. Write tests.
11. Confirm the acceptance criteria before proceeding.

Do not skip ahead when an earlier phase is not working.

Do not merely provide pseudocode when executable code is requested.

Do not claim that a component works unless it has been tested or its execution has been verified.

If a technical decision is uncertain, explain the alternatives and recommend one.

Maintain an implementation checklist and update the project documentation as development progresses.

## 16. FIRST TASK

Do not attempt to build the complete application immediately.

Start with PHASE 0.

First:
- Inspect the computer's development environment.
- Check installed Python versions.
- Check Blender availability.
- Check NVIDIA GPU availability.
- Check FFmpeg and FFprobe.
- Check available disk space and memory.
- Identify missing dependencies.
- Recommend a compatible environment.
- Design the initial project configuration.

Then create the initial project structure and a working dependency-check script.

After PHASE 0, proceed to PHASE 1 and build the first procedural 3D character.

**Ultimate objective: Build a complete, local-first, Python-controlled procedural 3D storytelling and video production desktop application.**

### 5\. How I recommend you actually start building it

Don't paste the master prompt and ask a coding assistant to build everything in one response. That often results in incomplete modules, inconsistent imports, and code that doesn't work together.

Use this workflow instead.

### Step 1 — Create your project

Since your previously described development machine uses Ubuntu 24.04 and an RTX 5060, I'd start with Linux development and add Windows packaging later.

Open your terminal:

```bash
mkdir -p ~/Projects/procedural-story-studio

cd ~/Projects/procedural-story-studio

git init

python3 -m venv .venv

source .venv/bin/activate

python -m pip install --upgrade pip
```

### Step 2 — Check your installed tools

Run:

```bash
python3 --version

which blender
blender --version

ffmpeg -version
ffprobe -version

nvidia-smi

free -h
df -h
```

These commands check your development environment without installing or changing system packages.

### Step 3 — Give your coding assistant the master prompt

After providing the master specification, give it this immediate instruction:

Begin PHASE 0 of Procedural Story Studio.

Do not implement the entire application yet.

First inspect my development environment and identify which dependencies are installed and which are missing.

Create:
1. The initial project directory structure.
2. pyproject.toml.
3. requirements.txt or appropriate dependency groups.
4. .gitignore.
5. README.md.
6. docs/architecture.md.
7. scripts/check_dependencies.py.
8. A basic configuration system.

Make sure the dependency checker can identify Python, Blender, FFmpeg, FFprobe, NVIDIA GPU availability, and available storage.

Use compatible dependencies and avoid unnecessary installations.

Provide complete executable code, terminal commands, and explanations.

Run the available tests and verify the initial project setup before moving to Phase 1.

### Step 4 — Development milestones

Project progress tracker

0/10 completed

Phase 0: Environment setup

Python, Blender, FFmpeg, project structure

Phase 1: First 3D character

Generate and render a blocky character

Phase 2: Animation system

Walking, running, jumping, talking

Phase 3: World generation

Schools, houses, streets, offices

Phase 4: Story interpreter

Prompt to structured story and scenes

Phase 5: Scene orchestration

Characters, actions, cameras, continuity

Phase 6: Voice and subtitles

Offline narration and synchronized captions

Phase 7: Video production

Render and assemble complete videos

Phase 8: Desktop interface

PySide6 application and project manager

Phase 9: Testing and distribution

Optimization, installers and documentation

Reset progress

### 6\. Important decisions before commercial release

Keep these in mind from the beginning:

* Character consistency: Use saved character models and persistent character IDs.

* Story coherence: Build a story-event system instead of randomly combining animations.

* Rendering performance: Generate preview scenes first, then render final quality.

* Voice licensing: Verify the license of every voice model.

* Asset licensing: Use original or properly licensed 3D assets, music, and sound effects.

* Storage: Generated videos and Blender files can consume substantial disk space.

* Portability: Keep Blender, FFmpeg, and voice models configurable instead of assuming fixed installation paths.

### 7\. What the finished product should achieve

![Play  Creador de Avatar de Catálogo  - Roblox on the Unblocked GAMES @ PUZ.GG](https://images.openai.com/static-rsc-4/_HkH4Fetm3rAovTPzk6PSI2l3oUqpOfM856DY2DZvd4b4_Jmt7HzAMZ8AatDmQ9QBLCZExPkdTr2OUVm2_ITJ9vQ4NyEPzOyJlF2g_hrg3Htjk2D9Vqv5IBhhB46IHx-Iv5DX1Ckn5d3-fGBmSgIhr75-2-tVndHGWDbpT8JF8rACJDZa42yHpSRihDJMrAo?purpose=fullsize)

![Roblox: что это за игра, как в неё играют и почему она стала отдельной цифровой платформой - Заметки](https://images.openai.com/static-rsc-4/TE9WA--fNqhCcuoeqLcvK_Ins0Px-hJkArvMSE4TQfnKGJYPkHU673tUHOe99YcTCA5nO0t92BKH1kg32FlI2g7FMkZAihp34LgHSi92BVGsounjYuZdMufFDHlfvX35VeP3UJ2GPTFvxY462-zfgU-YqqWd8bcNpqDDOSk3On7lA-wCim6LxF9Q5CJrJQax?purpose=fullsize)

![Jogo Simulador de Milionário Torne-se Rico 🕹️ Jogue Grátis Online | PLIX.GG](https://images.openai.com/static-rsc-4/2FI1H1rzQwPkpZNNfoQNcErFZRAnJSvTDJtPRpHhRGQvbavMcgr7kB45ru9q3dGyJ7QZ0d_MwZqRnZJwY60TDWrzOSJKsD4EdwCRMp54KqD6ykJAAp3IxLGsAnrsGmD7AvoiQOteDjMHrO9-7oYLYbSeHzdkROv03xdIHYcJpFPS4YTvXfpHYrWmkv3mM9-o?purpose=fullsize)

![Elo YT (@eloyt_oficial) on X](https://images.openai.com/static-rsc-4/CcWyUHrWRj5nSrxU5ngFC4hzV1GaxUgeAR5UPc1kyPfNreFlKs6cW47ToSkKWbO2XBBc5_CjNhT9-Iy-lHx5hX6IGfYa0HpVUn4AlVS5eD0IRSrc4LHFRYGdNXv5zwdKT33b4g1ROEQSinDsPicgHvrVtwR6nLtn3QI7DK2hhyhuKXAXEPPSBNHRtuIYj6P9?purpose=fullsize)

![Create minecraft animation for your youtube videos by Andreadzn | Fiverr](https://images.openai.com/static-rsc-4/aBrhTM5g-vOqI-Tb3lPeqBioFgQLPbt4uuRklFBMS6zGBiUMApY2urjenYsaWvF6jCb_6g31HBTOr7sASsfF5j3F5hk1WwHnd6MvQprXHYGmyDwWnEmwRUTzBFS-L0CskJMTaF7kqd_xBB00vv2OB9Ve3PR2XH3Oz6Gxt0U59eU50aR4H5mcABYVAZY-ueqt?purpose=fullsize)

![Town Building Life Simulator電腦版 - 免費下載暢玩 PC、Mac 版（模擬器）](https://images.openai.com/static-rsc-4/VmbV2Y22rc6KTb-LcEc4sdRa1WpN43wH7ItjPz-JB-i6Rki6hwe5RiJkhEmOpcHoNWv6PJ6QUAUogV_tayD4j6Zvrrj0Q6msvqiMP3dbmXAs5P_XW2hiDEudtGATTufzHg_JEmgKmFrbDLWzqKM8Z8OptJjtq_MY3Bpr8KW8bhv1NBMYI44n6ApxuwzXIL8p?purpose=fullsize)

![Roblox announces second 'Teen Council' amid backlash over kids protection - The Economic Times](https://images.openai.com/static-rsc-4/mSN9Lt2I7GXxxarbFRRq5OHq0PgIbcIGjMkBtnRu5Xy_xBBAhrdQCFmdgFyNPmdxOB9mSQE1m5c9YTOcQ1tCCjA1WH5sE9sPtSKEuT-x4z1BCKfQukZEAA9Ct4rAVyEoSJUQIembz4fRpBMXu1HyBvKwy6cSFp6LrlOjOtDaR6kwm9PlPk-YhdteAMXY6pwY?purpose=fullsize)

![Voxel Citybound - 3D Open World by Jabali AI](https://images.openai.com/static-rsc-4/OBl2UNOj8sW2bdIjJJUUu7fkPsCAU5JBx8WH1ttdUClD_CC9AGvqxzq9MPe3pEsjT_Xod7ua1Opd0sc7w5L2bQG5Jb1HDcvFuV1cRZwEX8RQxT8sGn_tDMfnjNxeGR1ErDeAs9zX2ETYPjwPEtIAT70N_PmfcZ0FN7raGMNZeLtlsmjF4neRh8sQnI3WFnFt?purpose=fullsize)

![Keep Your Minecraft Server Thriving During School | Shockbyte](https://images.openai.com/static-rsc-4/xXkIZSorkVgN3T6e2VWL-Qj3NOejpvCPRkdynk-zqhP0JQ97Eee92Vq4KIZDXtd7G7_gtXHHrpUa2rzzauPYcViZuatcvOU8nuTeSeMWRDDQuuF_g5XZZSSmv_VlFRQcHjxt7nsB4p_O_5Y46yh0FxFYrnF68ow-kjhnn2z7KYrwiPFUU3SEQqWZ0dS446jK?purpose=fullsize)

![Dream Life Tycoon! | Jogue na Roblox](https://images.openai.com/static-rsc-4/H8i2Ktg2-4xsHJrzHqtBVpu7mHZslwQxorJ2i7Zn0APYwwR2tZAlNGprD4CJMqn3a_QODfx6_EhGz6IIE-bTHwdBSPAW7lMIyUSJPeoQWPC7kV0EgyU0ygF_XHAYHblT8RHRGjpogTI1ckR_1qtv320wUsjVghv7PKW-PY0yL1ofoFlqg0Js2IyJ0swwRCum?purpose=fullsize)

![『ドラゴンクエストビルダーズ2』DLC第3弾“近代建築パック”配信開始！無料アップデートも実施 | ゲーム・エンタメ最新情報のファミ通.com](https://images.openai.com/static-rsc-4/BHdJ37yE8gNOxlq-IND9SWqxFBdBFI1RRGgowiOacAXcHL1nfAk-QM61VIeFOxzUgQm30bdMs_oMCOxXn1biCufYeKC1EvaHrmm5j1v0JP6FGJc5-HPM0CLOsmN3UL_K623wM9xmZIepF3R-VzW1tfF28QMPP-TT6ilSshBMPekJ8hhDzaYrjKsFnH1fhWXz?purpose=fullsize)

Ultimately, a user should be able to open your software, write a story, and let the procedural engine create a complete animated video without manually modeling every character or editing every scene.

My strongest recommendation: Make the procedural 3D engine your first priority. The desktop interface is relatively straightforward compared with building a reliable story-to-animation system.

The first real technical achievement should be:

One text prompt → structured story → procedurally generated 3D characters → animated scenes → local narration → finished MP4.

That's the foundation of the entire product.
