---
type: process   # a scored process node in a Context map (a System map's verb card is process.md)
team: {team-slug}
owner: {name}
ai-level: L0   # L0 manual · L1 copy-paste · L2 structured · L3 integrated
frequency: {daily|weekly|monthly|ad-hoc}
value: 3       # 1–5: worth to the business
pain: 3        # 1–5: burden on the people doing it
consumes: ["../data/data-{input-asset}.md"]    # write [[wikilinks]] only if the schema declares an Obsidian vault
produces: ["../data/data-{output-asset}.md"]
governance: internal   # internal · sensitive · external
---

# {Process name}

## Input → Movement → Output
{What arrives, what the team does with it, what leaves. Three sentences.}

## Today
{How it really runs now, at the ai-level set above.}

## What works and what does not
{In the words of the people who run it.}

## If we structure this
{What the AI-assisted version would be. Leave it as a stub until it is real.}

## What a person keeps checking
{The judgement that stays with a person, however automated this becomes.}
