# {Workspace name}

{One sentence: what this workspace does and what comes out of it.} The full flow: [CONTEXT.md](CONTEXT.md).

## Where things live

| Folder | Contents |
|---|---|
| `stages/` | the pipeline, in the order it runs |
| `runs/` | past runs, one folder per run |
| `_shared/` | the factory: rules and reference that stay the same every run |
| `_templates/` | blank starters; new work begins as a copy |
| `_tools/` | scripts the stages run; `links.py` checks every link and input path |
| `setup/` | one-time setup of the factory |

## Names for new files

| What | Pattern | Example |
|---|---|---|
| {a kind of output} | `{topic}-{state}.md`, state is draft, v2, v3 or final | `api-auth-guide-draft.md` |
| {a dated item} | `{yyyy-mm}-{topic}.md` | `2026-03-launch-week.md` |

Name every new file by these patterns, so a request such as "the v2 of the auth guide" leads straight to its file without a search.

## What to do next

| When | Go to | Stop at |
|---|---|---|
| a new run starts | [01_{name}](stages/01_{name}/CONTEXT.md) | that stage's check |
| {previous stage} has passed its check | the next numbered stage | that stage's check |
| the last stage has passed its check | move each stage's `output/` to `runs/{run-id}/{stage}/` | every `output/` is empty |
| someone asks for status | look in `stages/*/output/`, any `check.md`, and `runs/` for finished runs | report what is there |
| a new user needs setting up | [questionnaire](setup/questionnaire.md) | answers saved in `_shared/` |

## The rule

A stage does not start until the stage before it has passed its check.

## Keeping this file accurate

Whenever you add, move or rename a file or folder, update the tables above in the same change and run `python -I _tools/links.py`. {If a folder has a generated `_index.md`, run `python -I _tools/index.py --check` as well.}
