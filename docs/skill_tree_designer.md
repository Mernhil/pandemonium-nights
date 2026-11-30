# Skill Tree Designer (the starting point for every skill tree)

**Link:** https://claude.ai/artifact/9jzwLmdyQMJyQDuT6wv8DX (private to the owner). Source: `tools/design/class_map.html`.

Rule (decided 30 Nov 2026): every new skill tree (a hero, a class, subclasses, final classes) **starts in this tool**. The user adds trees, families, parts and what each level does there; Claude reads it and builds the game data and code from it. Claude adds its own proposals as the grey "proposal" text; what the user writes wins.

## How Claude reads it

With the ArtifactData tool on the link above:
- `trees` collection: one doc per tree (`mage`, ...): `name`, `hero`, `families` [{id, name, color}].
- `trees/<tree>/parts` collection: one doc per part: `id`, `name`, `family`, `type` (start | line | subclass | final), `from` (the part it evolves from or hangs off), `levels` (count), `note`, `proposal` (Claude's), `summary` (user's), `levelText` {"1": ..., "2": ...} (user's), `notes` (user's).

Use ids as in `data/upgrades.json`; when the user adds a part, give it the same id in the game data. To start a new tree for the user, write the `trees/<id>` doc and its first part with ArtifactData (or the user clicks New tree).

## How to read what the user writes (decided 30 Nov 2026)

- Entries are **general directions**, often incomplete. Claude interprets and expands them into full mechanics, staying true to the idea.
- "x%" or "x" means **Claude picks the number**. Balancing is Claude's job (values go in `data/` as `tune_`); the user reports balance problems from playtests.
- Flag any interpretation that changes a decided design rule or has big impact, per the usual WARNING line.
- **Empty levels** in a part the user has filled in are general stat boosts that Claude picks, in the same style as the user's own levels and following the logic of that part. Only stats that matter for it: a beam that locks onto targets gets no area increase, for example.
- **Empty level 1** (and an empty "what this part does overall") means Claude's proposal for that part is accepted as written.
- The grey hint text in empty level boxes (e.g. "+25% damage") is only an example, never an instruction. Empty levels 2+ get the fitting stat upgrades (damage, area, speed, ...) that balance the part.
