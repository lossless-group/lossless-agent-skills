# Changelog Filename Conventions

## Standard entries: `YYYY-MM-DD_NN.md`

```
changelog/
├── 2026-05-02_01.md
├── 2026-05-04_01.md
├── 2026-05-04_02.md
└── 2026-05-04_03.md
```

- **`YYYY-MM-DD`** — ISO date with dashes, the day the entry is written
- **`_NN`** — daily counter, two digits, starting at `01`
- **`.md`** — Markdown extension

When you write the day's first entry: `_01`. Second entry the same day: `_02`. And so on.

If you discover an existing entry for today and the next number isn't obvious:

```bash
ls changelog/$(date +%Y-%m-%d)_*.md 2>/dev/null | wc -l
```

The result + 1 is your `NN`.

## Release entries: `releases/YYYY-MM-DD_NN--v<version>.md`

For product-style projects with versioned releases (and for each skill in
`lossless-agent-skills`, see below):

```
changelog/
└── releases/
    ├── 2026-10-08_01--v0.2.0.md
    ├── 2026-11-10_01--v0.3.0.md
    ├── 2026-11-21_01--v0.4.0.md
    └── 2026-11-21_02--v0.4.1.md
```

The filename is the **release ID**:

- **`YYYY-MM-DD`**: the release date
- **`_NN`**: daily counter of releases (not entries), two digits, from `01`
- **`--v`**: separator; always a lowercase `v`, whether or not the product's tags use one
- **`<version>`**: in whatever scheme the product follows (SemVer, the four-part Lossless `epoch.major.minor.patch`, etc.). Everything after `--v` is the version: `${id##*--v}` in shell, `/--v(.+)$/` in code

It sorts by date like every other entry, and still says which version it is.
One file per release. Put the same ID in the frontmatter as `release_id`,
next to `release_version`, and use it in the GitHub Release title.

**Tags stay the bare version.** The release ID names the note, never the tag.
Tag as the product always has (`v0.4.0`, or `0.6.0` where a registry
requires the tag to equal the manifest version, as Obsidian's plugin
directory does), so tooling that reads semver tags keeps working.

**In a repo of many separately versioned parts** (each skill in
`lossless-agent-skills`), the notes live in the part's own folder,
`<part>/changelog/releases/<release-id>.md`, `_NN` counts that part's
releases, and the tag is prefixed with the part: `<part>/v1.3.0`. Full design:
`lossless-agent-skills/context-v/specs/Version-and-Release-Each-Skill-from-One-Repo.md`.

**Older repos.** Surveyed 2026-11-28, the 13 repos with releases used five
filename styles: `0.6.0.md` (this file's previous rule), `v0.4.0.md`,
`v0.4.0_<slug>.md`, `v0.5.3-release-notes.md`, and `YYYY-MM-DD_NN.md` with the
version only in the title. Leave existing files where they are (links and
rolled-up sites point at them); use the release ID from a repo's next
release on. If a repo does rename its old notes, keep its tags unchanged.

The `releases/` subfolder is **only for product-style projects.** Pseudomonorepos and meta-repos generally don't have one — their changelogs are continuous, not versioned releases.

## Anti-patterns

- ❌ `changelog-2026-05-04.md` (no daily counter, breaks if you ship twice in one day)
- ❌ `2026-5-4.md` (not zero-padded, breaks lexicographic sorting)
- ❌ `May-4-2026.md` (not ISO, not sortable)
- ❌ `2026-05-04.md` without `_NN` (works until the day you ship twice)
- ❌ Mixing `.md` and `.markdown` extensions in the same project
- ❌ Putting product release messages in `changelog/` proper instead of `changelog/releases/`
- ❌ Putting the release ID (or any date) in a git tag; tags are the version alone

## Sorting

The `YYYY-MM-DD_NN.md` pattern sorts correctly lexicographically. `ls changelog/` gives you chronological order. `ls -r changelog/` gives reverse-chronological (newest first), which is usually what you want for a feed.
