# System map: audit a tree so later agents can change it safely

Use this form when what you are dealing with is **a folder that is going to be edited**: source code, a markdown vault or both together. What you produce is neither a run nor an org chart but a graph a newcomer can walk: the things the tree contains, the ways they flow, and which others move when one is changed.

The defaults and the other forms are not repeated here; see `SKILL.md` and `forms.md`.

## When to use it

Someone has to change a tree too large to hold in mind: "map this repo", "audit this folder", "what would a change hit", "make this safe for the next agent to edit". The tree can be code, markdown or both.

Pick another form when they want a production line that repeats (Pipeline), a picture of a company or team (Context map) or a model of someone's thinking (Knowledge bundle).

If the tree is small enough that a single `CONTEXT.md` with an index already says what each thing is and what moves with it, stop there. A dozen files do not need `objects/`, `processes/` and `effects/`.

## What you are building

A record library of the things in the tree, a short shelf of its actions and an index of what each change affects. The tree itself stays authoritative: the map points into it and never becomes a rival specification.

| Universe | Meaning |
|---|---|
| **live** | Current. Build against these and cite them. |
| **leftover** | Still there, but no longer on the main path. Touch them only when that path is part of the job. |
| **ghost** | Named or filed but never wired up: stubs, unused types, documentation for functions that do not exist. Never build against these. |

Product names and file or type names often differ. List both, once, in the catalog ("Chat = `Incubator`").

## Where it goes

Propose a location before writing anything. Best is a `map/` folder beside whatever orientation the tree already has (`developer-docs/`, `docs/`, the vault root), so the tree's own entry file (`AGENTS.md`, `CLAUDE.md` or whichever file it has) needs only one extra routing row. Never put the map inside `src/`, and never spread cards through the tree being mapped. The map's own entry file is `map/AGENTS.md`.

## Target tree, kept to what the work needs

```
map/
├─ AGENTS.md              L0 catalog
├─ CONTEXT.md             how to walk the map, the universes, clashing names
├─ _meta/schema.md        the closed set of node types
├─ _templates/            object.md, process.md
├─ _tools/                index.py, links.py
├─ objects/
│  ├─ CONTEXT.md
│  └─ <cluster>/          cards, and a generated _index.md (one line per card, with its status)
├─ processes/             only once the nouns exist, and only movements that really happen
└─ effects/CONTEXT.md     which cards to open before changing something
```

Do not create `processes/` or `effects/` while they would be empty. Three noun clusters that have been checked are worth more than seven planned shelves.

## Audit pipeline, one checked slice at a time

This pipeline takes the place of Craft mode steps 1 and 3 to 5, and it never moves any of the tree's files. Pause at the end of every slice: a person, or a fresh agent walking it, looks at the result before work on the next slice starts.

### 0. Inventory; no cards yet

List the tree and give each area one of the five Recraft roles: catalog, contract, factory, product, dead. Work out the nouns (types, long-lived files, kinds of note) and the verbs (movements that recur), and mark each one's universe. Show the owner the proposed map tree and the list of clusters, and get approval.

### 1. Catalog

Write `AGENTS.md`, `CONTEXT.md`, the schema, the templates and an empty card (frontmatter only, `status: stub`) for each thing you will fill in later. Run `python -I _tools/index.py objects/<cluster>` for each cluster. Add one routing row to the tree's existing entry file. Walk it: asking where to learn about X should get an answer within two hops.

### 2. Things (objects)

Each type gets a card, copied from `_templates/object.md`. Group cards the way someone editing would look for them, not the way the folders happen to be laid out.

**Source of truth**

- In code: the type, table or module. Cite it as `path:line`. Where a comment contradicts the code, trust the code and note the contradiction on the card.
- In markdown or a mix: whichever file holds the fact; cite its path. Where two notes conflict, pick one as the home and link the other to it.

A card may say `status: verified` only if it carries a date, a branch or commit (or a vault revision) and citations. `stale` is an acceptable status; a confident date that is wrong is not. Rebuild the cluster's `_index.md` after each batch.

Under **If you change this**, list direct effects only, split into **Hits** and **Does not hit**; the second names the neighbouring thing people would wrongly expect to be affected.

Before calling the slice finished, check the claims everything else depends on against the source once more. Keep audit reports out of the cards.

### 3. Actions (processes)

Only flows that actually happen or that people actually follow. For code these are typically sign-in, publish or push, load, run, and export or promote; for a vault, ingest, revise and publish.

Each process card shows Input → Movement → Output, cites a source for every numbered step, links `consumes` and `produces` to object cards, and lists Hits / Does not hit.

### 4. Change-impact index

`effects/CONTEXT.md` is a lookup: for a change to X, the cards to open first. It summarises nothing the cards already say, and if it ever contradicts a card, the card is what gets fixed.

Then walk in the other direction. The index answers "what inside the tree moves if I change X", not "what outside the tree depends on it". Ask the owner what outside the tree reaches into it by absolute path (configuration files, issue trackers, agents, scheduled jobs), and note each one on the card it touches. These break without warning: nothing inside the tree refers to them, so no card mentions them until someone goes looking.

### 5. Re-verify

Once the first fill is done, check the claims everything depends on again, Hits / Does not hit above all. A wrong chain of effects costs more than a missing card.

## Object card sections

1. A single sentence naming it as the product does and as the code or file does, where those differ
2. Why this shape: the reason it has to be this way, not a list of its fields
3. Shape: its keys, constraints or owning files, each with a citation
4. Connected to: owns / owned-by / joins / looks-like-but-is-not
5. If you change this: Hits / Does not hit
6. Surfaces: what reads or writes it (apps, agents, people, nothing)
7. See: the source file, plus one as-built page at most

## Walk test for this form

Done by a fresh agent that knows nothing of the tree:

1. Can the map be reached in one hop from the tree's entry file?
2. Does `map/AGENTS.md` alone explain the names that clash, with no card opened?
3. In one object card, does it find a citation to source, the reason for the shape and the first-order effects?
4. From `effects/CONTEXT.md`, can it say what a given change affects and what it does not?
5. Does one `See` link lead to source rather than to another essay?
6. Do the entry file, one hub and one card together stay under about 8,000 tokens?

If a question fails, rearrange or divide files; a guide on how to read the map is not the answer.

## How it goes wrong

- Recording feature requests and plans as live. Mark them ghost.
- Copying what the code does into the cards. Link to the file responsible instead.
- Empty `processes/` or `effects/` folders.
- Cards marked `verified` with no citations.
- A later session reading all of `objects/` at once: the catalog exists so nobody has to.
- An `effects/` index that only looks outward from the change. Anything outside that depends on the tree is invisible from within.
