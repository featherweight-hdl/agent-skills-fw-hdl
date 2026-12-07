# agent-skills-fw-hdl

Agent skills for designing hardware with Featherweight-HDL (fw-hdl).

| skill | purpose |
|---|---|
| `fw-hdl-design` | capture a design's intent (boundary relations, ordering relations, state with declared access, pure functions, cancellation) so timing is chosen at lowering, not by hand; break down existing designs, find explicit timing the requirements do not need, rank PPA opportunities |

The fw-hdl API itself is covered by the `fw-hdl` skill in fw-hdl-spec; the
IP onboarding process by `fw-ip-onboard` in agent-skills-fw-ip.

## Installation

```
pip install agent-skills-fw-hdl
```

The package registers its skills under the `agent.skills` entry-point group,
so [IVPM](https://github.com/fvutils/ivpm) links them into `.agents/skills/`
(and the Claude/Cursor mirrors) of any project whose environment has it
installed. From a git checkout:

```yaml
# ivpm.yaml
deps:
  - name: agent-skills-fw-hdl
    url: https://github.com/featherweight-hdl/agent-skills-fw-hdl.git
```

To locate the skills directly:

```python
from agent_skills_fw_hdl import get_skill_dirs
get_skill_dirs()   # absolute paths, one per skill directory
```

A git checkout of this repository works too: the skills live in `skills/`.

## Layout

```
skills/fw-hdl-design/
  SKILL.md         the map: the rule, vocabulary, the five statements, workflow, ground rules
  reference/       five statements, smells, procedure, verification, lowering status, worked example
  templates/       design-intent.md: the intent document a design or breakdown produces
```

## Tests

```
pip install -e . pytest
pytest
```

## Releases

Tag-driven: push a `vX.Y.Z` tag and CI builds, tests the wheel, and uploads to
PyPI (`scripts/stamp-version.sh` sets the version from the tag; branch builds
get a local version PyPI refuses).

## License

Apache-2.0. See `LICENSE` and `NOTICE`.
