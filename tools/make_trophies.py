"""Draw assets/trophies.svg, the Stat Trophies of the profile README, from the GitHub record of USER.

Run:  python tools/make_trophies.py      (.github/workflows/trophies.yml runs it every day)
Uses GITHUB_TOKEN when it is set, otherwise the signed-in gh command. No packages needed.
Looks and ranks follow https://github.com/ryo-ma/github-profile-trophy, theme "discord"; its public
server is shut down, so the picture is drawn here. License: tools/trophy/LICENSE (MIT).
"""
import json
import os
import subprocess
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

USER = os.environ.get("GITHUB_REPOSITORY_OWNER", "MIMI-MINSOO")
HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "assets" / "trophies.svg"
PANEL, COLUMNS, ROWS = 110, 4, 2

ORDER = ["C", "B", "A", "AA", "AAA", "S", "SS", "SSS"]
RANKS = {    # score needed for each rank of ORDER, and the name it earns
    "Commits": ([1, 10, 100, 200, 500, 1000, 2000, 4000],
                ["First Commit", "Middle Committer", "High Committer", "Hyper Committer", "Ultra Committer", "Super Committer", "Deep Committer", "God Committer"]),
    "Stars": ([1, 10, 30, 50, 100, 200, 700, 2000],
              ["First Star", "Middle Star", "You are a Star", "High Star", "Super Star", "Stargazer", "High Stargazer", "Super Stargazer"]),
    "Followers": ([1, 10, 20, 50, 100, 200, 400, 1000],
                  ["First Friend", "Many Friends", "Dynamic User", "Active User", "Famous User", "Hyper Celebrity", "Ultra Celebrity", "Super Celebrity"]),
    "PullRequest": ([1, 10, 20, 50, 100, 200, 500, 1000],
                    ["First Pull", "Middle Puller", "High Puller", "Hyper Puller", "Ultra Puller", "Super Puller", "Deep Puller", "God Puller"]),
    "Repositories": ([1, 10, 20, 30, 35, 40, 45, 50],
                     ["First Repository", "Middle Repo Creator", "High Repo Creator", "Hyper Repo Creator", "Ultra Repo Creator", "Super Repo Creator", "Deep Repo Creator", "God Repo Creator"]),
    "Issues": ([1, 10, 20, 50, 100, 200, 500, 1000],
               ["First Issue", "Middle Issuer", "High Issuer", "Hyper Issuer", "Ultra Issuer", "Super Issuer", "Deep Issuer", "God Issuer"]),
    "Reviews": ([1, 3, 8, 20, 30, 45, 57, 70],
                ["New Reviewer", "Intermediate Reviewer", "Active Reviewer", "Hyper Reviewer", "Ultra Reviewer", "Super Reviewer", "Deep Reviewer", "God Reviewer"]),
    "Experience": ([2, 6, 11, 18, 28, 40, 55, 70],    # one point per 100 days on GitHub
                   ["Newbie", "Junior Dev", "Intermediate Dev", "Experienced Dev", "Expert Dev", "Master Dev", "Grandmaster", "Seasoned Veteran"]),
}
BACK, TITLE, TEXT, BAR, LAUREL, CIRCLE = "#23272A", "#7289DA", "#FFFFFF", "#5865F2", "#57F287", "#FFFFFF"
CUPS = {"S": "#FEE75C", "A": "#EB459E", "B": "#ED4245", "C": "#5865F2"}
LETTER, SHADE = "#000000", "#ED4245"    # the main cup of an A rank fades from pink to red

CUP = ('<path d="M7 10h2v4H7v-4z"/><path d="M10 11c0 .552-.895 1-2 1s-2-.448-2-1 .895-1 2-1 2 .448 2 1z"/>'
       '<path fill-rule="evenodd" d="M12.500 3a2 2 0 1 0 0 4 2 2 0 0 0 0-4zm-3 2a3 3 0 1 1 6 0 3 3 0 0 1-6 0zm-6-2a2 2 0 1 0 0 4 2 2 0 0 0 0-4zm-3 2a3 3 0 1 1 6 0 3 3 0 0 1-6 0z"/>'
       '<path d="M3 1h10c-.495 3.467-.5 10-5 10S3.495 4.467 3 1zm0 15a1 1 0 0 1 1-1h8a1 1 0 0 1 1 1H3zm2-1a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1H5z"/>')


def query(text):
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        request = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": text}).encode(),
                                         {"Authorization": f"bearer {token}", "User-Agent": "profile-trophies"})
        with urllib.request.urlopen(request, timeout=30) as reply:
            answer = json.load(reply)
    else:
        answer = json.loads(subprocess.run(["gh", "api", "graphql", "-f", f"query={text}"], capture_output=True, encoding="utf-8", check=True).stdout)
    if answer.get("errors"):
        raise SystemExit(f"GitHub answered with an error: {answer['errors']}")
    return answer["data"]


def scores():
    """Public record of USER since the account was made; commits include the private activity count GitHub shows on the profile."""
    data = query(f'''{{user(login:"{USER}"){{createdAt followers{{totalCount}}
        repositories(first:100,ownerAffiliations:OWNER,privacy:PUBLIC,orderBy:{{field:STARGAZERS,direction:DESC}}){{totalCount nodes{{stargazerCount}}}}}}
        pulls:search(query:"author:{USER} type:pr is:public",type:ISSUE){{issueCount}} issues:search(query:"author:{USER} type:issue is:public",type:ISSUE){{issueCount}}}}''')
    user, now = data["user"], datetime.now(timezone.utc)
    born = datetime.fromisoformat(user["createdAt"].replace("Z", "+00:00"))
    years = query(f'{{user(login:"{USER}"){{' + " ".join(
        f'y{y}:contributionsCollection(from:"{y}-01-01T00:00:00Z",to:"{y}-12-31T23:59:59Z"){{totalCommitContributions restrictedContributionsCount totalPullRequestReviewContributions}}'
        for y in range(born.year, now.year + 1)) + "}}")["user"].values()
    return {"Commits": sum(y["totalCommitContributions"] + y["restrictedContributionsCount"] for y in years),
            "Stars": sum(r["stargazerCount"] for r in user["repositories"]["nodes"]), "Followers": user["followers"]["totalCount"],
            "PullRequest": data["pulls"]["issueCount"], "Repositories": user["repositories"]["totalCount"], "Issues": data["issues"]["issueCount"],
            "Reviews": sum(y["totalPullRequestReviewContributions"] for y in years), "Experience": (now - born).days // 100}


def trophies(record):
    """(level, title, name, points, progress to the next rank), best rank first; anything without a rank is left out."""
    out = []
    for title, score in record.items():
        steps, names = RANKS[title]
        level = sum(score >= s for s in steps) - 1
        if level >= 0:
            progress = 1 if level + 1 == len(steps) else (score - steps[level]) / (steps[level + 1] - steps[level])
            out.append((level, title, names[level], f"{score / 1000:.1f}kpt" if score > 999 else f"{score}pt", progress))
    return sorted(out, key=lambda t: -t[0])


def panel(trophy, x, y, laurel):
    level, title, name, points, progress = trophy
    rank, color = ORDER[level], CUPS[ORDER[level][0]]
    cup = f'{CUP}<circle cx="8" cy="6" r="4" fill="{CIRCLE}"/><text x="8" y="8" text-anchor="middle" font-family="Courier New,Courier,monospace" font-size="7" fill="{LETTER}">{rank[0]}</text>'
    side = "".join(f'<svg x="{sx}" y="35" width="65" height="65" viewBox="0 0 30 30" fill="{color}">{cup}</svg>' for sx in {1: [], 2: [68], 3: [7, 68]}[len(rank)])
    font = 'text-anchor="middle" font-family="Segoe UI,Helvetica,Arial,sans-serif" font-weight="bold"'
    return f'''<svg x="{x}" y="{y}" width="{PANEL}" height="{PANEL}" viewBox="0 0 110 110"><rect x=".5" y=".5" rx="4.5" width="109" height="109" stroke="#e1e4e8" fill="{BACK}"/>
{laurel if rank[0] in "SA" else ""}{side}<svg x="28" y="20" width="100" height="100" viewBox="0 0 30 30" fill="{"url(#fade)" if rank[0] == "A" else color}">{cup}</svg>
<text x="55" y="18" {font} font-size="13" fill="{TITLE}">{title}</text><text x="55" y="85" {font} font-size="10.5" fill="{TEXT}">{name}</text><text x="55" y="97" {font} font-size="10" fill="{TEXT}">{points}</text>
<rect x="15" y="101" rx="1" width="80" height="3.2" opacity=".3" fill="{BAR}"/><rect x="15" y="101" rx="1" width="{80 * progress:.1f}" height="3.2" fill="{BAR}"/></svg>'''


def main():
    items = trophies(scores())[:COLUMNS * ROWS]
    columns = 3 if len(items) in (3, 5, 6) else min(COLUMNS, max(len(items), 1))    # 5 or 6 trophies sit better in threes
    width, height = PANEL * columns, PANEL * -(-len(items) // columns)
    laurel = (HERE / "trophy/laurel.svg").read_text(encoding="utf-8").replace("currentColor", LAUREL)
    body = "\n".join(panel(t, PANEL * (i % columns), PANEL * (i // columns), laurel) for i, t in enumerate(items))
    fade = f'<linearGradient id="fade" gradientTransform="rotate(45)"><stop offset=".7" stop-color="{CUPS["A"]}"/><stop offset="1" stop-color="{SHADE}"/></linearGradient>\n'
    label = ", ".join(f"{t[1]} {ORDER[t[0]]}" for t in items)
    OUT.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" fill="none" role="img" aria-label="GitHub trophies: {label}">\n{fade}{body}\n</svg>\n', encoding="utf-8", newline="\n")
    for t in items:
        print(f"{t[1]:<13}{ORDER[t[0]]:<4}{t[3]:<8}{t[2]}")


if __name__ == "__main__":
    main()
