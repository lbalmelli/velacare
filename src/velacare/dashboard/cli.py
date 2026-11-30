"""Command-line entry point for the VelaCare Data Explorer."""

from __future__ import annotations

import argparse
import os
from pathlib import Path

from .app import create_app
from .data import DashboardDataError, load_workspace


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Explore VelaCare genetic-algorithm run files without rerunning models.")
    parser.add_argument("--workspace", type=Path, default=Path("./agentic-space"), help="shared workspace root (default: ./agentic-space)")
    parser.add_argument("--host", default="127.0.0.1", help="interface to bind (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8050, help="port to bind (default: 8050)")
    public_prefix_default = os.environ.get(
        "VELACARE_BASE_PATH",
        os.environ.get("DASH_REQUESTS_PATHNAME_PREFIX", os.environ.get("DASH_URL_BASE_PATHNAME", "/")),
    )
    routes_prefix_default = os.environ.get(
        "VELACARE_ROUTES_PATHNAME_PREFIX",
        os.environ.get("DASH_ROUTES_PATHNAME_PREFIX"),
    )
    parser.add_argument(
        "--base-path",
        default=public_prefix_default,
        help="public URL prefix used by the browser and PWA, e.g. /research/ (default: VELACARE_BASE_PATH, Dash prefix, or /)",
    )
    parser.add_argument(
        "--routes-pathname-prefix",
        default=routes_prefix_default,
        help="path prefix received by this container after proxy rewriting (default: VELACARE_ROUTES_PATHNAME_PREFIX, Dash routes prefix, or --base-path)",
    )
    parser.add_argument("--activation-mode", choices=("disabled", "mock"), default="disabled", help="workspace activation adapter; mock is simulated and disabled by default")
    parser.add_argument("--debug", action="store_true", help="enable Dash debug mode")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    root = args.workspace.expanduser().resolve()
    try:
        snapshot = load_workspace(root)
    except DashboardDataError as exc:
        print(f"Dashboard startup validation failed: {exc}")
        return 2
    print(f"VelaCare Data Explorer workspace: {root}")
    print(f"Discovered {len(snapshot.runs)} readable run(s); {len(snapshot.errors)} run(s) with history issues.")
    if not snapshot.runs:
        print("No readable experiment runs yet. Use ./run-demo --workspace <workspace> to create one.")
    if snapshot.dataset_error:
        print(f"Local dataset unavailable: {snapshot.dataset_error}")
    base = args.base_path
    if not base.startswith("/"):
        base = "/" + base
    if not base.endswith("/"):
        base += "/"
    app = create_app(
        root,
        base_path=base,
        routes_pathname_prefix=args.routes_pathname_prefix,
        initial_snapshot=snapshot,
        activation_mode=args.activation_mode,
    )
    app.run(host=args.host, port=args.port, debug=args.debug)
    return 0
