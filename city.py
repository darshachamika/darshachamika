"""Render public GitHub activity with the repository's built-in token."""
import json, os, math, datetime, collections, urllib.request, html
query = """{user(login:"darshachamika"){
 contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}
 repositories(first:100,privacy:PUBLIC,isFork:false,ownerAffiliations:[OWNER],orderBy:{field:PUSHED_AT,direction:DESC}){
 nodes{createdAt stargazerCount languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}
}}"""
req = urllib.request.Request("https://api.github.com/graphql",json.dumps({"query":query}).encode(),
    {"Authorization":"Bearer "+os.environ["GH_TOKEN"],"Content-Type":"application/json","User-Agent":"neural-city"})
with urllib.request.urlopen(req,timeout=30) as response:
    payload=json.load(response)
if payload.get("errors"):
    raise RuntimeError(payload["errors"][0]["message"])
user=payload["data"]["user"]
today=datetime.datetime.now(datetime.timezone.utc).date().isoformat()
days=[d["contributionCount"] for w in user["contributionsCollection"]["contributionCalendar"]["weeks"]
      for d in w["contributionDays"] if d["date"]<=today][-365:]
langs=collections.Counter()
for repo in user["repositories"]["nodes"]:
    for e in repo["languages"]["edges"]:
        langs[e["node"]["name"]]+=e["size"]
streak=best=0
for value in days:
    streak=streak+1 if value else 0
    best=max(best,streak)
if days and days[-1]==0:
    streak=0
    for value in reversed(days[:-1]):
        if value:
            streak+=1
        else:
            break
import base64
from pathlib import Path
repos=user['repositories']['nodes']
stars=sum(r['stargazerCount'] for r in repos)
new=sum(r['createdAt'][:4]==today[:4] for r in repos)
photo=base64.b64encode(Path("assets/city-source.jpg").read_bytes()).decode()
out=[f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="914" height="650" viewBox="0 0 914 650"><rect width="914" height="650" fill="#080a13"/><image width="914" height="494" xlink:href="data:image/jpeg;base64,{photo}"/><defs><radialGradient id="lamp"><stop stop-color="white"/><stop offset=".3" stop-color="#b39bff"/><stop offset="1" stop-color="#7351ff" stop-opacity="0"/></radialGradient></defs>']
add=out.append
def pulse(x,y,r,delay):
    add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#lamp)"><animate attributeName="opacity" values=".12;.98;.12" dur="4s" begin="-{delay:.2f}s" repeatCount="indefinite"/></circle>')
pulse(709,128,25,0)
for i in range(min(stars,45)):
    pulse(355+i*97%530,10+i*23%50,2+i%3,i*.41)
# One additional silhouette for each of the first twelve new repositories.
for i in range(min(new,12)):
    x=105+i*12
    y=170-i*17%34
    add(f'<path d="M{x} 206V{y}h9v{i*17%34+36}" fill="#11122b" stroke="#524277"/><path d="M{x+3} {y+5}v28" stroke="#b7b6ff" stroke-dasharray="2 3"/>')
for i in range(min(144,sum(days[-30:]))):
    x,y=[(262,193),(396,145),(487,79),(552,82),(97,235),(338,281)][i%6]
    add(f'<rect x="{x+i//6%4*5}" y="{y+i//24*7}" width="2" height="3" fill="#fff3c9"><animate attributeName="opacity" values=".4;1;.4" dur="{4+i%7}s" begin="-{i*.31}s" repeatCount="indefinite"/></rect>')
for i in range(4+min(12,streak)):
    path="M157 344 C265 277 435 290 562 249 S381 224 525 184" if i%2 else "M642 176 Q723 183 559 209"
    add(f'<g><circle r="6" fill="url(#lamp)"/><path d="M-10 0H1" stroke="{("#fff7d7" if i%2 else "#ff667f")}" stroke-width="2"/><animateMotion path="{path}" rotate="auto" dur="{(7+i%3 if i%2 else 3.7)}s" begin="-{i*1.73}s" repeatCount="indefinite"/></g>')
for i in range(28):
    x,y=[(709,282),(625,309),(500,363),(843,267)][i%4]
    add(f'<path d="M{x-10+i%5} {y+i//4*5}h{8+i%13}" stroke="#d5c4ff" stroke-width="1.4"><animate attributeName="opacity" values=".05;.85;.05" dur="{1.9+i%3}s" begin="-{i*.34}s" repeatCount="indefinite"/></path>')
for x,y in [(643,101),(228,136)]:
    pulse(x,y,8,1)
add('<g><path d="M-11 0H11M-14 -2h6M8 -2h6" stroke="#d8cfff" stroke-width="2"/><circle r="4" fill="url(#lamp)"/><animateMotion path="M875 160Q805 55 703 51T369 83Q492 4 695 37T875 160" dur="29s" repeatCount="indefinite"/></g>')
def label(x,y,t,size=18):
    add(f'<text x="{x}" y="{y}" font-size="{size}" font-family="DejaVu Sans,sans-serif" fill="#ede8ff">{html.escape(str(t))}</text>')
label(32,523,"Activity")
for i,v in enumerate(days[-150:]):
    color=['#222443','#4d4092','#7755df','#ac76ff','#ecdbff'][min(4,math.ceil(math.log2(v+1)))]
    add(f'<rect x="{128+i//3*15}" y="{499+i%3*15}" width="12" height="12" rx="3" fill="{color}"/>')
label(32,586,f"{sum(days):,} contributions in {len(days)} days    ·    {streak} day streak    ·    Best {best} days    ·    {stars} stars",20)
label(32,625,"Top languages by size   /   "+"   ·   ".join(k for k,v in langs.most_common(3))+"   /   "+today,16)
add('</svg>')
Path("assets/neural-city.svg").write_text("".join(out))
