#!/usr/bin/env python3
"""Validate every local SVG as XML before publishing."""
from pathlib import Path
from xml.etree import ElementTree

root = Path(__file__).resolve().parents[1]
assets = list((root / "assets").rglob("*.svg"))
if not assets:
    raise RuntimeError("No visual assets exist")
for asset in assets:
    ElementTree.parse(asset)
    print("OK", asset.relative_to(root))
