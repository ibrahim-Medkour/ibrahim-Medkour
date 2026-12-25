#!/usr/bin/env python3
"""Daily verified GitHub statistics, rendered as a local SVG."""
import html
import json
import os
import pathlib
import tempfile
import urllib.request
from collections import Counter

USER = "ibrahim-Medkour"
OUT = pathlib.Path(__file__).resolve().parents[1] / "assets/analytics/overview.svg"
HEADERS = {"Accept": "application/vnd.github+json", "User-Agent": "personal-profile"}
TOKEN = os.getenv("GH_TOKEN") or os.getenv("GITHUB_TOKEN")
if TOKEN:
    HEADERS["Authorization"] = "Bearer " + TOKEN

def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=30) as r:
        return json.load(r)

def main():
    profile = get(f"https://api.github.com/users/{USER}")
    if profile.get("login", "").casefold() != USER.casefold():
        raise RuntimeError("Cannot validate account identity")
    repos = []
    for page in range(1, 11):
        batch = get(f"https://api.github.com/users/{USER}/repos?type=owner&per_page=100&page={page}")
        if not isinstance(batch, list):
            raise RuntimeError("Unexpected repository response")
        repos.extend(r for r in batch if not r.get("fork") and not r.get("private"))
        if len(batch) < 100:
            break
    if not repos:
        raise RuntimeError("No repository data. Preserve existing SVG.")
    stars = sum(int(r.get("stargazers_count", 0)) for r in repos)
    followers = int(profile.get("followers", 0))
    language_counts = Counter(r["language"] for r in repos if r.get("language"))
    metrics = [
        ("PUBLIC ORIGINAL REPOS", len(repos), "#55E8F4"),
        ("STARS RECEIVED", stars, "#B49AFF"),
        ("FOLLOWERS", followers, "#C2FF88"),
    ]
    a = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 330" width="1120" height="330">',
        '<rect width="1120" height="330" rx="22" fill="#0D1230" stroke="#344363"/>',
        '<g font-family="Arial,Helvetica,sans-serif">',
        '<text x="33" y="42" font-size="15" font-weight="bold" fill="#55E8F4">05 / GITHUB SIGNAL — VERIFIED</text>',
        '<text x="33" y="91" font-size="36" font-weight="bold" fill="#EEF4FF">A snapshot of the work.</text>']
    for i, (label, value, color) in enumerate(metrics):
        x = 33 + i * 353
        a.append(f'<rect x="{x}" y="109" width="331" height="104" rx="15" fill="#1A2440" stroke="#3E5177"/>')
        a.append(f'<text x="{x+18}" y="167" font-size="45" font-weight="bold" fill="{color}">{value}</text>')
        a.append(f'<text x="{x+18}" y="194" font-size="14" fill="#EEF4FF">{html.escape(label)}</text>')
    a.append('<text x="33" y="248" font-size="16" font-weight="bold" fill="#EEF4FF">PRIMARY REPOSITORY LANGUAGES</text>')
    total = sum(language_counts.values()) or 1
    x = 34
    for language, n in language_counts.most_common(7):
        width = max(12, round(1040 * n / total))
        color = {"PHP":"#B49AFF","JavaScript":"#FFB681","HTML":"#E9937A","CSS":"#55E8F4","Java":"#C2FF88"}.get(language, "#7498D2")
        a.append(f'<rect x="{x}" y="267" width="{width}" height="15" rx="5" fill="{color}"/>')
        x += width + 3
        if x > 1085:
            break
    desc = "  ·  ".join(f"{html.escape(lang)} {n}" for lang,n in language_counts.most_common(6))
    a.append(f'<text x="33" y="307" font-size="13" fill="#A1AFCE">{desc or "No language data available"}</text>')
    a.append('</g></svg>')
    xml = "".join(a)
    from xml.etree import ElementTree
    ElementTree.fromstring(xml)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=OUT.parent, delete=False) as tmp:
        tmp.write(xml)
        tmp_path = pathlib.Path(tmp.name)
    tmp_path.replace(OUT)
    print("Verified GitHub analytics:", len(repos), "repos;", stars, "stars;", followers, "followers")

if __name__ == "__main__":
    main()
