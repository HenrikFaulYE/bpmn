# Frontend handoff boundary

This directory is the explicit handoff point for the presentation layer. It
does not duplicate the running dashboard. The current Classic and Lineage OS
carriers remain in `ui/`, and the OS variant wrapper remains in
`variants/bpmn-lineage-os/`. The stable input contract is
[`contract.json`](contract.json).

## What can be handed to a UI developer or Copilot

- `contract.json`: versioned input, view and non-inference rules.
- `ui/os-ui-runtime.js`: Lineage OS view composition and interaction wiring.
- `ui/os-ui-theme.css`: OS visual system and responsive shell.
- `ui/os-portable-theme.css`: the same visual language for offline exports.
- `ui/portable-export-template.mjs`: portable HTML renderer that consumes the
  common export package.
- `ui/design-tokens.css`: shared semantic tokens.
- `ui/help-content.hu.json`: user-facing terminology and interaction help.
- `variants/bpmn-lineage-os/`: OS carrier documentation and demo contract.

The frontend can be developed without repositories, BPMN files, Swaggers or
order examples. A fixture containing a valid `ReadModel` is sufficient. The
analysis layer supplies the model later through the same contract.

## Non-negotiable separation rules

1. A component receives data through the read model; it does not scan files.
2. A renderer never chooses an origin, owner, type, length or affected system.
3. Every UI variant and portable export uses the same manifest hash and
   filtered record IDs.
4. Missing or conflicting claims stay visible as gaps/conflicts.
5. Tenant scope is part of the model and must never be inferred from a URL
   fragment or a display label.

## Local handoff smoke test

```powershell
python -m lineage_core --root . --storage .runtime/tenant-data `
  --tenant-id demo --workspace-id default --project-id lineage
```

This command creates only content-addressed source metadata. It does not send
anything to GitHub/GitLab and does not expose source file contents.

When a deployment explicitly opts into the compatibility bridge, the current
generator can be run behind the same boundary:

```powershell
python -m lineage_core --root . --storage .runtime/tenant-data `
  --tenant-id demo --workspace-id default --project-id lineage `
  --mode legacy-dashboard
```

The bridge writes its intermediate dashboard output to a per-run temporary
directory, then persists only the tenant-scoped read model.
