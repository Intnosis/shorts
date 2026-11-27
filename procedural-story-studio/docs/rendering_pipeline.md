# Rendering pipeline

| Quality | Vertical size | Frame rate rendered | Use |
|---|---|---|---|
| draft | 360x640 | 12 | check story and timing |
| preview | 720x1280 | 24 | review |
| final | 1080x1920 | 30 | export |

Output is always 30 fps H.264 (lower rates repeat frames). Landscape swaps the sides.

Engines: `eevee` (default), `cycles` (works without a GPU; uses one if detected,
printed as `PSS device:` in `blender.log`), `workbench` (fastest, flat). EEVEE
uses whatever graphics device Blender selects.

Each scene lives in `work/<quality>/scene_NN/`: `job.json`, `scene.blend` (open
it in Blender to inspect), and a hash-named frame folder. Frames are written
under a temporary name first, so a stopped render never leaves a broken frame.
Transitions are short fades to black.
