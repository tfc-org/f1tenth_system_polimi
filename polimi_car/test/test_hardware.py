"""A typo in the camera's file stops the launch, and joy_node finds its parameters."""
import pathlib

import pytest
import yaml

from polimi_car import camera_config

PACKAGE = pathlib.Path(__file__).parents[1]
LAUNCH = (PACKAGE / 'launch' / 'hardware.launch.py').read_text()
JOY_TELEOP = PACKAGE.parent / 'f1tenth_stack' / 'config' / 'joy_teleop.yaml'


@pytest.fixture
def camera_file(tmp_path: pathlib.Path) -> pathlib.Path:
    path = tmp_path / 'camera.yaml'
    path.write_text('color_fps: 60\nenable_depth: false')
    return path


def test_names_the_driver_knows_pass(camera_file: pathlib.Path) -> None:
    camera_config.check(str(camera_file), ['color_fps', 'enable_depth', 'color_width'])


def test_a_name_the_driver_does_not_know_is_named(camera_file: pathlib.Path) -> None:
    with pytest.raises(RuntimeError, match='camera.yaml: the camera driver has no color_fps'):
        camera_config.check(str(camera_file), ['enable_depth'])


@pytest.mark.parametrize('text', ['', 'color_fps'])
def test_a_file_without_values_stops(camera_file: pathlib.Path, text: str) -> None:
    camera_file.write_text(text)
    with pytest.raises(RuntimeError, match='camera.yaml is empty'):
        camera_config.check(str(camera_file), ['color_fps'])


def test_a_missing_file_is_named(tmp_path: pathlib.Path) -> None:
    with pytest.raises(FileNotFoundError, match='nothing.yaml'):
        camera_config.check(str(tmp_path / 'nothing.yaml'), [])


def test_joy_node_has_the_name_its_file_uses() -> None:
    # The file is keyed by node name: under any other name joy_node ignores it.
    assert 'joy' in yaml.safe_load(JOY_TELEOP.read_text())
    assert "executable='joy_node', name='joy'" in LAUNCH


def test_every_node_of_ours_starts_again_after_a_crash() -> None:
    assert LAUNCH.count(' Node(') == LAUNCH.count('respawn=True') > 0
