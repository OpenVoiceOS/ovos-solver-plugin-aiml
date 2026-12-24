# AIML Chatbot

<!-- agent-hint
covers: install, persona and mycroft.conf setup, config keys, one Python example
source: ovos_solver_aiml_plugin/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) plugin is a chat engine that
answers with an AIML chatbot. AIML is a language of patterns and replies. The
bundled brain is in English and comes from the A.L.I.C.E. chatbot. The engine
needs no model. It needs no network unless you turn on translation.

## Install

```bash
uv pip install --prerelease=allow ovos-persona ovos-solver-aiml-plugin
```

The `--prerelease=allow` flag is necessary. Release 0.0.1 of the plugin has no
chat engine.

Run the command in the environment that runs OpenVoiceOS.
[ovos-persona](https://github.com/OpenVoiceOS/ovos-persona) loads the engine as
a handler of a persona.

## Configuration

1. Save this persona as `~/.config/ovos_persona/aimlbot.json`:

    ```json
    {
      "name": "AimlBot",
      "handlers": ["ovos-solver-aiml-plugin"]
    }
    ```

2. Add this section to `mycroft.conf`:

    ```json
    {
      "intents": {
        "ovos-persona-pipeline-plugin": {
          "handle_fallback": true,
          "default_persona": "AimlBot"
        }
      }
    }
    ```

3. Add two entries to the `intents.pipeline` list of `mycroft.conf`. Put
   `ovos-persona-pipeline-plugin-high` after `ovos-adapt-pipeline-plugin-high`.
   Put `ovos-persona-pipeline-plugin-low` before
   `ovos-fallback-pipeline-plugin-low`, because it takes each utterance that
   reaches it. Your list replaces the default list, so it must hold all the other
   entries too. The
   [ovos-persona README](https://github.com/OpenVoiceOS/ovos-persona#quick-start)
   shows a complete list.
4. Restart OpenVoiceOS.

The keys of the plugin go in the persona file, in a block with the name
`ovos-solver-aiml-plugin`:

```json
{
  "name": "AimlBot",
  "handlers": ["ovos-solver-aiml-plugin"],
  "ovos-solver-aiml-plugin": {
    "bot_name": "Zorb"
  }
}
```

| Key | Default | Effect |
| :--- | :--- | :--- |
| `enable_tx` | `false` | Translates a query that is not English, and translates the answer back. |
| `translate_plugin` | not set | The translate plugin. Without it, the engine uses `language.translation_module` of `mycroft.conf`. |
| `lang` | not set | The language of the query, when the caller gives none. Only translation uses it. |
| `save_loop_threshold` | `4` | The engine saves the brain file each time this number of queries passes. |
| `bot_<predicate>` | see [Configuration](docs/configuration.md) | One part of the identity of the bot, such as `bot_name`. |
| `bot_birth_year` | `1995` | The year that the age of the bot comes from. |
| `bot_age` | this year minus `bot_birth_year` | The age of the bot. |

## Example

```python
from ovos_plugin_manager.templates.agents import AgentMessage, MessageRole
from ovos_solver_aiml_plugin import AIMLChatEngine

engine = AIMLChatEngine()
reply = engine.continue_chat(
    [AgentMessage(role=MessageRole.USER, content="Do you like dogs")])
print(reply.content)
# Yeah I like Dogs and Cats.
```

The first run writes a brain file in `~/.local/share/aiml/en-us/`. The `aiml`
library also prints its load messages.

## Limits

- The brain is English. See [translation](docs/configuration.md#translation) for
  other languages.
- When no pattern matches, the answer is empty.
- The engine keeps one chat state and ignores `session_id`.

[The AIML brain](docs/brain.md) lists the other limits.

## Documentation

| Page | What you get there |
| :--- | :--- |
| [The AIML brain](docs/brain.md) | What the brain answers, your own AIML files, the brain file |
| [Configuration](docs/configuration.md) | The identity of the bot and translation |
| [Use from Python](docs/python.md) | The engine and the brain object |
| [Docker image](docs/docker.md) | A persona server with this engine |
| [Converter scripts](docs/converters.md) | AIML and RiveScript to `.intent` and `.dialog` files, and back |
| [OVOS technical manual: Agent Plugins Reference](https://openvoiceos.github.io/beta-technical-manual/agent-plugins-reference/) | This plugin among the other agent plugins |

## Credits

Dr. Richard S. Wallace made AIML and the
[A.L.I.C.E. chatbot](https://www.chatbots.org/chatbot/a.l.i.c.e/). Most of the
bundled AIML files have a header of the ALICE A.I. Foundation. The header names
the GNU General Public License. The
[aiml](https://pypi.org/project/aiml/) library runs the files.

## License

[Apache License 2.0](LICENSE)
