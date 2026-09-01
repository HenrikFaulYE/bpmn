"""Deterministic, additive BPMN Lineage OS carrier builder.

The Classic dashboard is the immutable input.  The builder validates its public
DOM/function contract, embeds presentation-only OS assets into a different file,
and verifies that the compressed lineage payload stayed byte-identical.
"""

from __future__ import annotations

import hashlib
import os
import re
from pathlib import Path


OS_UI_VERSION = "2.0.0-preview.3"
OS_UI_MARKER = f"bpmn-lineage-os-ui/{OS_UI_VERSION}"
REQUIRED_MARKERS = (
    'id="lineage-data"',
    'id="primaryViews"',
    'id="deepDiveTools"',
    'data-view="bpmn"',
    'data-view="sankey"',
    'data-view="map"',
    'data-view="tracer"',
    'data-view="planner"',
    'data-modal="m-mapping"',
    'data-modal="m-loader"',
    'data-modal="m-repositories"',
    'data-modal="m-flow"',
    'data-modal="m-export"',
    'data-modal="m-evidence"',
    'data-modal="m-systems"',
    'data-modal="m-manual"',
    'id="categoryPanel"',
    'id="detailPanel"',
    'id="timeline"',
    'id="footerShell"',
)
_PAYLOAD_PATTERN = re.compile(
    r'(<script\s+id="lineage-data"[^>]*>)(.*?)(</script>)',
    re.DOTALL,
)


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def _embedded_payload(html: str) -> str:
    match = _PAYLOAD_PATTERN.search(html)
    if not match:
        raise ValueError("Classic dashboard is missing the compressed lineage-data carrier")
    return match.group(2)


def build_os_ui_variant(
    classic_file: Path,
    output_file: Path,
    *,
    theme_file: Path,
    runtime_file: Path,
) -> dict[str, str | int]:
    """Build a separate OS UI HTML without modifying *classic_file*."""

    classic_file = Path(classic_file).resolve()
    output_file = Path(output_file).resolve()
    theme_file = Path(theme_file).resolve()
    runtime_file = Path(runtime_file).resolve()
    classic_bytes_before = classic_file.read_bytes()
    classic_hash_before = _sha256(classic_bytes_before)
    classic_html = classic_bytes_before.decode("utf-8")

    missing = [marker for marker in REQUIRED_MARKERS if marker not in classic_html]
    if missing:
        raise ValueError(
            "OS UI build blocked because the Classic DOM/function contract changed: "
            + ", ".join(missing)
        )
    if OS_UI_MARKER in classic_html:
        raise ValueError("Classic dashboard already contains the OS UI marker; refusing nested injection")
    if "</head>" not in classic_html or "</body>" not in classic_html:
        raise ValueError("Classic dashboard is missing closing head/body markers")

    theme = theme_file.read_text(encoding="utf-8")
    runtime = runtime_file.read_text(encoding="utf-8")
    if not theme.strip() or not runtime.strip():
        raise ValueError("OS UI assets must not be empty")

    html = classic_html.replace(
        '<html lang="hu">',
        '<html lang="hu" data-ui-variant="os" data-ui-version="'
        + OS_UI_VERSION
        + '">',
        1,
    )
    if html == classic_html:
        raise ValueError("Classic dashboard html root marker changed; OS UI injection blocked")
    data_ready_marker = "DATA = await decodeLineageData();"
    state_marker = "const STATE = {"
    if data_ready_marker not in html or state_marker not in html:
        raise ValueError("Classic dashboard data/state contract changed; OS read-only bridge blocked")
    html = html.replace(
        data_ready_marker,
        data_ready_marker + "\n  globalThis.__BPMN_LINEAGE_OS_DATA__ = DATA;",
        1,
    )
    html = html.replace(
        state_marker,
        "const STATE = globalThis.__BPMN_LINEAGE_OS_STATE__ = {",
        1,
    )
    html = html.replace(
        "</head>",
        f'<!-- {OS_UI_MARKER} -->\n<style id="lineage-os-theme">\n{theme}\n</style>\n</head>',
        1,
    )
    html = html.replace(
        "</body>",
        f'<script id="lineage-os-runtime">\n{runtime}\n</script>\n<!-- /{OS_UI_MARKER} -->\n</body>',
        1,
    )

    if _embedded_payload(classic_html) != _embedded_payload(html):
        raise AssertionError("OS UI build changed the embedded lineage payload")
    for marker in REQUIRED_MARKERS:
        if marker not in html:
            raise AssertionError(f"OS UI output lost required marker: {marker}")

    output_file.parent.mkdir(parents=True, exist_ok=True)
    temporary = output_file.with_name(output_file.name + ".tmp")
    try:
        temporary.write_text(html, encoding="utf-8", newline="")
        os.replace(temporary, output_file)
    finally:
        if temporary.exists():
            temporary.unlink()

    classic_hash_after = _sha256(classic_file.read_bytes())
    if classic_hash_after != classic_hash_before:
        raise AssertionError("Classic dashboard changed while building the OS UI variant")
    output_bytes = output_file.read_bytes()
    return {
        "variant": OS_UI_MARKER,
        "classic_file": str(classic_file),
        "output_file": str(output_file),
        "classic_sha256": classic_hash_after,
        "output_sha256": _sha256(output_bytes),
        "classic_bytes": len(classic_bytes_before),
        "output_bytes": len(output_bytes),
        "payload_sha256": _sha256(_embedded_payload(html).encode("ascii")),
        "required_markers": len(REQUIRED_MARKERS),
    }


def build_default_os_ui_variant(root: Path) -> dict[str, str | int]:
    root = Path(root).resolve()
    return build_os_ui_variant(
        root / "_lineage_output" / "dashboard_pro.html",
        root / "_lineage_output" / "dashboard_os.html",
        theme_file=root / "ui" / "os-ui-theme.css",
        runtime_file=root / "ui" / "os-ui-runtime.js",
    )
