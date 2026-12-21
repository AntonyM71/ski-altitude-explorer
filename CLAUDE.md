## Agent skills

### Issue tracker

Bugs and tickets live in GitHub Issues (`AntonyM71/ski-altitude-explorer`), managed with `gh`. See `docs/agents/issue-tracker.md`.

### Triage labels

The five default labels: `needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`. See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: `GLOSSARY.md` at the root, decision records in `docs/decisions/`. See `docs/agents/domain.md`.

### OpenSpec

Behaviour is specified in `openspec/specs/`, and changes to it go through `openspec/changes/` (the `openspec-*` skills). Specs stay abstract: no named resorts or runs, which belong in `docs/decisions/`.
OpenSpec is the only home for specs: where a skill (such as `to-spec`) would publish a spec to the issue tracker, use `openspec-propose` instead.
