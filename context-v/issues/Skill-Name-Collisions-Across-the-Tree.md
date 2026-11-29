---
site_uuid: df3ff40e-32a5-4bbb-8696-aa06b7904a32
hex_code: fl1hw7
type: Issues
title: "Skill Name Collisions Across the Tree"
lede: "Three skills share the Decile Hub name, four share the design-system name, and two share Twenty. Most aren't duplicates; they're different skills with names too close to tell apart, and renames fix them."
summary: >-
  Found while inventorying every skill for the skill-packs exploration
  (2026-11-27). Lists each group of skills whose names collide or nearly
  collide, what each one actually does, which copy the harness loads today,
  and a proposed rename. Most are distinct skills that need distinct names;
  two are stale copies to delete. Renames follow the rules in CLAUDE.md: the
  directory name must match frontmatter `name:`, and a rename leaves a stale
  symlink in ~/.claude/skills to remove.
status: Open
publish: true
date_created: 2026-11-28
date_modified: 2026-11-29
date_authored_initial_draft: 2026-11-28
date_authored_current_draft: 2026-11-28
authors:
  - Michael Staton
augmented_with:
  - Claude Code on Claude Opus 5.5
at_semantic_version: 0.0.0.2
tags:
  - Issue
  - Agent-Skills
  - Naming
  - Skill-Packs
---

# Skill Name Collisions Across the Tree

From the inventory in [[Organize-Our-Skills-into-Skill-Packs]]. An agent picks
a skill by its name and description, so two skills with near-identical names
either load the wrong one or load both. A visitor to the catalog can't tell
them apart either.

"Loaded" below means the skill has a link in `~/.claude/skills/` on the
operator's Mac (checked 2026-11-28), so it is offered in **every** session, in
every project.

## 1. Decile Hub: three skills, three spellings

| Skill | Lives in | What it is | Loaded |
|---|---|---|---|
| `decile-hub-connector` | `lossless-agent-skills/` | The API contract: how code talks to the Decile Hub REST API (people, orgs, pipeline prospects, deal shares, memos) | Yes |
| `decile-hub-interface` | `ai-labs/augment-it/context-v/agent-skills/` | The operator workflow on top of the connector: importing batches of real records into a client's Decile | Yes |
| `decilehub-interface` | `self-host-stack/context-v/agent-skills/` | Operating a firm's Decile Hub through Decile's own MCP connector (158 tools) from Claude Desktop, claude.ai, or Teams | Yes |

Three different layers, named so that two differ by one hyphen. Proposed:

| From | To |
|---|---|
| `decile-hub-connector` | `decile-hub-api` |
| `decile-hub-interface` | `decile-hub-import-workflow` |
| `decilehub-interface` | `decile-hub-mcp` |

All three keep the `decile-hub-` prefix so they sort together, and each
description should name the other two and say when to use which. All three
belong in `vc-skill-pack`.

## 2. Design systems: four skills, one word

| Skill | Lives in | What it is | Loaded |
|---|---|---|---|
| `maintain-design-md` | `skill-packs/astro-knots/` | Authoring and maintaining a project's `DESIGN.md` (Google Stitch spec) | Yes |
| `maintain-design-system-page` | `lossless-agent-skills/` | Building the `/design-system` and `/brand-kit` pages on an Astro Knots site | Yes |
| `maintain-design-system` | `ai-labs/mcps/event-hog-mcp/kit/skills/` | Keeping a *company's* `DESIGN.md` where an event team's agents can read it, drafted from the company site if missing | Served by event-hog's MCP, not linked |
| `design-system` | `fantasy-gm/context-v/agent-skills/` | FantasyGM's own UI rules (a collaborator's repo) | Was, by mistake. Fixed 2026-11-29 |

Plus the `maintain-design-systems` candidate in `CANDIDATES.md`.

- **`design-system` is fixed, with no rename.** FantasyGM is a collaborator's
  project: it pulls in our astro-knots skills, and its own skills are its own.
  The leak was ours. `sync-skills-symlinks.sh` scanned the whole tree and
  linked FantasyGM's skill globally, so it could fire in any project. The
  script now skips repos listed in `COLLABORATOR_REPOS` (2026-11-29), and the
  global link is removed. The name stays FantasyGM's to choose.
- **`maintain-design-system` (event-hog) overlaps `maintain-design-md`.** Both
  maintain a Stitch-spec `DESIGN.md`; event-hog's adds drafting from a website.
  Either rename it `draft-company-design-md`, or fold its drafting steps into
  `maintain-design-md` and have event-hog's MCP serve that one (generated,
  per "One source, many spots").
- **`maintain-design-system-page`** is fine as named once the other two move.
- **`maintain-design-systems`** (candidate): close it, or fold its scope into
  `maintain-design-system-page` when it's written. A fifth near-identical name
  would bring the problem back.

## 3. Twenty CRM: same name, different instances

| Skill | Lives in | What it is | Loaded |
|---|---|---|---|
| `lossless-crm-interface-guidelines` | `lossless-agent-skills/` | Conventions for the operator's three Twenty instances via MCP (512 lines, updated 2026-11-23) | Yes |
| `twenty-interface` | `self-host-stack/client-stacks/palmer-ai/…` | Palmer AI's Twenty over REST: auth, OpenAPI schema, base URL | Yes |
| `twenty-interface` | `self-host-stack/client-stacks/reach-edu/…` | The same for Reach Edu. The files differ | **Never**: the name is taken by the Palmer AI copy |
| `lossless-crm-interface-guidlines` (misspelled directory) | `self-host-stack/client-stacks/lossless/agent-skills/` | An older copy of the first row (366 lines) | No: directory and `name:` don't match |

- **The two `twenty-interface` skills** are one skill with two configs. Merge
  into one `twenty-rest-api` skill in `lossless-agent-skills`, with the
  instance particulars in `config/private.json` (the pattern
  `lossless-crm-interface-guidelines` already uses). Until then, rename them
  `palmer-ai-twenty-rest-api` and `reach-edu-twenty-rest-api`.
- **The misspelled copy** is stale. Delete it and leave a one-line README
  pointing at the canonical skill.
- **`lossless-crm-interface-guidelines`** keeps its name; its description
  should name `twenty-rest-api` for REST work.

## Doing a rename

For each skill:

1. Rename the directory and the frontmatter `name:` together (they must
   match, or the skill loads without its description).
2. Search the tree for the old name (`grep -rn '<old-name>'`) and update
   references in other skills, `README.md`, `CANDIDATES.md`, splash pages,
   and MCP `sync-skills` lists.
3. Run `sync-skills-symlinks.sh`, then remove the stale link it leaves:
   `find ~/.claude/skills -maxdepth 1 -xtype l`.
4. Commit in the repo that owns the skill, then bump pointers up the tree.

## Done when

- [ ] Decile Hub: three distinct names, each description points at the others
- [x] `design-system` no longer loads outside FantasyGM (sync script skips collaborator repos)
- [ ] event-hog's `maintain-design-system` renamed or folded into `maintain-design-md`
- [ ] `maintain-design-systems` candidate closed or merged
- [ ] One `twenty-rest-api` skill with per-instance config, or two prefixed names
- [ ] `lossless-crm-interface-guidlines` copy deleted
- [ ] No broken links in `~/.claude/skills`
