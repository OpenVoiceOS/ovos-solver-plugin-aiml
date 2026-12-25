# The AIML brain

<!-- agent-hint
covers: bundled AIML files, user AIML files, the brain file, chat state, limits
source: ovos_solver_aiml_plugin/__init__.py, ovos_solver_aiml_plugin/aiml_data/en-us/
generated: no
verify: python3 docs/check_examples.py
see: configuration.md, python.md
-->

This page says what the chatbot answers, how to give it your own AIML files and
where it keeps its data.

## The bundled brain

The package holds AIML files in `ovos_solver_aiml_plugin/aiml_data/en-us/`. Each
file holds categories. A category has a pattern and a reply. The query
`Do you like dogs` matches one category and gets the reply
`Yeah I like Dogs and Cats.`

Some categories have more than one reply, and the library picks one at random.

When no category matches, the reply is empty. In a persona, put this plugin last
in the `handlers` list. A spoken query that reaches this plugin stops there, also
when the reply is empty. The persona then speaks an error message.

## Your own AIML files

1. Stop the program that runs the engine. While it runs, it can write the old
   brain file again.
2. Put your `.aiml` files in `~/.local/share/aiml/en-us/`. The variable
   `XDG_DATA_HOME` replaces the `~/.local/share` part.
3. Delete `~/.local/share/aiml/en-us/bot_brain.brn`.
4. Start the program.

A file looks like this:

```xml
<aiml version="1.0">
<category><pattern>HELLO</pattern><template>Hi there!</template></category>
</aiml>
```

When that folder holds one or more `.aiml` files, the plugin loads only those
files. It does not load the bundled files. To add to the bundled brain, copy the
bundled files into the folder too.

The engine reads only the `en-us` folder.

## The brain file

The plugin writes the loaded patterns and replies to `bot_brain.brn` in
`~/.local/share/aiml/en-us/`. When that file exists, the plugin loads it and does
not read the AIML files. After you change an AIML file or upgrade the plugin, stop
the program and delete this file.

The engine also saves the file again while it answers. The key
`save_loop_threshold` sets how often. A save replaces the file in one step, so a
second program never reads half of it.

The file does not hold the chat state. Names and topics that the chatbot learns
from a person are lost when the program stops.

## Chat state

- One engine keeps one chat state for all its callers. It ignores `session_id`.
- The engine reads only the last user message. It ignores the earlier messages
  and the system prompt.
- The engine ignores `units` and `tools`.

## Limits

- The brain is English. [Translation](configuration.md#translation) covers other
  languages.
- The brain reads more bot predicates than the plugin sets. A predicate that the
  plugin does not set is empty. For example, the reply to
  `what is your favorite color` has a gap where the color belongs.
- Some replies in the bundled files state a fixed year and old facts.

---
[Home](index.md) · [Next →](configuration.md)
