from __future__ import annotations

from collections.abc import Iterable

import yaml


def check(path: str, known: Iterable[str]) -> None:
    """The camera driver ignores a name it does not know, in silence, so a typo in its file has to stop here."""
    with open(path) as f:
        content = yaml.safe_load(f)
    if not isinstance(content, dict):
        raise RuntimeError(f'{path} is empty or not a list of "name: value"')
    unknown = sorted(set(content) - set(known))
    if unknown:
        raise RuntimeError(f'{path}: the camera driver has no {", ".join(unknown)}')
