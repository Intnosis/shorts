import numpy as np
import pytest

from core.exceptions import AudioError, DependencyError
from engine.audio.audio_manager import Mixer, load_mono, save
from engine.audio.dialogue_timing import build_timeline
from engine.audio.sound_effects import MOODS, effect, music
from engine.audio.subtitle_generator import build_captions, write_srt
from engine.audio.tts_engine import espeak_command, select_engine, synthesize


def test_mixer_never_clips(tmp_path):
    mixer = Mixer(1.0)
    for _ in range(5):
        mixer.add(np.ones(44100, dtype=np.float32), 0.0)
    mixer.add(np.ones(10, dtype=np.float32), 99.0)
    assert np.abs(mixer.result()).max() <= 0.951
    save(tmp_path / "a.wav", mixer.result())
    assert len(load_mono(tmp_path / "a.wav")) == 44100


def test_corrupt_audio_is_reported(tmp_path):
    (tmp_path / "bad.wav").write_bytes(b"not audio")
    with pytest.raises(AudioError):
        load_mono(tmp_path / "bad.wav")


def test_effects_and_music(story):
    for name in {n for s in story.scenes for n in s.sound_effects} | {"whoosh", "pop"}:
        assert 0 < np.abs(effect(name)).max() <= 1
    for mood in MOODS:
        assert abs(len(music(mood, 3.0)) - 3 * 44100) <= 1


def test_speech_never_overlaps_and_captions_follow(story, settings, tmp_path):
    timeline = build_timeline(story, tmp_path, settings, 24)
    clips = [c for t in timeline for c in t.clips]
    assert all(a.start + a.duration <= b.start for a, b in zip(clips, clips[1:], strict=False))
    for timing in timeline:
        assert all(c.start + c.duration <= timing.start + timing.duration for c in timing.clips)
    captions = build_captions(story, timeline)
    assert all(a.end <= b.start + 1e-6 for a, b in zip(captions, captions[1:], strict=False))
    write_srt(captions, tmp_path / "a.srt")
    assert "-->" in (tmp_path / "a.srt").read_text()


def test_missing_piper_gives_actionable_error(settings):
    settings.tts_engine = "piper"
    with pytest.raises(DependencyError, match="Piper"):
        select_engine(settings)


@pytest.mark.skipif(not espeak_command(), reason="eSpeak NG not installed")
def test_espeak_produces_sound(story, settings, tmp_path):
    synthesize("Hello there.", story.characters[0].voice, tmp_path / "e.wav", settings, "espeak")
    assert np.abs(load_mono(tmp_path / "e.wav")).max() > 0.05
