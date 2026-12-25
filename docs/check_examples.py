#!/usr/bin/env python3
"""Compare the tables and examples of the pages with the source. Standard library only.

The Python example and the shell commands are not run: they need macOS, a model download
or the conversion dependencies.
"""
import ast
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PACKAGE = ROOT / "ovos_stt_plugin_coreml"
FAILURES = []


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def compare(name, documented, source):
    if documented != source:
        FAILURES.append(f"{name}\n  pages : {documented}\n  source: {source}")
    size = len(source) if isinstance(source, (dict, set, list, tuple)) else 1
    print(f"compared {name}: {size}")


def table(path, header, section=None):
    """Rows of the table whose first header cell is `header`, as lists of cells."""
    rows, inside = [], False
    text = read(path)
    if section:
        text = text.split(f"\n## {section}\n")[1].split("\n## ")[0]
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not line.startswith("|"):
            inside = False
        elif cells[0] == header:
            inside = True
        elif inside and not set(cells[0]) <= {"-"}:
            rows.append(cells)
    return rows


def ticks(cell):
    return re.findall(r"`([^`]+)`", cell)


source = read("ovos_stt_plugin_coreml/__init__.py")
tree = ast.parse(source)
assigned = {}
for node in tree.body:
    if isinstance(node, (ast.Assign, ast.AnnAssign)):
        target = node.targets[0] if isinstance(node, ast.Assign) else node.target
        assigned[target.id] = node.value


def value(node):
    """Evaluate a literal that may name other module constants."""
    if isinstance(node, ast.Name):
        return value(assigned[node.id])
    if isinstance(node, ast.Dict):
        return {value(k): value(v) for k, v in zip(node.keys, node.values)}
    if isinstance(node, ast.List):
        return [value(e) for e in node.elts]
    return ast.literal_eval(node)


best = value(assigned["_LANG_BEST_REPO"])
all_repos = {repo for repos in value(assigned["_ALL_REPOS"]).values() for repo in repos}

# Config keys and defaults
keys = {"lang": None}  # read by the STT base class of ovos-plugin-manager
compute_units = []
for node in ast.walk(tree):
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
        owner = ast.unparse(node.func.value)
        args = node.args
        if owner == "self.config" and node.func.attr == "get" and isinstance(args[0], ast.Constant):
            default = args[1].value if len(args) > 1 else None
            keys[args[0].value] = keys.get(args[0].value) or default
        if owner == "self" and node.func.attr == "_resolve":
            keys.setdefault(args[0].value, None)
    if isinstance(node, ast.Assign) and ast.unparse(node.targets[0]) == "_cu_map" \
            and all(isinstance(k, ast.Constant) for k in node.value.keys):
        compute_units = [k.value for k in node.value.keys]

rows = {ticks(r[0])[0]: r for r in table("README.md", "Key")}
compare("README config keys", sorted(rows), sorted(keys))
compare("README config defaults",
        {k: ticks(rows[k][1])[0] for k, v in keys.items() if v is not None and k in rows},
        {k: str(v) for k, v in keys.items() if v is not None})
compare("README compute_units values", ticks(rows["compute_units"][2]), compute_units)

# Entry point and every mycroft.conf block
entry = re.search(r"PLUGIN_ENTRY_POINT = '([^=]+) = ([^:]+):(\w+)'", read("setup.py"))
name = entry.group(1)
compare("entry point class", entry.group(3),
        next(n.name for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "CoremlSTT"))
pages = ["README.md"] + sorted(str(p.relative_to(ROOT)) for p in (ROOT / "docs").glob("*.md"))
blocks = 0
for page in pages:
    for block in re.findall(r"```json\n(.*?)```", read(page), re.S):
        stt = json.loads(block)["stt"]
        blocks += 1
        compare(f"{page} module", stt["module"], name)
        compare(f"{page} unknown keys", sorted(set(stt[name]) - set(keys)), [])
        if "repo_id" in stt[name]:
            compare(f"{page} repo_id is listed", stt[name]["repo_id"] in all_repos, True)
    for block in re.findall(r"```python\n(.*?)```", read(page), re.S):
        ast.parse(block)
        for path in re.findall(r'AudioFile\("([^"]+)"\)', block):
            compare(f"{page} audio file exists", (ROOT / path).is_file(), True)
compare("JSON blocks found", blocks >= 6, True)

# Default models
documented = {}
for language, repo in table("docs/models.md", "Language"):
    documented[language] = ticks(repo)[0] if ticks(repo) else repo
expected = {}
leaders = ["pt-PT", "pt-BR", "es-CO", "fr-FR", "it-IT", "de-DE", "nl-NL", "da-DK",
           "kab", "hi-IN", "bn-IN", "mwr"]
for tag in leaders:
    expected[tag] = best.get(tag.split("-")[0], "not supported: English model")
covered = {tag.split("-")[0] for tag in leaders}
for base in sorted(set(best) - covered):
    expected[base] = best[base]
compare("default models", list(documented.items()), list(expected.items()))
for page in ("README.md", "docs/index.md"):
    compare(f"{page} language count",
            re.search(r"default model for (\d+) language codes", read(page)).group(1), str(len(best)))

# Weight suffixes
suffixes = re.search(r'for suffix in (.*?); do', read("scripts/validate_hf_models.sh")).group(1)
compare("weight suffixes",
        {ticks(r[0])[0].removeprefix("-coreml") for r in table("docs/models.md", "Name ends with")},
        set(json.loads("[" + suffixes.replace('" "', '", "') + "]")))

# Metadata keys and component names
meta_keys = set(re.findall(r'self\.meta(?:\.get\(|\[)"(\w+)"', source))
compare("metadata keys", sorted(ticks(r[0])[0] for r in table("docs/configuration.md", "Metadata key")),
        sorted(meta_keys))
components = set(re.findall(r'self\._resolve\("\w+", "(\w+)"\)', source.replace("\n            ", "")))
names = re.search(r"component names:\n\n(.*?)\n\n", read("docs/configuration.md"), re.S).group(1)
compare("component names", sorted(set(ticks(names))), sorted(components))

# Decoder constants
lm = read("ovos_stt_plugin_coreml/lm.py")
decoding = read("docs/decoding.md")
compare("beam search token candidates", re.search(r"(\d+) most probable", decoding).group(1),
        re.search(r"token_candidates: int = (\d+)", lm).group(1))
compare("unknown word score", re.search(r"unigram value of (-[\d.]+)\.", decoding).group(1),
        re.search(r"_UNK_LOG_PROB = (-[\d.]+)", lm).group(1))


def options(path):
    """Typer options of a script as {flag: default}."""
    found = {}
    for node in ast.walk(ast.parse(read(path))):
        if isinstance(node, ast.FunctionDef):
            for arg, default in zip(node.args.args[-len(node.args.defaults):], node.args.defaults):
                if isinstance(default, ast.Call) and ast.unparse(default.func) == "typer.Option":
                    flag = next((a.value for a in default.args[1:] if isinstance(a, ast.Constant)),
                                "--" + arg.arg.replace("_", "-"))
                    found[flag] = ast.unparse(default.args[0])
    return found


for script, section in (("convert_nvidia_parakeet.py", "Convert a model"),
                        ("quantize_nvidia_parakeet.py", "Compress the weights")):
    found = options(f"scripts/{script}")
    rows_of = {ticks(r[0])[0]: r for r in table("docs/conversion.md", "Option", section)}
    compare(f"{script} option names", sorted(rows_of), sorted(found))
    literal = {}
    for flag, default in found.items():
        if default.startswith("Path("):
            default = default[len("Path("):-1]
        parsed = ast.literal_eval(default)
        if parsed not in (None, False, "", Ellipsis):
            literal[flag] = str(parsed)
    compare(f"{script} option defaults",
            {flag: ticks(rows_of[flag][1])[0] for flag in literal if flag in rows_of}, literal)

scripts = {p.name for p in (ROOT / "scripts").iterdir() if p.suffix in (".py", ".sh")}
listed = {ticks(r[0])[0] for r in table("docs/conversion.md", "Script")}
main_scripts = {"convert_nvidia_parakeet.py", "quantize_nvidia_parakeet.py"}
compare("script list", sorted(listed | main_scripts), sorted(scripts))

# Install commands
floor = re.search(r"^coremltools\S+", read("requirements.txt"), re.M).group(0)
compare("README coremltools floor", f'"{floor}"' in read("README.md"), True)
project = read("scripts/pyproject.toml")
block = re.search(r"dependencies = \[(.*?)\n\]", project, re.S).group(1)
deps = {d for d in re.findall(r'^\s*"([^"]+)"', block, re.M) if not d.startswith("pyobjc")}
command = re.search(r"uv pip install (\"coremltools.*)", read("docs/conversion.md")).group(1)
compare("conversion dependencies", sorted(a or b for a, b in re.findall(r'"([^"]+)"|(\S+)', command)),
        sorted(deps))

if FAILURES:
    print("\n" + "\n".join(FAILURES))
    sys.exit(1)
print("pages agree with the source")
