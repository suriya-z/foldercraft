#!/usr/bin/env python3
"""Check that a workspace's links and paths lead somewhere, and that its map covers it.

    python -I _tools/links.py [ROOT] [--skip FOLDER]... [--graph FILE]

ROOT is the folder to check; by default, the folder that contains _tools/.
Standard library only. Exit status: 0 nothing found, 1 something found,
2 bad arguments or ROOT is not a folder, 3 the check itself failed.

What is read: every .md file below ROOT, leaving out dot-folders, node_modules/,
_archive/, _templates/, raw/, runs/ (finished runs keep the links they were
written with) and any folder named with --skip. Fenced code blocks and inline
code are left out when looking for links.

What counts as broken:
  - a markdown link, image or reference definition whose target does not exist;
    an absolute path, a drive letter or a backslash in a link (links must be
    relative); a link whose capitals differ from the file on disk. Web links,
    #anchors, {placeholders} and [[wikilinks]] are not checked.
  - an @file.md import line (the pointer CLAUDE.md or GEMINI.md holds) that
    leads nowhere.
  - a .md path in consumes: or produces: frontmatter, inline or as a list.
  - a backticked path under an Inputs heading, read from the file's folder or
    from ROOT. A reference input (labelled "Reference" or "every run") must
    exist; any other input only needs its folder, since this run may not have
    made it yet.
  - a backticked _tools/ script that is missing, when ROOT has a _tools/ folder.
  - in AGENTS.md at ROOT, a table row whose first cell is a backticked path that
    does not exist (paths through output/, input/ or runs/ aside).

What counts as missing from the map, when ROOT has an AGENTS.md:
  - a top-level file or folder that AGENTS.md never names (pointer files,
    skipped folders, graph .jsonl files and viz.html aside);
  - next to an _index.md, a subfolder without CONTEXT.md among subfolders that
    have one (index.py cannot list it as a record).

--graph FILE also writes what was read, as JSON lines for viz.py: the root
(relative to FILE), then one object per file (node, type, title, description,
tags), then one per link between two .md files (edge).
"""
import json
import os
import re
import sys
import unicodedata
import urllib.parse
from pathlib import Path

SKIPPED = {"node_modules", "_archive", "_templates", "raw", "runs"}
POINTER_FILES = {"agents.md", "claude.md", "gemini.md"}
THIS_RUN = {"output", "input", "runs"}
COMMANDS = {"python", "python3", "py", "node", "bash", "sh", "npm", "npx", "uv"}
LONG = "\\\\?\\"  # Windows extended-length prefix, so paths past 260 characters can be read

FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
HEADING = re.compile(r"^(#{1,6})[ \t]+(.*)$")
CODE_SPAN = re.compile(r"(`+)(.+?)\1")
SPAN = re.compile(r"`([^`\n]+)`")
REF_DEF = re.compile(r"^ {0,3}\[([^\]\^][^\]]*)\]:[ \t]*(<[^>\n]*>|\S+)")
HREF = re.compile(r"""<a\s[^>]{0,500}?href\s*=\s*["']([^"']+)["']""", re.I)
SCHEME = re.compile(r"^[A-Za-z][A-Za-z0-9+.\-]+:")
DRIVE = re.compile(r"^[A-Za-z]:")
TOOL = re.compile(r"(?<![\w./\-])_tools/[\w.\-]+")
ROW = re.compile(r"^\|\s*`([^`]+)`\s*\|", re.M)


def usage(code):
    print(__doc__.strip(), file=sys.stdout if code == 0 else sys.stderr)
    sys.exit(code)


def stop(message):
    print(f"links.py: {message}", file=sys.stderr)
    sys.exit(2)


def parse_args(argv):
    root, skip, graph, i = None, set(SKIPPED), None, 0
    while i < len(argv):
        arg = argv[i]
        if arg in ("-h", "--help"):
            usage(0)
        if arg in ("--skip", "--graph"):
            if i + 1 >= len(argv) or argv[i + 1].startswith("--"):
                stop(f"{arg} needs a value")
            if arg == "--skip":
                skip.add(argv[i + 1])
            else:
                graph = Path(argv[i + 1])
            i += 2
        elif arg.startswith("--") or root is not None:
            stop(f"unexpected argument {arg}")
        else:
            root, i = Path(arg), i + 1
    root = (root or Path(__file__).resolve().parent.parent).resolve()
    if not root.is_dir():
        stop(f"{root.as_posix()} is not a folder")
    return root, skip, graph


def long(path):
    text = str(path)
    return text if os.name != "nt" or text.startswith(LONG) else LONG + text


def short(text):
    return text[len(LONG):] if text.startswith(LONG) else text


def decode(raw):
    """Text of a file: UTF-16 when it says so, UTF-8 when it is, Windows-1252 otherwise."""
    if raw[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return raw.decode("utf-16", "replace")
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return raw.decode("cp1252", "replace")


def split_front(text):
    text = text.replace("\r\n", "\n")
    if text.startswith("---\n"):
        close = text.find("\n---", 3)
        if close != -1:
            after = text.find("\n", close + 4)
            return text[4:close], ("" if after == -1 else text[after + 1:])
    return "", text


def scalar(front, key):
    for line in front.split("\n"):
        if line.startswith(key + ":"):
            value = line[len(key) + 1:].strip()
            if len(value) > 1 and value[0] == value[-1] == '"':
                try:
                    return str(json.loads(value))
                except ValueError:
                    return value[1:-1]
            if len(value) > 1 and value[0] == value[-1] == "'":
                return value[1:-1].replace("''", "'")
            return re.sub(r"\s+#.*$", "", value)
    return ""


def listed(front, key):
    """Paths in `key: [a.md, b.md]` or in a `key:` line followed by `- a.md` lines."""
    lines, found = front.split("\n"), []
    for n, line in enumerate(lines):
        if not line.startswith(key + ":"):
            continue
        inline = re.sub(r"\s+#.*$", "", line[len(key) + 1:]).strip()
        if inline:
            found += re.findall(r"[^\s\[\],\"']+\.md\b", inline)
            continue
        for item in lines[n + 1:]:
            m = re.match(r"\s*-\s+[\"']?([^\"'#\s][^\"'#]*?)[\"']?\s*(#.*)?$", item)
            if not m:
                break
            found.append(m.group(1))
    return [p for p in found if p.endswith(".md")]


def prose(body):
    """Lines outside fenced code blocks."""
    fence = None
    for line in body.split("\n"):
        m = FENCE.match(line)
        if fence:
            if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence) \
                    and not line.strip()[len(m.group(1)):].strip():
                fence = None
            continue
        if m:
            fence = m.group(1)
            continue
        yield line


def link_targets(line):
    """Targets of [text](target) and ![alt](target), read in one pass over the line."""
    targets, opener, i = [], line.find("["), line.find("](")
    while i != -1:
        if opener == -1 or opener > i:
            i = line.find("](", i + 2)
            continue
        start = end = i + 2
        if start < len(line) and line[start] == "<":
            end = line.find(">", start)
            if end != -1:
                targets.append(line[start + 1:end])
            i = line.find("](", max(end, start))
            continue
        depth = 0
        while end < len(line):
            c = line[end]
            if c == "(":
                depth += 1
            elif c == ")":
                if depth == 0:
                    break
                depth -= 1
            elif c in " \t":
                rest = line[end:].lstrip()
                close = line.find(")", end)
                if rest[:1] not in ('"', "'", "(") and close != -1:
                    end = close  # a bare space inside the target, as some editors write it
                break
            end += 1
        if end > start:
            targets.append(line[start:end])
        i = line.find("](", end)
    return targets


def looks_like_path(text):
    if not text or any(c in text for c in "{}<>*?|=") or text.startswith("-") or SCHEME.match(text):
        return False
    return "/" in text or bool(re.search(r"\.\w{1,5}$", text))


class Workspace:
    def __init__(self, root, skip):
        self.root, self.skip = root, skip
        self.real_root = short(os.path.realpath(long(root)))
        self.has_tools = (root / "_tools").is_dir()
        self.broken, self.missing, self.nodes, self.edges = [], [], [], []
        self.checked = 0
        self._exists, self._listing = {}, {}

    # -- the file system, cached --------------------------------------------
    def exists(self, path):
        key = str(path)
        if key not in self._exists:
            self._exists[key] = os.path.exists(long(key))
        return self._exists[key]

    def names_in(self, folder):
        key = str(folder)
        if key not in self._listing:
            try:
                names = set(os.listdir(long(key)))
            except OSError:
                names = set()
            self._listing[key] = (names, {n.lower(): n for n in names})
        return self._listing[key]

    def capitals_match(self, path):
        try:
            parts = path.relative_to(self.root).parts
        except ValueError:
            return True
        here = self.root
        for part in parts:
            names, lowered = self.names_in(here)
            if part not in names and part.lower() in lowered:
                return False
            here = here / part
        return True

    def locate(self, base, relative):
        """The path `relative` names from `base`, None if nothing is there, "case" if only the capitals differ."""
        for variant in dict.fromkeys((relative, unicodedata.normalize("NFC", relative),
                                      unicodedata.normalize("NFD", relative))):
            path = Path(os.path.normpath(base / variant))
            if self.exists(path):
                return path if self.capitals_match(path) else "case"
        return None

    def files(self):
        found = []
        for folder, subfolders, names in os.walk(long(self.root), onerror=self.unreadable):
            subfolders[:] = [d for d in subfolders if not d.startswith(".") and d not in self.skip
                             and self.inside(os.path.join(folder, d))]
            found += [Path(short(folder)) / n for n in names if n.lower().endswith(".md")]
        return sorted(found, key=lambda p: p.relative_to(self.root).as_posix())

    def inside(self, folder):
        real = short(os.path.realpath(long(folder)))  # a symlink or junction that leaves the root is not followed
        return real == self.real_root or real.startswith(self.real_root + os.sep)

    def unreadable(self, error):
        self.broken.append(f"{short(str(error.filename))}: folder could not be read ({error.strerror or error})")

    # -- checks -------------------------------------------------------------
    def link(self, source, name, raw):
        target = raw.strip()
        if target.startswith("<") and target.endswith(">"):
            target = target[1:-1]
        if not target or target.startswith("#") or "{" in target or SCHEME.match(target):
            return
        self.checked += 1
        if "\\" in target:
            self.broken.append(f"{name}: {raw} (backslash; write /)")
            return
        if target.startswith(("/", "~")) or DRIVE.match(target):
            self.broken.append(f"{name}: {raw} (absolute path; links are relative)")
            return
        path = urllib.parse.unquote(target.split("#", 1)[0].split("?", 1)[0])
        if not path:
            return
        found = self.locate(source.parent, path)
        if found is None:
            self.broken.append(f"{name}: {raw}")
        elif found == "case":
            self.broken.append(f"{name}: {raw} (capitals differ from the file on disk)")
        elif found.suffix.lower() == ".md" and found != source:
            relative = os.path.relpath(found, self.root)
            if not relative.startswith(".."):
                self.edges.append((name, Path(relative).as_posix()))

    def input_path(self, source, name, path, strict):
        self.checked += 1
        for base in (source.parent, self.root):
            where = Path(os.path.normpath(base / path))
            if self.exists(where) or (not strict and os.path.isdir(long(where.parent))):
                return
        self.broken.append(f"{name}: input `{path}`")

    def tool(self, name, path):
        self.checked += 1
        if not self.exists(self.root / path):
            self.broken.append(f"{name}: `{path}`")

    def read(self, source):
        name = source.relative_to(self.root).as_posix()
        try:
            with open(long(source), "rb") as handle:
                text = decode(handle.read())
        except OSError as error:
            self.broken.append(f"{name}: could not be read ({error.strerror or error})")
            return
        front, body = split_front(text)
        for key in ("consumes", "produces"):
            for path in listed(front, key):
                self.link(source, name, path)
        title, in_inputs = scalar(front, "title"), False
        for line in prose(body):
            heading = HEADING.match(line)
            if heading:
                text = heading.group(2).rstrip().rstrip("#").rstrip()
                in_inputs = text.lower().startswith("inputs")
                if not title and heading.group(1) == "#":
                    title = text
                continue
            pointer = line.strip()[1:] if line.strip().startswith("@") else ""
            if pointer.endswith(".md") and " " not in pointer and not pointer.startswith(("~", "/"))                     and not DRIVE.match(pointer):
                self.link(source, name, pointer)
            plain = CODE_SPAN.sub(" ", line)
            for target in link_targets(plain):
                self.link(source, name, target)
            definition = REF_DEF.match(plain)
            if definition:
                self.link(source, name, definition.group(2))
            for target in HREF.findall(plain):
                self.link(source, name, target)
            spans = SPAN.findall(line)
            if in_inputs and spans and not line.strip().lower().startswith("do not load"):
                label = line[:line.find("`")]
                label = label[:label.find(":")] if ":" in label else label
                strict = "reference" in label.lower() or "every run" in label.lower()
                for span in spans:
                    words = span.split()
                    whole = len(words) > 1 and words[0].lower() not in COMMANDS                         and not any(w.startswith("-") for w in words) and looks_like_path(span.strip())
                    for token in [span.strip()] if whole else words:  # `ref/my rules.md` is one path
                        token = token.rstrip(".,;:)")
                        if looks_like_path(token):
                            self.input_path(source, name, token, strict)
            elif self.has_tools:
                for span in spans:
                    for path in TOOL.findall(span):
                        self.tool(name, path)
        self.nodes.append({"node": name, "type": scalar(front, "type"), "title": title or source.stem,
                           "description": scalar(front, "description"), "tags": scalar(front, "tags")})

    def entry_file(self):
        entry = self.root / "AGENTS.md"
        if not entry.is_file():
            return
        text = decode(entry.read_bytes()).replace("\r\n", "\n")
        for cell in ROW.findall(text):
            message = f"AGENTS.md: `{cell}`"
            if looks_like_path(cell) and not THIS_RUN & set(cell.strip("/").split("/")) \
                    and not self.exists(Path(os.path.normpath(self.root / cell))) and message not in self.broken:
                self.checked += 1
                self.broken.append(message)
        for item in sorted(self.root.iterdir(), key=lambda p: p.name):
            plain = item.name
            if plain.startswith(".") or plain.lower() in POINTER_FILES or plain in self.skip \
                    or item.suffix == ".jsonl" or plain == "viz.html":
                continue
            if not re.search(rf"(?<![\w.\-/]){re.escape(plain)}(?![\w\-])", text):
                self.missing.append(f"AGENTS.md: does not name `{plain}{'/' if item.is_dir() else ''}`")

    def shelves(self, files):
        for index in (f for f in files if f.name == "_index.md"):
            folder = index.parent
            subfolders = sorted(d for d in folder.iterdir() if d.is_dir() and d.name[0] not in "._"
                                and d.name not in self.skip)
            with_contract = [d for d in subfolders if (d / "CONTEXT.md").is_file()]
            if with_contract:
                for d in subfolders:
                    if d not in with_contract:
                        self.missing.append(f"{d.relative_to(self.root).as_posix()}/: no CONTEXT.md, so "
                                            f"{index.relative_to(self.root).as_posix()} cannot list it")

    def write_graph(self, path):
        path = path.resolve()
        try:
            where = Path(os.path.relpath(self.root, path.parent)).as_posix()
        except ValueError:  # on another drive
            where = self.root.as_posix()
        lines = [json.dumps({"root": where})]
        lines += [json.dumps(n, ensure_ascii=False) for n in self.nodes]
        lines += [json.dumps({"edge": list(e)}, ensure_ascii=False) for e in dict.fromkeys(self.edges)]
        path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def main(argv):
    root, skip, graph = parse_args(argv)
    workspace = Workspace(root, skip)
    files = workspace.files()
    for source in files:
        workspace.read(source)
    workspace.entry_file()
    workspace.shelves(files)
    if graph:
        workspace.write_graph(graph)
    for line in workspace.broken + workspace.missing:
        print(line)
    print(f"{len(files)} files, {workspace.checked} links and paths checked, "
          f"{len(workspace.missing)} not on the map, {len(workspace.broken)} broken")
    return 1 if workspace.broken or workspace.missing else 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        sys.exit(main(sys.argv[1:]))
    except SystemExit:
        raise
    except Exception as error:  # report a failed check plainly, never as a pass
        print(f"links.py: the check failed: {error}", file=sys.stderr)
        sys.exit(3)
