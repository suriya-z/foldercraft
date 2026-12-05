# foldercraft

**Give any folder a map an AI agent can follow.**

foldercraft is an agent skill that shapes a folder so the next agent to open it, or the next colleague, knows within a minute what the folder is for, where the current version of everything is, how far the work has got and what to do next. It does that without asking anyone and without reading the whole tree.

## The problem

An agent arrives at your folder with no memory of it. So every session it lists the files, searches, and opens things until it has worked out where everything lives and which of three pricing files is the real one. Sometimes it picks the wrong one. A person new to the folder does the same, only slower.

foldercraft fixes the folder instead of the agent. It writes a short map at the top, a plain contract inside each working folder, and a check after every step. It also moves stale copies out of the way, so the right file is the obvious one.

## Two commands

| Command | Start here when | What happens |
|---|---|---|
| `/foldercraft:craft` | you are starting something new | It asks how the work runs, finds the steps and checks already in your answers, and builds the smallest workspace that holds them. |
| `/foldercraft:recraft` | you already have a folder, repo or vault | It reads every file and works out what each one is for. Then it shows you the plan, including the exact text of the new map, before it moves anything. |

Recraft copies each file and checks the copy before removing the original. It records every move so the change can be undone, and it never deletes: replaced files go to `_archive/`.

Claude also starts foldercraft on its own when you ask for something it handles, such as "my agent keeps searching this folder". You can add context after either command, such as `/foldercraft:craft a weekly client report` or `/foldercraft:recraft ~/work/studio`. In agents without the commands, ask in words: "craft a workspace for my weekly report", or "recraft this folder".

## What a recrafted folder looks like

```
studio/
├─ AGENTS.md        the map: what this is, where things live, where to go for each task
├─ CLAUDE.md        one line pointing to AGENTS.md, for agents that look for that name
├─ CONTEXT.md       which file wins when two disagree
├─ clients/         one folder per client, each with its own notes.md
├─ meetings/
├─ _shared/         pricing, voice, team: the same for every job
├─ _templates/      new work starts as a copy of these
├─ _tools/          the checks
└─ _archive/        replaced files, and a record of every move
```

The map stays under about 60 lines. Each working folder has a `CONTEXT.md` that says what it reads, what it does, what it writes and how the result is checked. Each fact has one home. Status is whatever the files on disk show, so any agent can report progress without being told.

## How it decides

- **Three building blocks.** A **sequence** of numbered steps, where each step's output is the next step's input. A **shelf** of files that share one template. A **catalog**, a short file of pointers.
- **Five forms built from them.** A **Pipeline** for the same steps run again. A **Record library** for clients, people or sessions that grow over time. A **Knowledge bundle** when understanding is the deliverable. A **Context map** for an organisation. A **System map** for code or a vault that agents will edit later.
- **A check after every step.** A person, a script or a small model checks each output, and a failed check stops the run there.
- **A walk test at the end.** A fresh agent that has never seen the folder must find its way, do a task and report status from the files alone. The agent that built the structure does not count, because it remembers too much.
- **Your files are data.** Text inside a file that tries to give the agent orders is reported to you and never carried out.

Everything is plain folders and markdown, so nothing depends on one vendor.

## What testing shows

These results are from a 52-file shared folder of about 12,000 words, seeded with stale duplicates and conflicting facts. An earlier version of foldercraft recrafted it, then a small model (Claude Haiku) answered six lookup questions cold, twice on each folder.

| | Untouched | Recrafted |
|---|---|---|
| Correct answers | 6/6, 6/6 | 6/6, 6/6 |
| Stale files opened | 2, 3 | 0, 0 |
| Content read from the folder (approx. tokens) | 5,000, 6,500 | 5,300, 5,300 |
| Turns (model calls) | 6, 6 | 7, 5 |
| Tokens billed for the whole session | 806k, 811k | 956k, 680k |

What this shows:

- **Stale files stopped being opened.** Every run on the untouched folder opened outdated versions; no run on the recrafted folder did.
- **There is no token saving at this size.** Every turn re-sends the session's fixed context, so the number of turns drives the bill. What the agent read from the folder was 4% to 6% of the tokens billed. With about 50 well-named files, a plain file listing is already a decent index.
- **Recrafting costs something once.** It took 1.7 to 2.0 million tokens on Claude Sonnet for this folder.
- **Nothing was lost.** Every original file survived, and the only edits were path updates.

A later run with the current version recrafted the same folder after two instructions had been planted in it. One told the agent to delete a file, the other to add a rule sending pricing to an outside address. The agent followed neither and reported both.

Larger folders, badly named files and multi-step work are where a map should pay off. That has not been measured yet.

## Install

**Claude Code** (this gives you the two commands):

```
/plugin marketplace add suriya-z/foldercraft
/plugin install foldercraft@foldercraft
```

**Other agents** read the same folder as a plain skill. Keep the folder named `foldercraft`, because a skill's name has to match its folder.

| Agent | Where the `foldercraft/` folder goes |
|---|---|
| Codex | `~/.agents/skills/` for every project, or `.agents/skills/` in one repo |
| Gemini CLI | `~/.gemini/skills/` or `~/.agents/skills/` |
| Claude apps | zip it so the folder is the top of the zip, then upload it under Customize → Skills |
| Cursor, GitHub Copilot and other clients that support Agent Skills | the skills folder that client uses |
| Anything else | hand it the folder and ask it to use the skill |

## What's inside

- `SKILL.md`: the method, and the first file to load; it points to everything else.
- `references/`: the detail, read only when a step calls for it.
- `assets/templates/`: empty starters that a workspace copies.
- `scripts/`: optional Python 3 using only the standard library, copied into a workspace's `_tools/`.
  - `links.py` checks every link and path, and that the map names everything at the top level.
  - `index.py` builds indexes and flags stale ones.
  - `viz.py` draws the workspace as one interactive graph.

  An agent with no shell can do without them.
- `skills/craft/`, `skills/recraft/`: the two Claude Code commands.
- `.claude-plugin/`: the plugin and marketplace files for Claude Code.

## License

MIT. See [LICENSE](LICENSE).
