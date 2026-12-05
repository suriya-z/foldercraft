# {Workspace name}: the pipeline

In one line: {plan, make, check, ship, in this workspace's own words}.

| Stage | Its job |
|---|---|
| `01_{name}` | {five words} |
| `02_{name}` | {five words} |
| `03_{name}` | {five words} |

Each stage's own `CONTEXT.md` gives its inputs, outputs and check.

Factory (the same every run): `_shared/{voice.md, rules.md, ...}`
Product (new each run): each stage's `output/`; when a run finishes, its outputs move to `runs/{run-id}/{stage}/`

Status is read from the files: a stage is done when its `output/` holds a real artifact and any `check.md` there says pass, and a run is finished once its outputs sit in `runs/{run-id}/`. An empty placeholder kept only so that git tracks the folder does not count.

{When two files disagree and both stay: which one wins, one line each. If none do, delete this line.}
