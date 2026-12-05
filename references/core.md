# Core reference

What the defaults in SKILL.md rest on. Turn to it when you write a contract, when someone disputes a structural decision, or when you test a workspace against the method.

Contents: Five layers of context · How a contract is laid out · Names · Catalog and shelf rules · Small steps

## Five layers of context

The question a piece of text answers tells you which layer it belongs to. Text that answers "which rules apply" does not go in a routing file.

| Layer | Usual file | What it tells the reader | Kind | Size |
|---|---|---|---|---|
| L0 | `AGENTS.md` | what this place is | routing | 300–800 tokens |
| L1 | root `CONTEXT.md` | which part to go to | routing | 200–500 tokens |
| L2 | stage `CONTEXT.md` | what to do here | **where control sits** | 200–500 tokens |
| L3 | `references/`, `_shared/` | which rules apply | factory, stable | 500–2k tokens |
| L4 | `output/`, run files | what is being worked on | product, per run | varies |

- L0 to L2 make up the catalog: short, stable, carrying no content.
- L2 is where the whole system is steered. Its Inputs list makes the choice of what the model sees explicit: written down, editable and open to inspection, instead of left to the agent.
- L3 against L4 is the factory against the product. L3 says how things are done (`voice.md`, `design-system.md`, `schema.md`); L4 is what is being made (`research-output.md`, `draft.md`).
- When an L3 collection grows too long to scan, give it its own `CONTEXT.md` that routes inside it: the L1 pattern again, one level down.

## How a contract is laid out

Each working folder has a `CONTEXT.md` along these lines (start from `assets/templates/stage-CONTEXT.md`):

```markdown
# 02_draft - write the report draft

One job: produce a draft of the report from this run's research.

## Inputs
- Working (this run): `../01_research/output/research.md`
- Reference (every run): `../../_shared/voice.md`
- Reference (every run): `references/structure.md`

Do NOT load: the other stages' references, past runs, everything in `_shared/`.

Skills and tools: none.

## Process
1. If an input is missing or empty, stop and name it.
2. Write the draft in the order structure.md sets out, in the tone voice.md describes.
3. Stay under 1,200 words.

## Outputs
- `report_draft.md` -> `output/`

## Check
A person reads the draft and confirms the argument still runs in the order the research set. They correct it where it sits; the next stage reads the file as they leave it.
```

Rules for contracts:

- Inputs are precise paths in backticks, grouped as working (this run) and reference (every run).
- A skill or MCP server a step uses is named in that step's contract, beside the moment it comes in, so the agent reaches for it there and nowhere else. One that every step uses is named once, in the entry file.
- The process is a short numbered list. Constraints live in L3 files and are pointed to, not copied in. A step that is code gives the command for it.
- Run commands from the workspace root and begin them with `python -I`. Isolated mode stops a file planted next to the script from being imported in place of a real module. Write `python3` or `py` where that is the interpreter's name.
- There is exactly one check, described as an action that someone, a script or a small model carries out. "Review it" is not a check.
- A script or model check writes `check.md` next to the output, first line `pass` or `fail: <why>`.

## Names

- The entry file is called `AGENTS.md`. An agent that expects some other name is given a one-line file pointing to it, not a duplicate. The pointer syntax, as of October 2026: `CLAUDE.md` contains `@AGENTS.md` for Claude Code; `GEMINI.md` contains `@./AGENTS.md` for Gemini CLI; any other agent gets a file saying "Read AGENTS.md first."
- Stage folders are `NN_kebab-name`, such as `01_research`. Ordered files inside a folder take a number-only prefix, such as `00-tracker.md`.
- Folders whose names start with an underscore are about the workspace rather than part of the work, and they sort first: `_shared/` (the factory), `_templates/`, `_tools/` (the scripts), `_meta/` (the schema and other rules), `_archive/`.
- Records and nodes use kebab-case slugs when machines mostly read them, or Title Case for files a person looks through daily, as in an Obsidian vault. Settle on one for the whole workspace and record it in the schema: a schema that names files one way while the files drift another is the commonest way these structures decay.
- A content file may start with its type: `data-customer-list.md`.
- Files a run creates carry their state or date in the name: `api-auth-guide-draft.md`, `api-auth-guide-v2.md`, `2026-03-launch-week.md`. The patterns go in the entry file's "Names for new files" table, so an agent asked for "the v2" or "March's post" opens the file by its name instead of searching for it.
- Templates are blank, named after what they produce, and kept together: `_templates/pilot-brief.md`.

## Catalog and shelf rules

- **Catalogs hold no content.** A routing file points to everything and contains almost nothing. If one keeps growing, content is creeping in: move that content onto a shelf.
- **Each fact lives in one place, and other places link to it.** Copies are how a structure rots.
- **Generated indexes are never edited by hand.** An index a script builds from frontmatter (`_tools/index.py`) is correct right after it is rebuilt, and `--check` says when it no longer is. An index kept by hand drifts every time.
- **The structure explains itself.** Any explanation belongs in the folder's own `CONTEXT.md`, rather than a separate wiki or one person's memory. A newcomer reading the `CONTEXT.md` files in order should come away understanding the pipeline, without running anything.
- **Keep the blank method apart from any filled-in copy.** The reusable template of a structure and a deployment full of real data are different things. Once a structure has proved itself, pull out the blank version before it gets tangled with the data.
- **Meetings produce files.** Any workshop, interview or planning meeting should leave behind files the structure can store; if all it leaves is slides, nothing went in.

## Small steps

A step's whole load (the entry file, its contract, references and inputs) should come to less than about 8,000 tokens, which keeps every load small enough to inspect. A single prompt that tries to cover a whole pipeline usually runs to 30,000–50,000 tokens, most of them irrelevant to the step at hand. A foldercraft workspace avoids loading those tokens at all rather than compressing them afterwards. If a step's load grows, split the stage, trim its Inputs list, or push the detail down into an L3 file that the contract links to rather than copies.
