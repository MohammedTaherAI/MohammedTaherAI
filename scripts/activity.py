"""Render a rolling twelve-week snapshot using the repository's GitHub token."""
import json
import os
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.request import Request, urlopen

QUERY = """
query Activity($owner: String!) {
  user(login: $owner) {
    repositories(privacy: PUBLIC, ownerAffiliations: OWNER) { totalCount }
    contributionsCollection {
      contributionCalendar {
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""

def fetch():
    body = {"query": QUERY, "variables": {"owner": os.environ["GITHUB_REPOSITORY_OWNER"]}}
    request = Request("https://api.github.com/graphql", data=json.dumps(body).encode(),
                      headers={"Authorization": "Bearer " + os.environ["GH_TOKEN"],
                               "Content-Type": "application/json"})
    with urlopen(request, timeout=30) as response:
        result = json.load(response)
    if result.get("errors"):
        raise RuntimeError("GitHub did not return a complete activity snapshot")
    user = result["data"]["user"]
    weeks = user["contributionsCollection"]["contributionCalendar"]["weeks"]
    days = {date.fromisoformat(day["date"]): day["contributionCount"]
            for week in weeks for day in week["contributionDays"]}
    return user["repositories"]["totalCount"], days

def render(repos, days, today):
    end = min(today, max(days))
    start = end - timedelta(days=83)
    counts = [days[start + timedelta(days=i)] for i in range(84)]
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 280" width="900" height="280">',
             f'<title>{sum(counts)} contributions over 84 days, {repos} public repositories</title>',
             '<rect width="900" height="280" rx="22" fill="#060c1c"/>',
             '<style>text{font-family:Arial,sans-serif;fill:#dfecff}.live{animation:pulse 3s ease-in-out infinite}@keyframes pulse{50%{opacity:.48}}@media(prefers-reduced-motion:reduce){.live{animation:none}}</style>']
    for x, value, label in [(36, sum(counts), "Contributions"), (338, sum(v>0 for v in counts), "Active days"), (604, repos, "Public repos")]:
        parts.append(f'<text x="{x}" y="60" font-size="40" font-weight="bold" style="fill:#55eaff">{value}</text>')
        parts.append(f'<text x="{x}" y="99" font-size="28">{label}</text>')
    for i, count in enumerate(counts):
        color = "#1b2c49" if count == 0 else "#40e4fd" if count < 4 else "#a482ff"
        css = 'class="live"' if count else ''
        parts.append(f'<rect {css} x="{36+20*(i%42)}" y="{137+27*(i//42)}" width="15" height="20" rx="4" fill="{color}"/>')
    parts.append(f'<text x="36" y="240" font-size="25">{start:%d %b %Y} – {end:%d %b %Y}</text>')
    parts.append('<text x="864" y="240" text-anchor="end" font-size="24">1 cell = 1 day</text></svg>')
    Path("assets/activity.svg").write_text("\n".join(parts), encoding="utf-8")

if __name__ == "__main__":
    render(*fetch(), datetime.now(timezone.utc).date())
