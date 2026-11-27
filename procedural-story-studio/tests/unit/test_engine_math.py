import math

import pytest

from core.constants import ACTIONS, EMOTIONS, LOCATIONS, SHOTS
from engine.animation.animation_controller import character_frames
from engine.animation.movement import JOINTS, pose
from engine.camera.camera_controller import fit_distance, plan_camera
from engine.characters.body_generator import build_rig
from engine.models import Action
from engine.world.world_generator import generate_environment


@pytest.mark.parametrize("action", ACTIONS)
@pytest.mark.parametrize("emotion", EMOTIONS)
def test_every_pose_is_finite(action, emotion):
    for t in (0.0, 0.37, 2.9):
        result = pose(action, emotion, t, min(1.0, t / 3))
        assert set(result["rot"]) == set(JOINTS)
        values = [v for r in result["rot"].values() for v in r] + result["offset"]
        assert all(math.isfinite(v) for v in values)


def test_walker_arrives_at_home_without_jumps():
    actions = [Action(character_id="a", action_type="walking", start=0.0, end=0.6),
               Action(character_id="a", action_type="waving", start=0.6, end=1.0)]
    frames = character_frames(actions, 5.0, 24, (0.5, 0.0), 0.0, 1.0, [])
    xs = [f["position"][0] for f in frames]
    assert len(frames) == 120
    assert xs[-1] == pytest.approx(0.5)
    assert max(abs(b - a) for a, b in zip(xs, xs[1:], strict=False)) < 0.1


def test_mouth_moves_only_while_speaking():
    frames = character_frames([], 2.0, 24, (0, 0), 0.0, 1.0, [(1.0, 2.0)])
    assert len({tuple(f["mouth"]) for f in frames[:23]}) == 1
    assert len({tuple(f["mouth"]) for f in frames[25:]}) > 5


@pytest.mark.parametrize("location", LOCATIONS)
def test_environments_are_deterministic(location):
    first = generate_environment(location, 3)
    assert first == generate_environment(location, 3)
    assert len(first["objects"]) > 5
    assert all(min(o["size"]) > 0 for o in first["objects"])


def test_rig_parts_use_existing_bones(story):
    for character in story.characters:
        rig = build_rig(character)
        bones = {b["name"] for b in rig["bones"]}
        assert set(JOINTS) <= bones
        assert all(p["bone"] in bones for p in rig["parts"])


@pytest.mark.parametrize("shot", SHOTS)
def test_camera_stays_in_front(shot):
    frames = [character_frames([], 1.0, 12, (x, 0), 0.0, 1.0, []) for x in (-0.5, 0.5)]
    keys = plan_camera(shot, frames, [1.7, 1.8], 9 / 16)
    assert len(keys) == 12
    assert all(k["position"][1] < k["target"][1] for k in keys)


def test_narrow_frames_need_more_distance():
    assert fit_distance(3, 2, 45, 9 / 16) > fit_distance(3, 2, 45, 16 / 9)
