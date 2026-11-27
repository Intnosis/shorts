# Audio pipeline

1. One WAV per script line (Piper, eSpeak NG, or silence).
2. Lines are scheduled one after another; the scene is extended if needed.
3. Effects and music are synthesised with NumPy (original, no downloads).
4. Everything is mixed to one 44.1 kHz mono track, scaled to avoid clipping.
5. FFmpeg encodes AAC.

Captions use the real script and measured line lengths. Where a long line is
split into chunks, chunk times are estimated by text length. There is no
word-level timing. Volumes are fixed in `export_manager.mix_audio`.
