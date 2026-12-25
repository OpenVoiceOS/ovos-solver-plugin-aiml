# Configuration

<!-- agent-hint
covers: bot identity predicates and their defaults, query translation
source: ovos_solver_aiml_plugin/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: ../README.md, brain.md
-->

This page lists the identity of the bot and says how to use the chatbot in other
languages. The [README](../README.md#configuration) shows where the keys go and
lists each key.

## Identity of the bot

The replies use bot predicates, such as the name and the place of the bot. To set
one, add the key `bot_<predicate>` to the plugin block. The plugin changes each
value to text.

| Predicate | Default |
| :--- | :--- |
| `name` | `A.L.I.C.E.` |
| `species` | `AI` |
| `genus` | `AIML` |
| `family` | `Artificial Linguistic Internet Computer Entity` |
| `order` | `artificial intelligence` |
| `class` | `computer program` |
| `kingdom` | `machine` |
| `phylum` | `software` |
| `botmaster` | `master` |
| `master` | `Dr. Richard S. Wallace` |
| `birthplace` | `the internet` |
| `location` | `the internet` |
| `city` | `the internet` |
| `birthday` | `November 23, 1995` |

`botmaster` is the role word, as in "My botmaster is". Put the name of the person
in `bot_master`.

The plugin also sets `age`. It is this year minus `bot_birth_year`, which is
`1995` by default. The key `bot_age` replaces the result. When `bot_birth_year`
is not a number, the plugin logs a warning and uses `1995`.

A `bot_` key for a predicate that is not on this page has no effect.

## Translation

The brain is English. With `enable_tx`, the engine translates a query into
English, gets a reply and translates the reply back.

```bash
uv pip install --prerelease=allow ovos-solver-aiml-plugin ovos-translate-server-plugin
```

The package
[ovos-translate-server-plugin](https://github.com/OpenVoiceOS/ovos-translate-server-plugin)
supplies the translate plugin `ovos-translate-plugin-server`. Put this in the
persona file:

```json
{
  "name": "AimlBot",
  "handlers": ["ovos-solver-aiml-plugin"],
  "ovos-solver-aiml-plugin": {
    "enable_tx": true,
    "translate_plugin": "ovos-translate-plugin-server"
  }
}
```

To select a translation server, set `host` in the section
`language.ovos-translate-plugin-server` of `mycroft.conf`.

The engine works like this:

- It reduces the language tag to its first part. `pt-PT` and `pt-BR` both become
  `pt`. An English tag needs no translation.
- A persona gives the engine the language of the utterance. When the utterance has
  no language, it gives the language of the session.
- It loads the translator at the first query that is not English. It tries one
  time.
- When the translator does not load, or the translation of a query fails, the
  engine logs a warning. The English brain then gets the query as it is.
- When the translator does not load, or the translation of a reply fails, the
  caller gets the English reply.

Each persona builds its own engine, and each engine loads its own translator. Use
a translate plugin that calls a server. A local model loads again for each
engine.

---
[← Prev](brain.md) · [Home](index.md) · [Next →](python.md)
