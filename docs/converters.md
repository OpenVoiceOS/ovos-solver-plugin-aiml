# Converter scripts

<!-- agent-hint
covers: the two scripts that convert between AIML or RiveScript files and .intent and .dialog files
source: scripts/brain_to_locale.py, scripts/locale_to_brain.py
generated: no
verify: python3 docs/check_examples.py
see: brain.md
-->

This page is for an author who wants to read or write chatbot content in OVOS
notation. The two scripts use only the standard library. They are not part of the
package, so run them from a copy of the repository. The plugin does not import
them.

## Brain to OVOS notation

```bash
python scripts/brain_to_locale.py aiml <aiml_dir> <out_dir>
python scripts/brain_to_locale.py rivescript <rive_dir> <out_dir>
```

Each converted AIML category, or RiveScript trigger with its replies, becomes one
`.intent` file and one `.dialog` file. Each `*` or `_` wildcard becomes a
`{query}` slot. The script prints the number of converted and skipped entries.

The script skips these entries:

| Format | The script skips an entry with |
| :--- | :--- |
| AIML, in the reply | `<srai`, `<random`, `<condition`, `<star`, `<get`, `<that`, `<topic` |
| RiveScript, in the trigger | `<call>`, `@`, `{topic}`, `<input`, `<reply`, `(@` |

It also skips an AIML entry when markup stays in the pattern or the reply. In a
RiveScript reply, `<star>` and `<star1>` become `{query}`. The script skips a
RiveScript entry when a reply holds another tag, or a `{...}` block that is not
`{query}`.

Check the output before you use it:

- From an AIML reply, the script keeps only the text. A `<bot/>` value is lost.
  Text inside `<think>` or `<set>` stays in the reply.
- The script ignores the `<that>` condition of a category and the `<topic>` block
  around it.
- It skips an AIML file that is not valid XML, and prints no message for it.
- It ignores RiveScript lines that start with `*`.
- The RiveScript wildcard `#` stays in the `.intent` line.
- It drops a RiveScript trigger that has a `%` line, or that has no `-` reply,
  such as a trigger with only an `@` redirect. The printed numbers do not include
  these triggers.
- It cuts a RiveScript reply at a `^` line. The later replies of that trigger are
  lost.

## OVOS notation to brain

```bash
python scripts/locale_to_brain.py aiml <in_dir> <out.aiml>
python scripts/locale_to_brain.py rivescript <in_dir> <out.rive>
```

The script reads each `.intent` file that has a `.dialog` file with the same
name. It ignores lines that start with `#`.

- `{query}` becomes the wildcard of the brain format.
- The first utterance holds the replies. Each other utterance redirects to it.
- AIML patterns become uppercase, and replies are XML-escaped.
- More than one reply becomes a random set.
- The script does not expand `(a|b)` or `[a]` syntax.

---
[← Prev](docker.md) · [Home](index.md)
