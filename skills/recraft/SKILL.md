---
name: recraft
description: Start foldercraft in Recraft mode, which reorganises an existing folder, repo or vault so an agent can find things from a small map. Run it as /foldercraft:recraft, optionally followed by the folder's path.
argument-hint: "[folder to recraft]"
disable-model-invocation: true
---

# Recraft an existing folder

Read the foldercraft skill first: `${CLAUDE_PLUGIN_ROOT}/SKILL.md`, at the root of this plugin. Follow its **Recraft mode** from step 1, and load the reference files it points to when it says to.

The folder to recraft: $ARGUMENTS

If no folder was given, use the current working folder, and name it back to the person before step 1. Step 1 only reads; nothing moves before the approval in step 5.
