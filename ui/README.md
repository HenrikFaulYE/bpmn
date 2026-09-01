# BPMN Lineage UI foundation

`design-tokens.css` is the shared semantic design contract for the generated
master dashboard and every portable HTML export. Generators inline the file so
the resulting artefacts stay self-contained and usable without a network.

Rules:

- components consume semantic variables (`--surface-primary`,
  `--text-secondary`, `--action-primary`) instead of raw colours;
- existing legacy variables remain aliases during the incremental migration;
- interaction controls use the shared control heights and focus ring;
- motion must honour `prefers-reduced-motion`;
- a token change must be verified in both `dashboard_pro.html` and the portable
  HTML export before release.
