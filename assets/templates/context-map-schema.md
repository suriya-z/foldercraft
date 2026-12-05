# Schema: the rules of this workspace

The closed list of note types, the fields each one carries and how files are named. If practice and this file part ways, bring them back together the same day: a schema that no longer matches the files is how these structures decay.

## Node types

| `type:` | Where it lives | What it holds |
|---|---|---|
| team | `teams/<slug>/{Team Name}.md` | In / Movement / Out / Edges |
| process | `teams/<slug>/processes/<slug>.md` | all the scoring fields (see `context-map-node.md`) |
| job | `teams/<slug>/jobs/<slug>.md` | the outcome and who owns it |
| data-asset | `teams/<slug>/data/data-<thing>.md` | where the truth is kept, its shape, how sensitive it is |
| governance | `teams/<slug>/governance.md` | what must not be automated, and why |
| pattern | `patterns/<slug>.md` | only after three or more independent sightings |

## Fields to query on

`type`, `team`, `owner`, `ai-level` (L0–L3), `value` (1–5), `pain` (1–5), `governance` (internal / sensitive / external). `consumes:` and `produces:` link to data assets, and those links draw the map by themselves. Write them as wikilinks only if this map is an Obsidian vault, and say so here. A process whose value plus pain comes to 8 or more is a pilot candidate.

## Naming

- Slugs are kebab-case. Data assets are always named `data-<thing>.md`.
- Cards people browse may use Title Case file names, but record that choice here and keep to it everywhere.
- `_meta/` holds the rules, this file included. Generated indexes are rebuilt by a script and never edited by hand.
