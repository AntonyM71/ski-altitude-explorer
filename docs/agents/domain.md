# Domain Docs

How the engineering skills should consume this repo's domain documentation when exploring the codebase.

## Before exploring, read these

- **`GLOSSARY.md`** at the repo root.
- **`docs/decisions/`**: this repo's ADRs. Start at its `README.md` index and read the records that touch the area you're about to work in. Wherever a skill says `docs/adr/`, use this folder.
- **`openspec/specs/`**: before changing how something behaves, read the matching spec.

If any of these don't exist, **proceed silently**. Don't flag their absence or suggest creating them upfront. The `/domain-modeling` skill creates `GLOSSARY.md` when a term first needs defining.

## Writing a new decision record

- Name it with the next number: `023-short-title.md`.
- Explain the problem, what was chosen, the evidence and what it costs.
- Give it a status (Accepted, Proposed, Superseded or Open) and add a row to the index in `docs/decisions/README.md`.
- Keep replaced records, and update their status.

## Use the glossary's vocabulary

When your output names a domain concept (in an issue title, a refactor proposal, a hypothesis, a test name), use the term as defined in `GLOSSARY.md`. Don't drift to synonyms the glossary explicitly avoids.

If the concept you need isn't in the glossary yet, that's a signal: either you're inventing language the project doesn't use (reconsider) or there's a real gap (note it for `/domain-modeling`).

## Flag decision conflicts

If your output contradicts an existing decision record, say so rather than silently overriding it:

> _Contradicts decision 004 (busyness from lift capacity), but worth reopening because…_
