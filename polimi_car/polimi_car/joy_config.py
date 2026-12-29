from __future__ import annotations

import yaml


def check(path: str) -> None:
    """With a missing file, or one without a block for it, joy_node runs on its own defaults, so both have to stop here."""
    with open(path) as file:
        content = yaml.safe_load(file)
    if not isinstance(content, dict) or 'joy' not in content:
        raise RuntimeError(f"{path} has no 'joy:' block, so joy_node would ignore it")
