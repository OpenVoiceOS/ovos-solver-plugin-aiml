#!/usr/bin/env python3
"""Compare the tables and examples in the pages with the source files.

Reads the sources as text. Imports only the standard library.
"""
import ast
import json
import re
import sys
import tomllib
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]
errors = []
counts = {}


def check(kind, ok, message):
    counts[kind] = counts.get(kind, 0) + 1
    if not ok:
        errors.append(f"{kind}: {message}")


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def blocks(text, lang):
    found = re.findall(rf"^( *)```{lang}\n(.*?)^\1```", text, re.M | re.S)
    return ["".join(line[len(indent):] for line in body.splitlines(True)) for indent, body in found]


def rows(text, header):
    """Cells of each body row of the table whose header row starts with `header`."""
    lines = text.splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith(header))
    out = []
    for line in lines[start + 2:]:
        if not line.startswith("|"):
            break
        out.append([cell.strip() for cell in line.strip("|").split("|")])
    return out


def ticked(cell):
    return re.findall(r"`([^`]+)`", cell)


source = read("ovos_solver_aiml_plugin/__init__.py")
tree = ast.parse(source)
classes = {node.name: node for node in tree.body if isinstance(node, ast.ClassDef)}


def class_value(name):
    for node in classes["AimlBot"].body:
        if isinstance(node, ast.Assign) and node.targets[0].id == name:
            return ast.literal_eval(node.value)
    raise KeyError(name)


identity = class_value("IDENTITY_DEFAULTS")
birth_year = class_value("ALICE_BIRTH_YEAR")

# config keys that the source reads
config_keys = {}
for node in ast.walk(tree):
    if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "get"
            and isinstance(node.func.value, ast.Attribute) and node.func.value.attr in ("config", "settings")):
        key = node.args[0]
        if isinstance(key, ast.Constant):
            config_keys[key.value] = node.args[1] if len(node.args) > 1 else None
        else:
            config_keys["bot_<predicate>"] = None

readme = read("README.md")
table = {ticked(row[0])[0]: row[1] for row in rows(readme, "| Key |")}
check("config key", set(table) == set(config_keys),
      f"README lists {sorted(table)}, source reads {sorted(config_keys)}")
for key, expected in (("enable_tx", json.dumps(config_keys["enable_tx"].value)),
                      ("save_loop_threshold", str(config_keys["save_loop_threshold"].value)),
                      ("bot_birth_year", str(birth_year))):
    check("config default", ticked(table.get(key, "")) == [expected],
          f"{key}: README says {table.get(key)!r}, source says {expected}")

# identity table
pairs = {ticked(row[0])[0]: ticked(row[1])[0]
         for row in rows(read("docs/configuration.md"), "| Predicate |")}
for name in sorted(set(pairs) | set(identity)):
    check("predicate", pairs.get(name) == identity.get(name),
          f"{name}: page says {pairs.get(name)!r}, source says {identity.get(name)!r}")

# JSON blocks
project = tomllib.loads(read("pyproject.toml"))["project"]
(plugin_id, target), = project["entry-points"]["opm.agents.chat"].items()
check("entry point", target == "ovos_solver_aiml_plugin:AIMLChatEngine", target)
allowed = (set(config_keys) - {"bot_<predicate>"}) | {f"bot_{name}" for name in identity}
for page in PAGES:
    for block in blocks(page.read_text(encoding="utf-8"), "json"):
        data = json.loads(block)
        check("json block", data.get("handlers", [plugin_id]) == [plugin_id],
              f"{page.name}: handlers {data.get('handlers')}")
        unknown = set(data.get(plugin_id, {})) - allowed
        check("json block", not unknown, f"{page.name}: unknown keys {sorted(unknown)}")

# example replies against the bundled AIML
replies = {}
for path in sorted((ROOT / "ovos_solver_aiml_plugin/aiml_data/en-us").glob("*.aiml")):
    try:
        aiml = ET.parse(path).getroot()
    except ET.ParseError:
        continue
    for category in aiml.findall("category"):
        pattern, template = category.find("pattern"), category.find("template")
        if category.find("that") is None and pattern is not None and pattern.text and template is not None:
            replies[pattern.text.strip()] = (template.text or "").strip()

methods = {node.name for node in classes["AimlBot"].body if isinstance(node, ast.FunctionDef)}
for page in PAGES:
    text = page.read_text(encoding="utf-8")
    for block in blocks(text, "python"):
        ast.parse(block)
        query = re.search(r'(?:content=|ask\()"([^"]+)"', block).group(1)
        shown = re.search(r"^# (.+)$", block, re.M).group(1)
        check("example reply", replies.get(query.upper()) == shown,
              f"{page.name}: {query!r} shows {shown!r}, brain says {replies.get(query.upper())!r}")
    for query, shown in re.findall(r"The query\s+`([^`]+)` matches one category and gets the reply\s+`([^`]+)`", text):
        check("example reply", replies.get(query.upper()) == shown, f"{page.name}: {query!r}")

# method table and signatures
for row in rows(read("docs/python.md"), "| Method |"):
    name = ticked(row[0])[0].split("(")[0]
    check("method", name in methods, f"AimlBot has no method {name}")
engine = {node.name: node for node in classes["AIMLChatEngine"].body if isinstance(node, ast.FunctionDef)}
check("method", "shutdown" not in engine, "AIMLChatEngine has a shutdown method")
for line in blocks(read("docs/python.md"), "text")[0].splitlines():
    name = line.split("(")[0]
    args = engine["__init__" if name == "AIMLChatEngine" else name].args
    names = [a.arg for a in args.args[1:]]
    defaults = [None] * (len(names) - len(args.defaults)) + [ast.literal_eval(d) for d in args.defaults]
    expected = ", ".join(n if i < len(names) - len(args.defaults) else
                         f"{n}={json.dumps(d) if isinstance(d, str) else d}"
                         for i, (n, d) in enumerate(zip(names, defaults)))
    check("signature", line == f"{name}({expected})", f"page says {line!r}, source says {name}({expected})")

# Docker page against the Dockerfile
dockerfile = read("Dockerfile")
docker_page = read("docs/docker.md")
requirements = re.findall(r'pip install [^\n]*?"([^"]+)"', dockerfile)
listed = re.findall(r"^- `([^`]+>=[^`]+)`$", docker_page, re.M)
check("docker", listed == requirements, f"page lists {listed}, Dockerfile installs {requirements}")
port = re.search(r"^EXPOSE (\d+)", dockerfile, re.M).group(1)
for mapped in re.findall(r"8391:(\d+)", docker_page):
    check("docker", mapped == port, f"page maps to {mapped}, Dockerfile exposes {port}")

# converter skip lists
converter = ast.parse(read("scripts/brain_to_locale.py"))
skips = {node.targets[0].id: ast.literal_eval(node.value) for node in converter.body
         if isinstance(node, ast.Assign) and node.targets[0].id in ("_AIML_COMPLEX", "_RIVE_COMPLEX")}
converter_rows = rows(read("docs/converters.md"), "| Format |")
for row, name in zip(converter_rows, ("_AIML_COMPLEX", "_RIVE_COMPLEX"), strict=True):
    check("converter", tuple(ticked(row[1])) == skips[name], f"{name}: page lists {ticked(row[1])}")

for kind, number in counts.items():
    print(f"{kind}: {number} compared")
for error in errors:
    print(f"FAIL {error}")
print(f"differences: {len(errors)}")
sys.exit(1 if errors else 0)
