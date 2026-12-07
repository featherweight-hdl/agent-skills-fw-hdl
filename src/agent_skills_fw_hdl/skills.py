#****************************************************************************
#* skills.py
#*
#* Discovery hook. 'agent.skills' exposes the featherweight-HDL agent skills
#* to IVPM (and any other agent.skills consumer).
#****************************************************************************
import os
from typing import List


def _data_root(name: str) -> str:
    """``<repo>/<name>``: packaged under ``share/`` in a wheel, at the repository
    root in a source checkout or editable install."""
    here = os.path.dirname(os.path.abspath(__file__))
    root = os.path.join(here, "share", name)
    if os.path.isdir(root):
        return root
    return os.path.normpath(os.path.join(here, "..", "..", name))


def _skills_root() -> str:
    return _data_root("skills")


def get_skill_dirs() -> List[str]:
    """Return the directories of the bundled featherweight-HDL agent skills.

    Referenced by the ``agent.skills`` entry-point in pyproject.toml. Each
    returned directory contains a ``SKILL.md`` with name/description frontmatter.
    Must stay cheap and side-effect free: consumers call it in a subprocess.
    """
    root = _skills_root()
    if not os.path.isdir(root):
        return []
    return sorted(
        os.path.join(root, d) for d in os.listdir(root)
        if os.path.isfile(os.path.join(root, d, "SKILL.md")))
