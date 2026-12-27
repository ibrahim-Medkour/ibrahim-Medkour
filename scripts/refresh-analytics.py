import os,json,urllib.request,html
from pathlib import Path
from collections import Counter
from datetime import date
def get(path):
    req=urllib.request.Request("https://api.github.com"+path,headers={"Authorization":"Bearer "+os.environ["GH_TOKEN"],"User-Agent":"profile-analytics","Accept":"application/vnd.github+json"})
    with urllib.request.urlopen(req,timeout=30) as r: return json.load(r)
user="ibrahim-Medkour"
repos=[]
for p in range(1,20):
    batch=get(f"/users/{user}/repos?per_page=100&page={p}")
    repos+=batch
    if len(batch)<100: break
repos=[r for r in repos if not r["private"]]
langs=Counter()
for r in repos:
    if not r["fork"] and r["size"]>0:
        langs.update(get("/repos/"+r["full_name"]+"/languages"))
profile=get("/users/"+user)
top=langs.most_common(8)
total=sum(langs.values())
h=230+len(top)*39
s=[f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="{h}" viewBox="0 0 900 {h}"><rect width="900" height="{h}" rx="12" fill="#0d1117"/><g font-family="Arial,sans-serif"><text x="28" y="35" fill="#b9ce71" font-size="20" font-weight="bold">GitHub overview</text>']
for i,(label,n) in enumerate([("Public repositories",len(repos)),("Stars received",sum(r["stargazers_count"] for r in repos)),("Followers",profile["followers"])]):
    x=28+i*284
    s.append(f'<rect x="{x}" y="52" width="270" height="85" rx="8" fill="#161b22" stroke="#30363d"/><text x="{x+15}" y="91" fill="#f1e5c9" font-size="30" font-weight="bold">{n}</text><text x="{x+15}" y="118" fill="#d0cdbc" font-size="15">{label}</text>')
s.append('<text x="28" y="170" fill="#f1e5c9" font-size="18" font-weight="bold">Most used languages</text>')
for i,(lang,n) in enumerate(top):
    y=194+i*39
    pct=n/total*100
    s.append(f'<text x="28" y="{y+14}" fill="#d0cdbc" font-size="15">{html.escape(lang)}</text><rect x="200" y="{y}" width="580" height="14" rx="7" fill="#21262d"/><rect x="200" y="{y}" width="{580*pct/100:.2f}" height="14" rx="7" fill="#b9ce71"/><text x="865" y="{y+14}" text-anchor="end" fill="#f1e5c9" font-size="15">{pct:.1f}%</text>')
s.append(f'<text x="28" y="{h-14}" fill="#999b8d" font-size="12">Public non-fork code bytes, not time spent · Updated {date.today()}</text></g></svg>')
out=Path("assets/dark-matcha-verified-analytics.svg")
out.write_text("".join(s),encoding="utf-8")
