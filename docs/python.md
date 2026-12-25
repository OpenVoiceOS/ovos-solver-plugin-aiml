# Use from Python

<!-- agent-hint
covers: the AIMLChatEngine class and the AimlBot object
source: ovos_solver_aiml_plugin/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: ../README.md, brain.md, configuration.md
-->

This page is for a program that calls the chatbot without a persona.

```python
from ovos_solver_aiml_plugin import AIMLChatEngine

engine = AIMLChatEngine({"bot_name": "Zorb"})
print(engine.brain.ask("Do you like dogs"))
# Yeah I like Dogs and Cats.
```

## The engine

`AIMLChatEngine` is a `ChatEngine` of `ovos-plugin-manager`. Its entry point is
`ovos-solver-aiml-plugin` in the group `opm.agents.chat`.

```text
AIMLChatEngine(config=None, translator=None)
continue_chat(messages, session_id="default", lang=None, units=None, tools=None)
```

`continue_chat` returns an `AgentMessage` with the role of the assistant. Its
`content` is empty when the messages hold no user message, or when no pattern
matches.

`translator` is an object with a `translate(text, target, source)` method. The
engine uses it in place of a translate plugin, and only when `enable_tx` is set.

## The brain object

`engine.brain` is an `AimlBot`. The engine loads the brain when you build it.

| Method | Effect |
| :--- | :--- |
| `ask(utterance)` | Returns the reply, or `None` when no pattern matches. |
| `load_brain()` | Loads the brain file, or the AIML files when there is no brain file. |
| `save_brain()` | Writes the brain file. |
| `reset_brain()` | Deletes the brain file and clears the loaded brain and the chat state. |
| `soft_reset_brain()` | Clears the loaded brain and the chat state. |
| `shutdown()` | Saves the brain file and clears the loaded brain. Do not call `ask` or `shutdown` again. |

After `reset_brain` or `soft_reset_brain`, the next `ask` loads the brain again.
`reset_brain` raises `FileNotFoundError` when there is no brain file.

The engine has no `shutdown` method. Call `engine.brain.shutdown()` when the
program stops.

---
[← Prev](configuration.md) · [Home](index.md) · [Next →](docker.md)
