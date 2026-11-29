---
type: Specs
title: "Version and Release Each Skill from One Repo"
description: "How every skill in lossless-agent-skills gets its own version, release notes, git tag, and install endpoints, while all of them stay in one repo."
lede: "One repo, a version per skill, and a tag per release: competitive-analysis/v1.3.0."
publish: false
date_created: 2026-11-28
date_modified: 2026-11-28
date_authored_initial_draft: 2026-11-28
date_authored_current_draft: 2026-11-28
date_authored_final_draft:
authors:
  - Michael Staton
augmented_with:
  - Claude Code on Claude Opus 5.5
at_semantic_version: 0.0.0.3
status: Draft
tags:
  - Spec
  - Agent-Skills
  - Releases
  - Versioning
  - Distribution
summary: >-
  Turns Option B of the "Hosting, Versioning, and Publishing Individual Agent
  Skills" exploration into a build plan. Each skill carries its version in
  frontmatter, keeps its own changelog/releases/<version>.md (the house
  release convention from changelog-conventions), and is tagged
  <skill>/vX.Y.Z.
  A release script cuts the release; CI turns each tag into a GitHub Release
  with a zip, and the splash and a marketplace.json serve each skill at a
  stable address. Unblocks installing one skill, or one pack, at a known
  version.
site_uuid: 5fa1e7fe-d663-4152-86cd-67010941210f
hex_code: o9e0b6
---

# Version and Release Each Skill from One Repo

## Why care?

`lossless-agent-skills` holds dozens of skills, and more are coming in from
the products they live in. Today none of them has a version: a person or an
agent can't say which `competitive-analysis` they have, what changed since
the last one, or install a known-good copy. Giving each skill its own GitHub
repo would fix that at the cost of 130 repos. This spec keeps every skill in
one repo and gives each one what a repo of its own would: a version, release
notes, a tag, a download, and an install command.

## Goals

- Every skill has a **version** it carries with it, in its own `SKILL.md`.
- Every skill has its **own history**: release notes in its own folder, and
  a tag per release.
- Each released version has **stable endpoints**: a tag, a GitHub Release, a
  zip, a pinned raw `SKILL.md`, an entry in the plugin marketplace and the
  splash's index.
- Cutting a release is **one command**.

## Non-goals

- A repo per skill (on GitHub or Cloudflare Artifacts). `git subtree split`
  stays available if one is ever needed.
- Dependencies between skills by version range.
- Publishing to a third-party registry (ClawHub, Tessl) in this spec. Phase 6
  leaves room for it after a trial.
- Releasing vendored skills (`archify`, `chroma-agent-skills`, `floorplan`,
  `humanizer`, `talk-normal`, `agent-reach`). They have their own upstreams.

## Constraints and assumptions

- **No build step for skills.** A skill stays a folder of Markdown. Scripts
  and CI produce releases; nothing compiles a skill.
- **The repo is public.** CI never needs a secret except the optional
  registry token in Phase 6. Skills keep their `config/private.json` pattern;
  release zips exclude `config/private.json`.
- **Never force-push, never move a tag.** A wrong release is fixed by a new
  patch release.
- **Commit headers follow `git-conventions`**, not Conventional Commits, so
  off-the-shelf tools that read `feat:`/`fix:` (release-please, Changesets)
  don't fit. Phase 2 is a short script of our own.
- **Names must settle first.** A skill's name becomes its install address and
  its tag prefix. The renames in [[Skill-Name-Collisions-Across-the-Tree]]
  land before a renamed skill's first release.
- **Skills in a pack that is its own repo** (`skill-packs/astro-knots`, the
  `astro-knots-skills-pack` repo) release from that repo with the same
  convention, until or unless the pack folds back in (open question 7 of
  [[Organize-Our-Skills-into-Skill-Packs]]).

## Design

### The version

Each `SKILL.md` carries its version under `metadata`, which the Agent Skills
spec reserves for extra key-values:

```yaml
---
name: competitive-analysis
description: ...
metadata:
  version: "1.3.0"
---
```

Semver, read for skills as:

| Bump | When |
|---|---|
| **major** | An agent following the old version would now do the wrong thing: a renamed skill it composes with, a removed step, a changed config shape |
| **minor** | New capability: a new routine, reference file, or trigger |
| **patch** | Wording, fixes, examples; nothing an agent would act on differently |

Starting versions: a skill whose `SKILL.md` says it is a draft starts at
`0.1.0`; every other skill starts at `1.0.0`.

### Follows the house release convention

`changelog-conventions` already says how releases work: one note per release
at `changelog/releases/<version>.md`, named for the version, and a tag that is
the version. Most of our repos do exactly that (lfm, the four content-farm
plugins, dididecks-player): `0.11.0.md`, tagged `v0.11.0`. Skills follow the
same rule, scoped to the skill's folder, with the skill's name in front of
the tag so tags from different skills don't clash.

### Where things live

```
competitive-analysis/
├── SKILL.md                          ← metadata.version: "1.3.0"
├── references/ …
└── changelog/
    └── releases/
        ├── 1.0.0.md
        └── 1.3.0.md
```

| Thing | Name |
|---|---|
| Release notes | `<skill>/changelog/releases/<version>.md`, e.g. `competitive-analysis/changelog/releases/1.3.0.md` |
| Git tag | `<skill>/vX.Y.Z`, e.g. `competitive-analysis/v1.3.0` (annotated) |
| GitHub Release | Tag as above; title `competitive-analysis v1.3.0 — <headline>` (the note's `title`); body is the release notes |
| Zip asset | `competitive-analysis-1.3.0.zip`, attached to that Release |

The repo-level `changelog/` keeps its dated entries as before, and the entry
for a session that cut releases links each release note.

### Release notes

Same frontmatter as the kit's release notes, with the skill named:

```yaml
---
title: "competitive-analysis v1.3.0 — <headline>"
skill: competitive-analysis
release_version: "1.3.0"
date_created: 2026-12-04
publish: true
tags: [Release, Agent-Skills]
---
```

Body: **What changed** (from the commits that touched the folder since the
previous tag), **Why it matters** for someone using the skill, and **Upgrade
notes** on a major bump.

### Endpoints

| Who | Address |
|---|---|
| Git | Tag `<skill>/vX.Y.Z`; history with `git log -- <skill>/` or GitHub's `…/commits/main/<skill>` |
| Download | `github.com/lossless-group/lossless-agent-skills/releases/download/<skill>/v<version>/<skill>-<version>.zip` |
| Pinned file | `raw.githubusercontent.com/lossless-group/lossless-agent-skills/<skill>/v<version>/<skill>/SKILL.md` |
| `npx skills` | `npx skills add lossless-group/lossless-agent-skills --skill <skill>` (latest on `main`) |
| Claude Code | `.claude-plugin/marketplace.json` at the repo root, one plugin per pack, `source: git-subdir` pointing at the pack's folder, plugin `version` raised when any skill in it releases |
| Splash | `/skills/<skill>/` (exists) shows the version, release history and a download per version; `/skills/<skill>/SKILL.md` serves the latest; `/skills/index.json` lists every skill with name, description, version, URL and sha256 digest (the Agent Skills discovery-index shape) |

### The release command

```bash
scripts/release-skill.sh <skill> <major|minor|patch> [--dry-run]
```

1. Refuses unless the tree is clean and on `main` (after `git pull`).
2. Reads `metadata.version` and computes the next version.
3. Writes `metadata.version` and a release-note stub listing commits that
   touched `<skill>/` since the skill's last tag (or all commits, for a first
   release). Opens nothing; prints the path so the person or agent fills in
   **Why it matters**.
4. After the notes are filled: commits (`release(<skill>): v1.3.0`), creates
   the annotated tag, pushes `main` and the tag, then brings `development`
   and `master` to the same commit.

`--dry-run` prints the version, note path, tag, and commit list, and
changes nothing.

### CI on a tag

A GitHub Actions workflow on `push: tags: ['*/v*']`:

1. Parses skill and version from the tag; fails if `metadata.version` in that
   commit doesn't match.
2. Zips the skill folder, excluding `config/private.json` and dotfiles.
3. Creates the GitHub Release with the release notes as its body and the zip
   attached.
4. Rebuilds the splash, which regenerates `/skills/index.json` and the
   per-skill version lists.

## Phases

### Phase 1: The convention, written down

Add a "Per-skill releases" section to `changelog-conventions` (version field,
bump rules, the `<skill>/changelog/releases/<version>.md` path, the `<skill>/vX.Y.Z` tag), and a
line in this repo's `CLAUDE.md` pointing at it.

**Done when:** `grep -n '<skill>/v' changelog-conventions/SKILL.md` finds the
per-skill tag example, and the section names the per-skill notes path.

### Phase 2: The release script

Write `scripts/release-skill.sh` as designed.

**Done when:** `scripts/release-skill.sh competitive-analysis minor --dry-run`
prints the next version, the note path
`competitive-analysis/changelog/releases/<version>.md`, the tag
`competitive-analysis/v<version>`, and the commit list, and `git status` shows no changes afterward.

### Phase 3: First releases

Add `metadata.version` to every skill at the root (0.1.0 or 1.0.0 per the
rule) and cut each skill's first release, skipping any skill with a pending
rename.

**Done when:** `git tag -l '*/v*' | wc -l` equals the number of released
skills, and every released skill has one file in `changelog/releases/`.

### Phase 4: CI turns tags into Releases

Add the workflow.

**Done when:** pushing a patch release of one skill produces a GitHub
Release, and `curl -sIL` on its zip URL returns `200`, and `unzip -l` on the
download shows `SKILL.md` and no `config/private.json`.

### Phase 5: Endpoints

Add `marketplace.json` (one plugin per pack, starting with the packs that
exist), and the splash's version list, per-version downloads, raw
`SKILL.md` route and `/skills/index.json`.

**Done when:** `/plugin marketplace add lossless-group/lossless-agent-skills`
followed by installing one pack works in a fresh Claude Code session;
`curl -s <splash>/skills/index.json | jq '.skills | length'` equals the
number of released skills; and each entry's digest matches
`shasum -a 256` of the file at its URL.

### Phase 6: A registry (after a trial)

Publish one skill to ClawHub and to Tessl by hand, compare, pick one, and add
a CI step that publishes on each tag with a registry token.

**Done when:** the chosen registry shows the skill at the same version as the
latest tag, published by CI rather than by hand.

## Acceptance criteria

- [ ] Every non-vendored skill at the root has `metadata.version` and at
      least one release
- [ ] Every release has a note `<skill>/changelog/releases/<version>.md`
      and a tag `<skill>/vX.Y.Z`, and the two agree on the version
- [ ] Each tag has a GitHub Release with a zip that excludes private config
- [ ] One command cuts a release, and a dry run changes nothing
- [ ] A person can install one pack in Claude Code, or one skill with
      `npx skills`, from this repo
- [ ] The splash lists each skill's versions and serves `/skills/index.json`
- [ ] `changelog-conventions` documents all of it

## Open questions

- [ ] **Do tools that expect a plain semver tag cope with ours?** jsDelivr's
      `@<ref>` and the marketplace's ref pinning are unverified with a tag
      containing `/`. If one fails, add a second lightweight tag
      `<skill>@<version>` pointing at the same commit. Check in Phase 4.
- [ ] **Pack versions.** Does a pack get its own release notes and tag, or is its
      plugin `version` just raised whenever a member skill releases? Leaning
      the second until a pack needs its own notes.
- [ ] **Skills still in product repos** (MemoPop, event-hog, DidiDecks): do
      they move here before their first release, or release where they are
      with the same convention? Follows from the skill-packs exploration.

## Related

- [Hosting, Versioning, and Publishing Individual Agent Skills](https://github.com/lossless-group/lossless-content/blob/main/lost-in-public/explorations/Hosting-Versioning-and-Publishing-Individual-Agent-Skills.md): the exploration this came from (Option B)
- [[Organize-Our-Skills-into-Skill-Packs]]: the inventory and the pack map
- [[Skill-Name-Collisions-Across-the-Tree]]: renames to land before first releases
- `changelog-conventions`: where the convention gets written down (Phase 1)
- context-vigilance-kit `changelog/releases/`: the release-note format this modifies

## Done when (for this document)

- [x] Frontmatter placeholders replaced, IDs minted by command
- [x] Every phase and the spec as a whole have checkable done-conditions
- [x] Open questions are answered or explicitly deferred
- [x] Linked back to the exploration it came from
