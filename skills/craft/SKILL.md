---
name: craft
description: Start foldercraft in Craft mode, which designs a new agent-ready workspace from a description of the work. Run it as /foldercraft:craft, optionally followed by what the workspace is for.
argument-hint: "[what the workspace is for]"
disable-model-invocation: true
---

# Craft a new workspace

Read the foldercraft skill first: `${CLAUDE_PLUGIN_ROOT}/SKILL.md`, at the root of this plugin. Follow its **Craft mode** from step 1, and load the reference files it points to when it says to.

What the person has said about the work so far: $ARGUMENTS

If that is empty, open with the questions in Craft step 1.
