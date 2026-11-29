# foldercraft

An agent skill that organises a folder so an AI agent can find what it needs from a small map, instead of searching the whole folder every session.

## Why

An agent has no memory of your folder. Each session it lists files, greps, and opens things to work out where everything lives and which version is current. That reading is paid for in tokens, and it is where agents pick up stale or duplicate files.

foldercraft gives the folder a shape an agent can follow:

- **A short entry file** (`AGENTS.md`, under about 60 lines) that says where everything lives and where to go for each task.
- **A contract in each working folder** (`CONTEXT.md`): what it reads, what it does, what it writes, and how the result is checked.
- **One home per fact.** Duplicates are merged, and stale files move to `_archive/` so they stop turning up in searches.
- **Status on disk.** What exists is the state, so an agent can report progress without being told.

The aim is that an agent reads the map and the two or three files a task needs, not the tree.

## What testing shows so far

One test, on a 52-file shared folder (about 12,000 words) seeded with stale duplicates and conflicting facts. The folder was restructured once with foldercraft and once with the original skill. A small model (Claude Haiku) then answered six lookup questions cold, twice per folder.

| | Untouched | Restructured by original | Restructured by foldercraft |
|---|---|---|---|
| Correct answers | 6/6, 6/6 | 6/6, 6/6 | 6/6, 6/6 |
| Files opened | 12, 17 | 14, 10 | 12, 16 |
| Stale files opened | 2, 3 | 0, 0 | 0, 0 |
| Content read (approx. tokens) | 5,000, 6,500 | 7,300, 6,000 | 5,300, 5,300 |
| Total tokens for the session | 142k, 144k | 145k, 144k | 143k, 143k |

What this does and does not show:

- **No token saving at this size.** With about 50 reasonably named files, a file listing is already a good enough index. Content read from the folder was around 4% of each session's tokens; the rest was fixed session overhead.
- **Stale files stopped being opened.** In the untouched folder every run opened outdated versions; in both restructured folders none did. The answers were still correct either way here.
- **Restructuring has a one-time cost**: about 170,000 to 180,000 tokens on Claude Sonnet for this folder.
- **Nothing was lost.** Every original file survived byte for byte, apart from two whose internal paths were updated.
- **foldercraft and the original are not distinguishable on this test.** Two runs per folder is too few to separate them.

Larger folders, badly named files and multi-step work are where a map should pay off. That has not been measured yet.

## What it does

Two modes:

- **Build**: extracts the structure already present in how you describe your work (the stages, the checks, what's stable vs. per-run), picks a form, and scaffolds the smallest workspace that carries it.
- **Restructure**: audits an existing folder, classifies every file (catalog / contract / factory / product / dead), finds what points at each one, proposes a migration map for approval, then migrates and validates. Nothing is deleted; dead files go to `_archive/`.

Every workspace is built from three primitives: a **sequence** (numbered steps, each one's output the next one's input), a **shelf** (a folder of same-shaped files), and a **catalog** (a small file that points down). The forms are recipes over them: **Pipeline**, **Record library**, **Knowledge bundle**, **Context map**, and **System map**. They nest.

Every step ends at a **check** (a person, a script, or a small model) so a wrong turn is caught before the next step builds on it. Every result is validated with the **walk test**: an agent with no memory must orient, act, and report status from the files alone.

The workspaces are plain folders and markdown. Nothing in them depends on one vendor.

## Install

Keep the folder named `foldercraft`: a skill's name must match its folder.

| Agent | Put the `foldercraft/` folder in |
|---|---|
| Claude Code | `~/.claude/skills/` or `.claude/skills/` in a project |
| Claude apps | zip the folder (the folder itself is the zip root) and upload it under Customize → Skills |
| Codex | `~/.agents/skills/` (all projects) or `.agents/skills/` in a repo |
| Gemini CLI | `~/.gemini/skills/` or `~/.agents/skills/` |
| Cursor, GitHub Copilot and other Agent Skills clients | that client's skills folder |
| Any other agent or model | give it the folder and say "use this skill" |

Then ask your agent to "ICM this", "structure this for agents", or "build me a workspace for X".

## What's inside

- `SKILL.md`: the method. Load it first; it routes to the rest.
- `references/`: the detail, read only when a step needs it.
- `assets/templates/`: blank starters a workspace copies.
- `scripts/`: optional standard-library Python 3 that a workspace copies into `_tools/`. They check that links and input paths resolve, draw a workspace as one interactive graph, and generate indexes. An agent without a shell can skip them.

## Credit

The method is ICM, the Interpretable Context Methodology: [Folder Structure as Agent Architecture](https://arxiv.org/abs/2603.16021) (Van Clief & McDermott).

This skill is a derivative of [RinDig/icm-architect](https://github.com/RinDig/icm-architect) by Jake Van Clief, used under the MIT license (see `LICENSE`). Changes from the original:

- Renamed to `foldercraft`.
- Video and script-production examples replaced with neutral ones.
- The transcripts-to-lectures variant of the Knowledge bundle is removed, with its quote checker and six templates.
- Name-drops, slogans and a third-party tool tip are removed.
- Four instruction gaps found in testing are closed: where finished runs go (`runs/<run-id>/`), where a workspace's own scripts live (`_tools/`), dropping entry-template rows for folders a workspace lacks, and who runs a script check.

MIT licensed, like the original.
