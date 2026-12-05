# The five forms

Every form is a way of combining the three building blocks in SKILL.md: sequence, shelf and catalog. Forms differ in what repeats and in what the structure is built to make easy. The table for choosing one is in SKILL.md, Craft mode step 2.

Contents: 1 Pipeline · 2 Record library · 3 Knowledge bundle · 4 Context map · 5 System map

## 1. Pipeline: the same steps, run again

The shape the method was first described with. A fixed sequence runs daily or weekly on new input, each stage ends in a check, and a deliverable comes out at the end.

```
workspace/
├─ AGENTS.md               what this is, and the routing table
├─ CONTEXT.md              the whole pipeline on one screen
├─ stages/
│  ├─ 01_research/   {CONTEXT.md, references/, output/}
│  ├─ 02_draft/      {CONTEXT.md, references/, output/}
│  └─ 03_publish/    {CONTEXT.md, references/, output/}
├─ runs/                   past runs, one folder per run
├─ _shared/                the factory: voice.md, design-system.md
├─ _tools/                 scripts the stages run
└─ setup/questionnaire.md  sets the factory up once
```

**What makes it a pipeline:**

- A stage hands over through its `output/` folder, which is the next stage's input. Between the two, the file is read by a person or by whatever check the stage names; the next stage takes whatever it then finds.
- Each contract's Inputs list says what to load and what not to load.
- Status comes from looking in `stages/*/output/`: which files exist, and what any `check.md` says. A run whose outputs sit in `runs/<run-id>/` is finished.
- One run at a time: a stage's `output/` holds only the current run. Once the last check passes, move each stage's `output/` to `runs/<run-id>/<stage>/`, where the run id is a date or the unit's own id (`runs/2026-11-30/`, `runs/issue-41/`). One folder per stage means one stage's `check.md` never overwrites another's, and an old run is never mistaken for the input of the current one. If runs have to overlap, put the run id in every output file name instead.
- Put stage boundaries where the person naturally stops to look. The key move is to turn the judgement call (an outline, a plan) into a file someone can edit, ahead of the costly work that builds on it: a correction costs least at the first check.
- An Umbrella is several pipelines sharing one brand or voice. Each keeps its own entry file, and they share only the factory, kept at the root. The top-level entry file sends each task to its pipeline ("a weekly newsletter: 03; a client proposal: 05") and holds nothing else.

**Where people edit:** heavily at the first stage, where direction is set; lightly in the middle, where the first and last stages hem the work in; heavily again at the end, where the output is brought back into line with earlier decisions. Make the first and last outputs especially easy to edit.

**How it goes wrong:** a stage doing two jobs (split it); a contract that repeats its reference material (point to it); a pipeline built before the work has actually repeated (wait); an Umbrella where each pipeline keeps its own copy of the shared reference (link to the one at the root).

## 2. Record library: one folder per thing you keep track of

There is no finishing line. Records (people, clients, sessions, deals) are created, grow and get looked up, so the structure is built for finding them and for keeping them the same shape.

```
workspace/
├─ AGENTS.md               what this is, and the routing
├─ CONTEXT.md              what a record looks like and how its status moves
├─ _shared/                the factory: the method, rules, shared knowledge
├─ _templates/
│  └─ record-template/     every record begins as a copy of this
├─ _tools/index.py
└─ records/
   ├─ _index.md            generated: one line per record, with its status
   ├─ acme-corp/           every record has the same inside shape
   └─ jane-doe/
```

**What makes it a library:**

- **New records are copies.** The template defines the shape.
- Each record states where it stands in a single line, `status:` in its `CONTEXT.md` frontmatter, and the possible values form a short lifecycle (`briefed → active → archived`). `records/_index.md` is built from them with `python -I _tools/index.py records`.
- File names double as ids, for example `ht10-second-brain`: a type, a counter and a slug.
- A record can hold a form of its own: a person's record may be a small layered knowledge bundle, a session's record a short pipeline. The library stays searchable because every record has the same shape.

**How it goes wrong:** records drifting away from the template (bring them back to the template's shape without losing what they hold); status kept anywhere other than in the record; records left half-made with a single file (finish them or archive them).

## 3. Knowledge bundle: the knowledge is the product

What gets delivered is a body of knowledge someone can navigate: a second brain, a wiki for a domain, a model of someone or of a topic, or the raw ideas a later piece of work will draw on. A pipeline often fills it from sources, which puts the factory and the product in two separate top-level trees.

```
workspace/
├─ AGENTS.md
├─ corpus/                 sources as received; one with no note in the bundle is unprocessed
├─ extraction/             the factory: a Pipeline whose output is the bundle
└─ bundle/                 the product:
   ├─ index.md             what the bundle holds, layer by layer
   ├─ voice/  (layer A)    always loaded
   ├─ dispositions/ (B)    loaded for the task at hand
   └─ evidence/ (C)        loaded last, by access tier
```

**What makes it a bundle:**

- Each note has typed YAML frontmatter (`type:`, `layer:`, `access_tier:`, `strength:`). The fields make the notes queryable; the links make them a graph.
- Notes link to each other by relative path, and readers move by following links rather than walking folders. Notes that are planned and still unwritten exist as stubs (frontmatter only, `status: stub`), so anything linking to them resolves from the first day.
- Reading goes by layer: the always-load layer first, notes for the task next, evidence only when it is needed. Never load the whole bundle.
- `access_tier` controls what is allowed off the machine: general patterns learned from private material can go; verbatim quotes from it cannot.
- Rebuilding the bundle is a run of the factory, and every change is appended to a log.

**How it goes wrong:** treating the bundle like a search engine when it is meant as a model (its job is to show how someone or something reasons, not to locate files); frontmatter fields nobody ever queries (drop them); extraction runs whose product someone then edits by hand (fix the factory instead).

## 4. Context map: a company drawn as a graph

Here you are describing a company or a team: who does what, which data goes where, what is ready to automate. It is built from nodes, labels and links rather than stages.

```
workspace/
├─ AGENTS.md               the entry file
├─ CONTEXT.md              how to move around the map
├─ _meta/                  the rules: schema.md, maturity-levels.md, ritual docs
├─ teams/
│  └─ marketing/
│     ├─ Marketing.md      the team's card: In / Movement / Out / Edges
│     ├─ governance.md
│     ├─ jobs/             outcome nodes
│     ├─ processes/        workflow nodes, where most of the detail is
│     └─ data/             data-<thing>.md asset nodes
├─ patterns/               patterns across teams, written only from what teams show
└─ dashboards/             00-tracker.md … live queries over frontmatter (Obsidian Dataview, if the map is a vault)
```

**What makes it a map:**

- The node types form a closed set (team, job, process, data-asset, governance, pattern), listed once in `_meta/schema.md` (start from `context-map-schema.md`). Every node states its `type:` in frontmatter.
- Process nodes (`context-map-node.md`) hold the scores: owner, ai-level (L0 manual up to L3 integrated), frequency, value 1–5, pain 1–5, and `consumes:` / `produces:` as paths to data assets. Those links are the organisation's graph with no further work (`python -I _tools/links.py --graph graph.jsonl`, then `python -I _tools/viz.py graph.jsonl`). High value together with high pain marks a pilot candidate.
- `_tools/index.py` builds each folder's `_index.md`, so agents go straight there instead of browsing.
- **The workshop produces the data.** Build the map live with the team, and end every session with clean node files, not slides.
- For every team, work through the same order: list what exists, agree on one authoritative copy of each thing, give it a structure, catalogue it, file it according to how sensitive it is, and only then hook up the agent. The agent drafts and proposes; the person remains the check that approves.
- A pattern needs three independent sightings. One team complaining is a grievance; three teams arriving at the same workflow with the same pain is structure.

**How it goes wrong:** a schema that requires names the files no longer use (reconcile at once); real data mixed into the reusable method (separate out an empty starter kit early); more and more node types that nobody ever searches by.

## 5. System map: a tree that will be edited

Here the subject is something people will edit: source code, a markdown vault or both together. Every thing in it gets an object card, every action a process card, and `effects/` indexes them, so a future agent can tell what something is and what changes along with it without reading the whole tree. The audit pipeline, the card sections and this form's walk test are in [system-map.md](system-map.md).
