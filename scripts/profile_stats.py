import os, json, urllib.request, collections, html, pathlib
token = os.environ.get("STATS_TOKEN")
if not token:
    raise SystemExit("Missing PROFILE_STATS_TOKEN secret")
def api(path):
    req = urllib.request.Request("https://api.github.com"+path, headers={"Authorization":"Bearer "+token,"Accept":"application/vnd.github+json","User-Agent":"profile-stats","X-GitHub-Api-Version":"2022-11-28"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)
if api("/user")["login"].lower() != "esmuller2":
    raise SystemExit("Token must belong to profile owner")
repos=[]
page=1
while True:
    batch=api("/user/repos?affiliation=owner&visibility=all&per_page=100&page="+str(page))
    repos.extend(r for r in batch if not r["fork"])
    if len(batch)<100: break
    page+=1
langs=collections.Counter()
for r in repos:
    langs.update(api("/repos/"+r["full_name"]+"/languages"))
total=sum(langs.values())
stars=sum(r["stargazers_count"] for r in repos)
colors=["#a78bfa","#60a5fa","#34d399","#fbbf24","#f472b6","#94a3b8"]
parts=['<svg xmlns="http://www.w3.org/2000/svg" width="800" height="250" viewBox="0 0 800 250">','<rect x="1" y="1" width="798" height="248" rx="15" fill="#161b22" stroke="#514071"/>','<g font-family="Verdana, sans-serif">','<text x="28" y="40" font-size="21" font-weight="bold" fill="#c4b5fd">GitHub overview</text>','<text x="420" y="40" font-size="21" font-weight="bold" fill="#c4b5fd">Most used languages</text>','<path d="M395 25V225" stroke="#383049"/>']
for i,(label,value) in enumerate([("Repositories",len(repos)),("Stars earned",stars),("Languages",len(langs))]):
    y=87+i*48
    parts.append(f'<text x="28" y="{y}" font-size="15" fill="#c9d1d9">{label}</text><text x="360" y="{y}" text-anchor="end" font-size="22" font-weight="bold" fill="#a78bfa">{value}</text>')
top=langs.most_common(5)
other=total-sum(v for _,v in top)
if other: top.append(("Other",other))
x=420
for i,(name,value) in enumerate(top):
    w=350*value/total
    parts.append(f'<rect x="{x:.2f}" y="59" width="{w:.2f}" height="12" fill="{colors[i]}"/>')
    x+=w
    y=98+i*23
    parts.append(f'<circle cx="426" cy="{y-4}" r="5" fill="{colors[i]}"/><text x="440" y="{y}" font-size="13" fill="#c9d1d9">{html.escape(name)}</text><text x="770" y="{y}" text-anchor="end" font-size="13" fill="#c9d1d9">{100*value/total:.1f}%</text>')
if not total: parts.append('<text x="420" y="105" fill="#c9d1d9" font-size="14">No language data</text>')
parts.append('<text x="28" y="230" font-size="11" fill="#9ca3af">Owned, non-fork repositories · public and token-accessible private</text></g></svg>')
path=pathlib.Path("assets/profile-stats.svg")
path.parent.mkdir(exist_ok=True)
path.write_text("".join(parts), encoding="utf-8")
