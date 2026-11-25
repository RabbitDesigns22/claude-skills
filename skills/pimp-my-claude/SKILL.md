---
name: pimp-my-claude
description: >-
  Load when the user wants to clean up or tune what their Claude setup loads: "pimp my Claude",
  "which plugins do I need", "which connectors", "remove what I don't use", "too many plugins",
  "clean up my Claude", "every session loads too much". Audits account-level plugins and connectors
  (claude.ai) and local plugins, MCP servers and skills, proves with evidence which ones any session
  or job actually uses, removes only the unused ones one at a time, avoids the trap where removing a
  plugin also deletes connectors that other work still needs, and reads every change back. Never
  removes a connector something uses, never types the user's password. Not for cleaning project code,
  and not for adding new capabilities (use workspace-surface-audit) or pruning local config files only
  (use config-gc).
license: MIT
---

# Pimp my Claude

Every enabled plugin adds skills, commands and tool definitions that each session loads. Plugins
nobody uses add to every session's context and give the agent more wrong skills to pick from. The goal:
**every session loads only what some real work uses, and nothing that work needs goes missing.**

Account plugins and connectors belong to the **account**, not to one session or project: removing one
removes it everywhere. That is why this skill demands proof of use before any removal.

## 1. Real inventory, never from memory
- **Account plugins:** the `ListPlugins` tool if the session has it, and the plugins page on claude.ai
  (`https://claude.ai/plugins`), read as text.
- **Account connectors:** the connectors list in the user's claude.ai settings. Note which ones need re-auth.
- **Local plugins:** `~/.claude/settings.json` → `enabledPlugins`, and `~/.claude/plugins/installed_plugins.json`.
- **MCP servers:** `~/.claude.json`, and the project `.mcp.json` files. Note which fail to connect.
- **Skills:** the folders in `~/.claude/skills` and each project's `.claude/skills`. Plugin skills go with their plugin.

Write the list down before deciding anything.

## 2. Decide with evidence
For each plugin, connector and server, search for its name and its tool prefix (for example
`mcp__gmail` or the plugin's skill names) in:
- every `CLAUDE.md`, `AGENTS.md`, script, scheduled task and hook config in the user's projects;
- recent session transcripts, for tool calls that actually ran. Search for names only; don't copy transcript content into the report.

| Case | Action |
|---|---|
| A rule, script, job or recent tool call uses it | Keep |
| Nothing uses it and it only adds generic skills or unauthenticated connectors | Propose removal (needs the user's yes, then step 3) |
| Broken or expired connector that nothing uses | Report it; the user decides |
| Real work needs something that is missing | Propose it, with the one step the user must do (sign-in or OAuth) |

Show the user the table, with the evidence line for every row. Remove nothing until the user says yes to the exact list of removals: removing an account plugin changes account settings for every session.

## 3. Remove, one at a time
- Work in your own browser tab, never in a tab the user is using. Read pages as text, not screenshots.
- If claude.ai asks to sign in, tell the user once and wait. Never type their password.
- Remove one plugin, then check the result before the next.
- **The connector trap (field-tested).** The "Remove <plugin>" dialog lists the connectors that plugin
  uses. Those connectors can come **pre-checked for deletion** (seen when it was likely the last plugin
  using them; assume it can happen on any removal):
  in one real cleanup, removing a small-business plugin had Gmail, Calendar, Drive, Canva and Shopify
  checked. Before confirming:
  1. the dialog title names the plugin you mean;
  2. every connector checkbox is unchecked, unless the user said yes to deleting that specific connector in step 2;
  3. read the dialog again after unchecking, then confirm.
- **Local items** (after the user's yes): disable rather than delete. Set the plugin to `false` in
  `enabledPlugins`, or remove the one MCP entry. Before changing a config file, copy the exact entry into
  your report so it can be restored. Delete a skill folder only if the user asked for deletion, not just
  disabling.
- If the system refuses an action, don't work around it. Tell the user what was refused.

## 4. Read it back
- Reload the plugins page and call `ListPlugins` again. Every removed plugin is gone; every kept
  connector is still listed and connected.
- Sessions that were already open keep their old tool list until they restart. Say so.
- Report three lists: **removed**, **still active**, and **waiting on the user**.
- A removed plugin can be added again from `https://claude.ai/plugins`. A deleted connector has to be
  connected and signed into again. Say which applies.

## 5. Artifacts and extras
Don't add things because they exist. Propose a new connector, plugin or published page only when a
named, recurring job needs it, and name that job.

## Never
- Remove a connector, plugin, MCP server or skill without the user's yes on the evidence table of step 2.
- Confirm a remove dialog without reading every checkbox.
- Remove several at once.
- Type passwords, tokens or one-time codes.
- Treat a plugin as unused only because it is old: a seasonal job may need it.

## Companions
- `workspace-surface-audit` (affaan-m/ECC) recommends what to add.
- `config-gc` (affaan-m/ECC) prunes local `~/.claude` files: skills, hooks, permissions, caches.
- This skill covers the account-level plugins and connectors in between, where one wrong click
  deletes a connector for every session.
