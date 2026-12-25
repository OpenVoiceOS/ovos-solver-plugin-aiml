# ovos-solver-plugin-aiml

An OVOS chat engine (`opm.agents.chat`) that answers with an AIML chatbot. The
package name is `ovos-solver-aiml-plugin`, which differs from the repository name.

## Map

| Path | Content |
| :--- | :--- |
| `ovos_solver_aiml_plugin/__init__.py` | `AimlBot` (brain, brain file, identity) and `AIMLChatEngine` (translation) |
| `ovos_solver_aiml_plugin/aiml_data/en-us/` | the bundled AIML files |
| `ovos_solver_aiml_plugin/version.py` | the version, written by the release workflow |
| `scripts/` | converters between AIML or RiveScript files and `.intent` and `.dialog` files |
| `test/` | unit tests, and `test/end2end/` for the persona pipeline |
| `Dockerfile` | persona server image, installs the plugin from PyPI |
| `docs/` | user pages, first page `docs/index.md` |

## Setup and tests

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e '.[test]'
export XDG_DATA_HOME="$(mktemp -d)"
.venv/bin/pytest test/
.venv/bin/pytest test/end2end/
ruff check .
python3 docs/check_examples.py
```

The plugin reads and writes its brain file under `XDG_DATA_HOME`. An existing
brain file replaces the bundled files, so give each test run an empty folder.

CI runs `test/` (`build-tests.yml`, `coverage.yml`), `test/end2end/`
(`ovoscope.yml`) and ruff (`lint.yml`).

## Rules

- The bot identity never names Mycroft, and each predicate has a `bot_` key
  (`test/test_bot_identity.py`).
- A save replaces the brain file in one step and leaves no temporary file
  (`test/test_brain_file.py`).
- Translation is off by default, never runs for English and never changes the
  brain files (`test/test_query_translation.py`).
- `continue_chat` accepts `tools` (`test/test_query_translation.py`).

Two more rules:

- Do not edit `version.py` (`release_workflow.yml` writes it).
- `docs/check_examples.py` compares the tables and examples in the pages with the
  source. Change both together.
