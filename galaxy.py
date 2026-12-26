"""Render public GitHub activity with the repository's built-in token."""
import json, os, math, datetime, collections, urllib.request, html
query = """{user(login:"darshachamika"){
 contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}
 repositories(first:100,privacy:PUBLIC,isFork:false,ownerAffiliations:[OWNER],orderBy:{field:PUSHED_AT,direction:DESC}){
 nodes{languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}
}}"""
req = urllib.request.Request("https://api.github.com/graphql",json.dumps({"query":query}).encode(),
    {"Authorization":"Bearer "+os.environ["GH_TOKEN"],"Content-Type":"application/json","User-Agent":"profile-galaxy"})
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
s=['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="430" viewBox="0 0 1000 430"><rect width="1000" height="430" rx="24" fill="#090918"/><g fill="#f6eeff" font-family="DejaVu Sans,sans-serif"><g transform="translate(255 210)"><circle r="12"/><g><animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="180s" repeatCount="indefinite"/>']
for i,v in enumerate(days):
    a=i*2.399963
    r=19+9.4*math.sqrt(i)
    s.append(f'<circle cx="{r*math.cos(a):.1f}" cy="{r*math.sin(a):.1f}" r="{min(6,1.6+math.sqrt(v)):.1f}" fill="{("#433363" if not v else "#ae74ff" if v<5 else "#faf4ff")}"/>')
s.append('</g></g>')
def label(x,y,size,value,color="#eeeaff"):
    s.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}">{html.escape(str(value))}</text>')
label(508,48,18,f"LAST {len(days)} DAYS  /  {today} UTC","#c399ff")
label(508,102,36,f"{sum(days):,} contributions")
label(508,142,20,f"{sum(bool(x) for x in days)} active days   ·   Best streak {best} days")
label(508,191,17,"TOP LANGUAGES BY CODE SIZE","#c399ff")
for j,(name,size) in enumerate(langs.most_common(5)):
    y=233+38*j
    label(508,y,19,name)
    s.append(f'<rect x="697" y="{y-13}" width="{188*size/max(langs.values()):.2f}" height="13" rx="5" fill="#a072ff"/>')
    label(900,y,17,f"{size/sum(langs.values()):.1%}")
s.append('</g></svg>')
with open("assets/galaxy.svg","w") as out:
    out.write("".join(s))
