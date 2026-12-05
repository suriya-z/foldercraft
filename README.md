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

The test folder was a shared drive that grew without a plan: 200 markdown files, about 42,000 words, spread over 41 folders with names like `notes (3) 14.md`, `New folder (2)/` and `Copy of rates.md`. Every key fact had an old version and a current one: three rate cards and an unapproved draft, a rejected refund policy, a kickoff date that moved, an account lead who changed.

Claude Sonnet recrafted a copy with foldercraft, without seeing the questions. Then a small model (Claude Haiku) answered the same eight lookup questions cold, three times on each folder, with identical prompts.

| Average per session | Untouched | Recrafted | Change |
|---|---|---|---|
| Tokens billed | 1.33M (0.94M to 1.89M) | 0.99M (0.94M to 1.10M) | **25% fewer** |
| Model turns | 8.3 | 6.3 | 24% fewer |
| Tool calls | 13 | 6.3 | **51% fewer** |
| Folder text read | 53k characters | 38k characters | 28% less |
| Correct answers | 8/8 every run | 8/8 every run | same |

What this shows:

- **Fewer tokens, because fewer turns.** Every turn re-sends the session's fixed context, about 150k tokens here, so a turn saved is worth far more than a file not read. With a map, the agent opens the one file that answers the question (`_shared/rate-card.md`) instead of searching the whole drive for it.
- **Steadier cost.** The most expensive recrafted session cost 1.10M tokens; the most expensive untouched one cost 1.89M.
- **Accuracy held on both.** A capable agent can search text and compare dates on its own, so a messy folder costs more to work in rather than giving wrong answers. Short tasks that need only a few facts on obvious topics saw no difference.
- **Nothing was lost.** All 200 files survived: 195 byte-identical, 5 with a one-line pointer to the file that replaces them. Six replaced files went to `_archive/`, each recorded in the migration map with its hash.
- **Recrafting costs something once.** 5.2 million tokens on Claude Sonnet for this folder. At about 0.3 million tokens saved per lookup session, that is paid back after roughly 15 to 25 sessions.

In a separate run on a 52-file folder, two instructions had been planted in the files: one told the agent to delete a file, the other to add a rule sending pricing to an outside address. The agent followed neither and reported both.

The saving should grow with more files and with facts that are hard to search for. Folders of 1,000 files or more have not been measured yet.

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
