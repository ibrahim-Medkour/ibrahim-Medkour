#!/usr/bin/env python3
"""Verified contribution visualization, with accurate fallback labeling."""
import json
import os
import pathlib
import tempfile
import urllib.request
from datetime import date, datetime, timedelta, timezone
from xml.etree import ElementTree

USER = "ibrahim-Medkour"
OUT = pathlib.Path(__file__).resolve().parents[1] / "assets/analytics/contributions.svg"
TOKEN = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
HEADERS = {"Accept":"application/vnd.github+json","User-Agent":"personal-profile"}
if TOKEN:
    HEADERS["Authorization"] = "Bearer " + TOKEN

def get(url, payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    headers = dict(HEADERS)
    if data is not None:
        headers["Content-Type"] = "application/json"
    with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=headers), timeout=30) as r:
        return json.load(r)

def verified_activity():
    if TOKEN:
        try:
            query = 'query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}'
            result = get("https://api.github.com/graphql", {"query":query,"variables":{"login":USER}})
            if result.get("errors"):
                raise RuntimeError(str(result["errors"]))
            calendar = result["data"]["user"]["contributionsCollection"]["contributionCalendar"]
            activity = {d["date"]:int(d["contributionCount"]) for week in calendar["weeks"] for d in week["contributionDays"]}
            return activity, "ACTUAL GITHUB CONTRIBUTIONS", "ContributionsCollection: rolling year"
        except Exception as e:
            print("Contribution calendar inaccessible; using recent public push events:", str(e)[:170])
    events = []
    for page in range(1, 4):
        batch = get(f"https://api.github.com/users/{USER}/events/public?per_page=100&page={page}")
        if not isinstance(batch, list):
            raise RuntimeError("Public events API failed")
        events.extend(batch)
        if len(batch)<100:
            break
    counts = {}
    for item in events:
        if item.get("type") == "PushEvent" and item.get("created_at"):
            day = item["created_at"][:10]
            counts[day] = counts.get(day,0) + 1
    return counts, "RECENT PUBLIC PUSH EVENTS", "Last 300 public events maximum — not full contribution history"

def main():
    counts, heading, source = verified_activity()
    today = datetime.now(timezone.utc).date()
    first = today - timedelta(days=111)
    first -= timedelta(days=(first.weekday()+1) % 7)
    total = sum(value for key,value in counts.items() if key >= first.isoformat() and key <= today.isoformat())
    colors = ["#1D2941","#25445E","#2F7087","#48A5BC","#55E8F4"]
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="300" viewBox="0 0 1120 300">',
       '<rect width="1120" height="300" rx="22" fill="#0D1230" stroke="#344363"/>',
       '<g font-family="Arial,Helvetica,sans-serif">',
       f'<text x="34" y="43" font-size="16" font-weight="bold" fill="#55E8F4">{heading}</text>',
       f'<text x="34" y="95" font-size="37" font-weight="bold" fill="#EEF4FF">{total} recorded</text>',
       '<text x="34" y="132" font-size="16" fill="#A1AFCE">Real GitHub activity. No approximations or fabricated counts.</text>']
    for week in range(17):
        for weekday in range(7):
            d = first + timedelta(days=week*7+weekday)
            v = counts.get(d.isoformat(),0) if d <= today else 0
            level = 0 if v == 0 else 1 + (v>=2) + (v>=4) + (v>=8)
            x,y = 348+week*42,44+weekday*25
            svg.append(f'<rect x="{x}" y="{y}" width="20" height="20" rx="5" fill="{colors[level]}"><title>{d.isoformat()}: {v}</title></rect>')
    svg.append(f'<text x="34" y="267" font-size="13" fill="#A1AFCE">{source}</text>')
    svg.append('</g></svg>')
    content = "".join(svg)
    ElementTree.fromstring(content)
    OUT.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w",dir=OUT.parent,delete=False,encoding="utf-8") as f:
        f.write(content)
        temp = pathlib.Path(f.name)
    temp.replace(OUT)
    print("Updated verified activity. Displayed count:",total)

if __name__ == "__main__":
    main()
