"""Smoke test for cursor-cloud-agents-mcp."""
from __future__ import annotations

import json
import sys

from .client import CursorCloudAgentsClient, CursorCloudAgentsError


def _dump(label: str, payload: object) -> None:
    print(f"\n=== {label} ===")
    print(json.dumps(payload, ensure_ascii=False, indent=2)[:4000])


def main() -> int:
    try:
        client = CursorCloudAgentsClient()
    except CursorCloudAgentsError as exc:
        print(f"Setup error: {exc}", file=sys.stderr)
        return 1

    try:
        _dump("verify (/v1/me)", client.verify())
        models = client.list_models()
        _dump("list_models (truncated)", models)
    except CursorCloudAgentsError as exc:
        print(f"API error: {exc}", file=sys.stderr)
        return 1

    print("\nOK: end-to-end Cursor Cloud Agents API access works.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
