# {NN}_{stage-name} - {its job in five words}

One job: {the single thing this stage does}.

## Inputs
- Working (this run): `../{prev-stage-folder}/output/{file}` (use the previous folder's real name; renumbering the pipeline means changing this path)
- Reference (every run): `../../_shared/{rules-file}.md`
- Reference (every run): `references/{stage-specific-guide}.md`
- Example (optional): `examples/` (one real input and one good output from a run worth repeating)

Do NOT load: {what an eager agent would pull in by mistake: other stages' references, earlier runs, all of `_shared/`}.

Skills and tools: {each skill or MCP server this step uses, with the moment it comes in, such as "the pdf skill, to read the source files"; or "none". Leave out anything this step does not use.}

## Process
1. If an input is missing or empty, stop and name it.
2. {The transformation, within the reference constraints. A step that is code gives its command, run from the workspace root: Run `python -I _tools/{script}.py {args}`.}
3. {Limits worth repeating here: length, count, format.}

## Outputs
- `{artifact}.md` -> `output/`

{For a shelf of notes rather than a stage: which notes this folder holds and the sections each must have, from `_meta/schema.md`.}

## Check
{Who or what checks, as one concrete action: a person reads it aloud / `_tools/{script}.py` confirms the totals / a small model answers {question}. A script or model check writes `check.md` next to the output, first line `pass` or `fail: <why>`. Corrections are made in the output itself; the next stage reads it as it is left.}
