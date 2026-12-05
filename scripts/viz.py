#!/usr/bin/env python3
"""Draw one or more workspace graphs as a single page, viz.html.

    python -I _tools/links.py --graph graph.jsonl
    python -I _tools/viz.py graph.jsonl [more.jsonl ...] [-o viz.html]

Each graph file comes from links.py --graph. The page is written beside the first
graph file unless -o names another path. It loads cytoscape and marked from
jsDelivr, so viewing it needs the internet. It holds the full text of every note
it draws: share it only where you would share the folder.

- Every .md file is a node, except the catalogs that link to everything
  (AGENTS.md and its pointer files, index.md, _index.md, log.md).
- Nodes are coloured by their frontmatter type and sized by how many links they
  have; the page opens on the most-linked note. Click a node to read the note,
  and follow the links inside it to move around the graph.
- Several graph files drawn together share one page, and links between them
  become edges.

Exit status: 0 written, 2 bad arguments or a graph file that cannot be used.
Standard library only.
"""
import json
import os
import re
import sys
import urllib.parse
from collections import Counter
from pathlib import Path

HUB_FILES = ("agents.md", "claude.md", "gemini.md", "_index.md", "index.md", "log.md")
PALETTE = ("#2563eb", "#16a34a", "#dc2626", "#9333ea", "#d97706", "#0891b2",
           "#db2777", "#65a30d", "#b45309", "#475569", "#0f766e", "#7c3aed")
LINK_IN_NOTE = re.compile(r"(!?\[[^\]\n]*\]\()(<[^>\n]+>|[^)\s]+)")
HAS_SCHEME = re.compile(r"^[A-Za-z][A-Za-z0-9+.\-]+:")


def stop(message):
    print(f"viz.py: {message}", file=sys.stderr)
    sys.exit(2)


def decode(raw):
    if raw[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return raw.decode("utf-16", "replace")
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return raw.decode("cp1252", "replace")


def note_text(path):
    """A note without its frontmatter block."""
    text = decode(path.read_bytes()).replace("\r\n", "\n")
    if not text.startswith("---\n"):
        return text
    close = text.find("\n---", 3)
    if close == -1:
        return text
    newline = text.find("\n", close + 4)
    return text[newline + 1:].lstrip("\n") if newline != -1 else ""


def workspace_title(base):
    for candidate in ("AGENTS.md", "CLAUDE.md", "index.md"):
        file = base / candidate
        if file.is_file():
            for row in note_text(file).split("\n"):
                if row[:2] == "# ":
                    return row[2:].strip()
    return base.name


def read_graph_file(graph_path):
    """The folder a graph file describes, its node records and its links."""
    try:
        rows = decode(graph_path.read_bytes()).splitlines()
    except OSError as error:
        stop(f"cannot read {graph_path}: {error.strerror or error}")
    base, notes, links = None, [], []
    for number, row in enumerate(rows, 1):
        if not row.strip():
            continue
        try:
            record = json.loads(row)
        except ValueError:
            record = None
        if not isinstance(record, dict):
            stop(f"{graph_path}, line {number}: not a JSON object; make the file with links.py --graph")
        if "root" in record:
            base = Path(os.path.normpath(graph_path.resolve().parent / str(record["root"])))
        elif "node" in record:
            notes.append(record)
        elif isinstance(record.get("edge"), list) and len(record["edge"]) == 2:
            links.append(tuple(str(end) for end in record["edge"]))
    if base is None or not base.is_dir():
        stop(f"{graph_path} names no folder to draw; make it with links.py --graph")
    return base, notes, links


def inside(path, base):
    try:
        path.relative_to(base)
    except ValueError:
        return False
    return True


def collect(graphs, page_folder):
    """Node data for every note still on disk, keyed both by id and by file."""
    clash = Counter(base.name for base, _, _ in graphs)
    by_file, by_id, nodes = {}, {}, []
    for base, notes, _ in graphs:
        prefix = "" if len(graphs) == 1 else (base.name if clash[base.name] == 1 else f"{base.parent.name}/{base.name}") + "/"
        for record in notes:
            relative = str(record.get("node", ""))
            file = Path(os.path.normpath(base / relative))
            # a graph file cannot point the page at anything outside its folder, or at a catalog
            if Path(relative).name.lower() in HUB_FILES or not relative.lower().endswith(".md") \
                    or not inside(file, base) or not file.is_file():
                continue
            node_id = prefix + relative[:-3]
            by_file[file], by_id[node_id] = node_id, file
            tags = [t.strip() for t in re.split(r"[\[\],]", str(record.get("tags") or "")) if t.strip()]
            nodes.append({"id": node_id, "label": str(record.get("title") or Path(relative).stem),
                          "type": str(record.get("type") or "untyped"),
                          "description": str(record.get("description") or ""), "tags": tags,
                          "resource": urllib.parse.quote(Path(os.path.relpath(file, page_folder)).as_posix())})
    return nodes, by_file, by_id


def connect(graphs, by_file):
    pairs = []
    for base, _, links in graphs:
        for start, end in links:
            a = by_file.get(Path(os.path.normpath(base / start)))
            b = by_file.get(Path(os.path.normpath(base / end)))
            if a and b and a != b and (a, b) not in pairs:
                pairs.append((a, b))
    return pairs


def readable_body(file, by_file, page_folder):
    """The note's markdown, with links to other notes turned into in-page jumps."""
    def retarget(found):
        written = found.group(2)
        target = written[1:-1] if written.startswith("<") else written
        if HAS_SCHEME.match(target) or target.startswith("#"):
            return found.group(0)
        points_to = Path(os.path.normpath(file.parent / urllib.parse.unquote(target.split("#", 1)[0])))
        if points_to in by_file:
            return found.group(1) + "#n=" + urllib.parse.quote(by_file[points_to])
        if points_to.exists():
            return found.group(1) + urllib.parse.quote(Path(os.path.relpath(points_to, page_folder)).as_posix())
        return found.group(0)
    return LINK_IN_NOTE.sub(retarget, note_text(file))


def main(argv):
    if argv[:1] in (["-h"], ["--help"]):
        print(__doc__.strip())
        return 0
    graph_paths, page, position = [], None, 0
    while position < len(argv):
        if argv[position] == "-o":
            if position + 1 == len(argv):
                stop("-o needs a file name")
            page = Path(argv[position + 1])
            position += 2
            continue
        graph_paths.append(Path(argv[position]))
        position += 1
    if not graph_paths:
        print(__doc__.strip(), file=sys.stderr)
        return 2

    graphs = [read_graph_file(p) for p in graph_paths]
    page = (page or graph_paths[0].resolve().parent / "viz.html").resolve()
    nodes, by_file, by_id = collect(graphs, page.parent)
    pairs = connect(graphs, by_file)

    links_per_node = Counter(end for pair in pairs for end in pair)
    busiest = max(links_per_node.values(), default=1)
    type_order = [t for t, _ in sorted(Counter(n["type"] for n in nodes).items(), key=lambda kv: (-kv[1], kv[0]))]
    rank = {t: i for i, t in enumerate(type_order)}
    colour_of = {t: PALETTE[i % len(PALETTE)] for t, i in rank.items()}
    for node in nodes:
        node["colour"] = colour_of[node["type"]]
        node["size"] = round(14 + 24 * (links_per_node[node["id"]] / busiest) ** 0.5)
    nodes.sort(key=lambda n: (rank[n["type"]], n["id"]))
    opening = ""
    for node in nodes:
        if not opening or links_per_node[node["id"]] > links_per_node[opening]:
            opening = node["id"]

    page_data = {"nodes": [{"data": n} for n in nodes],
                 "edges": [{"data": {"id": f"{a} -> {b}", "source": a, "target": b}} for a, b in pairs],
                 "bodies": {n["id"]: readable_body(by_id[n["id"]], by_file, page.parent) for n in nodes},
                 "types": type_order, "colours": colour_of, "start": opening}
    # no raw "<" inside the script block, so nothing in a note can end it early
    as_script = json.dumps(page_data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    title = json.dumps(" + ".join(workspace_title(base) for base, _, _ in graphs), ensure_ascii=False).replace("<", "\\u003c")
    with open(page, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(PAGE_HEAD + f"window.BUNDLE_NAME = {title};\nwindow.BUNDLE = {as_script};\n" + PAGE_TAIL)
    print(f"wrote {page.name}: {len(nodes)} nodes, {len(pairs)} edges")
    return 0


PAGE_HEAD = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Workspace graph</title>
<script src="https://cdn.jsdelivr.net/npm/cytoscape@3.28.1/dist/cytoscape.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/marked@12.0.0/marked.min.js"></script>
<style>
:root { color-scheme: light dark; --bg: #ffffff; --fg: #1f2328; --muted: #656d76; --line: #d0d7de; --panel: #f6f8fa; --link: #0969da; }
@media (prefers-color-scheme: dark) {
  :root { --bg: #0d1117; --fg: #e6edf3; --muted: #9198a1; --line: #30363d; --panel: #161b22; --link: #4493f8; }
}
* { box-sizing: border-box; }
body { margin: 0; height: 100vh; display: grid; grid-template-rows: auto 1fr; grid-template-columns: 1fr minmax(320px, 38%);
       font: 14px/1.55 system-ui, -apple-system, "Segoe UI", sans-serif; background: var(--bg); color: var(--fg); }
header { grid-column: 1 / 3; display: flex; flex-wrap: wrap; align-items: center; gap: 10px 14px; padding: 8px 16px; border-bottom: 1px solid var(--line); }
header h1 { font-size: 15px; margin: 0; }
#find { min-width: 200px; padding: 4px 9px; border: 1px solid var(--line); border-radius: 6px; background: var(--bg); color: var(--fg); font: inherit; }
#types { display: flex; flex-wrap: wrap; gap: 6px; }
#types button { display: inline-flex; align-items: center; gap: 6px; padding: 1px 10px; border: 1px solid var(--line); border-radius: 999px;
                background: var(--bg); color: var(--fg); font: inherit; font-size: 12px; cursor: pointer; }
#types button.off { opacity: .45; text-decoration: line-through; }
#types i { width: 9px; height: 9px; border-radius: 50%; }
#graph { min-width: 0; min-height: 0; }
#note { min-height: 0; overflow: auto; padding: 16px 22px; border-left: 1px solid var(--line); background: var(--panel); }
#note h2 { margin: 0 0 4px; font-size: 18px; }
#note .meta { margin: 0 0 12px; color: var(--muted); font-size: 12px; }
#note .tag { display: inline-block; margin: 0 4px 4px 0; padding: 0 7px; border: 1px solid var(--line); border-radius: 4px; font-size: 12px; }
#note a { color: var(--link); }
#note pre { overflow: auto; padding: 10px; border: 1px solid var(--line); border-radius: 6px; background: var(--bg); }
#note code { font-family: ui-monospace, Consolas, monospace; font-size: 12.5px; }
#note table { border-collapse: collapse; }
#note th, #note td { padding: 3px 8px; border: 1px solid var(--line); }
#note img { max-width: 100%; }
.empty { color: var(--muted); }
</style>
</head>
<body>
<header><h1 id="name"></h1><input id="find" type="search" placeholder="Find a note" aria-label="Find a note"><div id="types"></div></header>
<div id="graph"></div>
<article id="note"><p class="empty">Click a note to read it.</p></article>
<script>
"""

PAGE_TAIL = """</script>
<script>
(function () {
  const data = window.BUNDLE;
  document.title = window.BUNDLE_NAME + " - workspace graph";
  document.getElementById("name").textContent = window.BUNDLE_NAME;
  const escape = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  // raw HTML in a note is shown as text, never run
  marked.use({ renderer: { html(token) { return escape(typeof token === "string" ? token : (token.raw || token.text || "")); } } });

  const ink = getComputedStyle(document.body).color;
  const cy = cytoscape({
    container: document.getElementById("graph"),
    elements: { nodes: data.nodes, edges: data.edges },
    layout: { name: data.nodes.length > 400 ? "grid" : "cose", animate: false },
    wheelSensitivity: 0.3,
    style: [
      { selector: "node", style: { "background-color": "data(colour)", width: "data(size)", height: "data(size)", label: "data(label)",
                                   color: ink, "font-size": 10, "text-valign": "bottom", "text-margin-y": 4,
                                   "text-wrap": "ellipsis", "text-max-width": 140 } },
      { selector: "edge", style: { width: 1, "line-color": "#8c959f", "target-arrow-color": "#8c959f", "target-arrow-shape": "triangle",
                                   "arrow-scale": 0.7, "curve-style": "bezier", opacity: 0.6 } },
      { selector: ".dim", style: { opacity: 0.12 } },
      { selector: "node:selected", style: { "border-width": 3, "border-color": "#f59e0b" } }
    ]
  });

  const hidden = new Set();
  const typeBar = document.getElementById("types");
  data.types.forEach((type) => {
    const button = document.createElement("button"), dot = document.createElement("i");
    dot.style.background = data.colours[type];
    button.append(dot, document.createTextNode(type));
    button.addEventListener("click", () => {
      if (hidden.has(type)) hidden.delete(type); else hidden.add(type);
      button.classList.toggle("off", hidden.has(type));
      cy.nodes().forEach((n) => n.style("display", hidden.has(n.data("type")) ? "none" : "element"));
    });
    typeBar.append(button);
  });

  document.getElementById("find").addEventListener("input", (event) => {
    const words = event.target.value.trim().toLowerCase();
    cy.nodes().forEach((n) => n.toggleClass("dim", words !== "" && !(n.data("label") + " " + n.id()).toLowerCase().includes(words)));
  });

  const panel = document.getElementById("note");
  function show(id) {
    const node = cy.getElementById(id);
    if (node.empty()) return;
    cy.$(":selected").unselect();
    node.select();
    cy.animate({ center: { eles: node }, duration: 250 });
    const d = node.data();
    const heading = document.createElement("h2");
    heading.textContent = d.label;
    const meta = document.createElement("p");
    meta.className = "meta";
    const file = document.createElement("a");
    file.href = d.resource;
    file.textContent = d.id + ".md";
    file.target = "_blank";
    file.rel = "noopener";
    meta.append(document.createTextNode(d.type + " \\u00b7 "), file);
    panel.replaceChildren(heading, meta);
    if (d.description) {
      const p = document.createElement("p");
      p.textContent = d.description;
      panel.append(p);
    }
    if (d.tags.length) {
      const p = document.createElement("p");
      d.tags.forEach((t) => { const s = document.createElement("span"); s.className = "tag"; s.textContent = t; p.append(s); });
      panel.append(p);
    }
    const text = document.createElement("div");
    text.innerHTML = marked.parse(data.bodies[id] || "", { gfm: true });
    text.querySelectorAll("a[href]").forEach((a) => {
      const href = a.getAttribute("href");
      if (/^\\s*(javascript|vbscript|data):/i.test(href)) a.removeAttribute("href");
      else if (!href.startsWith("#")) { a.target = "_blank"; a.rel = "noopener"; }
    });
    panel.append(text);
  }

  cy.on("tap", "node", (event) => { location.hash = "n=" + encodeURIComponent(event.target.id()); });
  function follow() {
    const m = location.hash.match(/^#n=(.+)$/);
    if (m) show(decodeURIComponent(m[1]));
  }
  window.addEventListener("hashchange", follow);
  if (location.hash) follow(); else if (data.start) show(data.start);
})();
</script>
</body>
</html>
"""



if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
