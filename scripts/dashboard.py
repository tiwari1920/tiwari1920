import json
import os
import urllib.request
from html import escape

USER = "tiwari1920"
GREEN = ["#161B22", "#0E4429", "#006D32", "#26A641", "#39D353"]
LEVELS = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2,
          "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      contributionCalendar {
        totalContributions
        weeks { contributionDays { contributionLevel weekday date } }
      }
    }
    repositories(first: 5, ownerAffiliations: OWNER, privacy: PUBLIC,
                 orderBy: {field: PUSHED_AT, direction: DESC}) {
      totalCount
      nodes { name pushedAt primaryLanguage { name color } }
    }
  }
}
"""


def fetch():
    body = json.dumps({"query": QUERY, "variables": {"login": USER}}).encode()
    request = urllib.request.Request(
        "https://api.github.com/graphql", data=body,
        headers={"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"]})
    with urllib.request.urlopen(request, timeout=30) as response:
        result = json.load(response)
    if "errors" in result:
        raise SystemExit(result["errors"])
    return result["data"]["user"]


def text(x, y, value, size=14, colour="#E6EDF3", weight=400, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{colour}" '
            f'font-weight="{weight}" text-anchor="{anchor}">{escape(str(value))}</text>')


def box(x, y, width, height, fill="#0D1117"):
    return (f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="10" '
            f'fill="{fill}" stroke="#21262D"/>')


def build(user):
    activity = user["contributionsCollection"]
    calendar = activity["contributionCalendar"]
    repos = user["repositories"]

    s = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 720" '
         'width="1200" height="720" role="img" aria-label="GitHub dashboard of Satyam Tiwari">',
         '<style>text{font-family:Segoe UI,Helvetica,Arial,sans-serif}'
         '.in{animation:in .8s ease-out}@keyframes in{from{opacity:0}to{opacity:1}}</style>',
         '<rect width="1200" height="720" rx="16" fill="#010409" stroke="#21262D"/>']

    # Sidebar
    s.append('<line x1="220" y1="0" x2="220" y2="720" stroke="#21262D"/>')
    s.append(text(28, 46, USER, 19, "#39D353", 700))
    menu = [("DASHBOARD", ["Overview", "Repositories"]),
            ("FOCUS", ["Web Apps", "Open Source", "Android", "Computer Vision"]),
            ("PROFILE", ["Satyam Tiwari", "Hyderabad, India"])]
    y = 100
    for title, items in menu:
        s.append(text(28, y, title, 11, "#6E7681", 600))
        y += 34
        for item in items:
            if item == "Overview":
                s.append(box(16, y - 23, 188, 36, "#161B22"))
            s.append(text(32, y, item, 14, "#C9D1D9"))
            y += 40
        y += 22

    # Header
    s.append(text(248, 46, "Satyam Tiwari", 22, weight=700))
    s.append(text(248, 70, "Full Stack Software Engineer", 13, "#8B949E"))
    s.append(box(1032, 26, 144, 36))
    s.append(text(1104, 49, "Last 12 months", 13, "#C9D1D9", anchor="middle"))

    # Metric cards
    cards = [("Contributions", calendar["totalContributions"]),
             ("Commits", activity["totalCommitContributions"]),
             ("Pull Requests", activity["totalPullRequestContributions"]),
             ("Public Repositories", repos["totalCount"])]
    for i, (label, value) in enumerate(cards):
        x = 248 + i * 235
        s.append(box(x, 94, 223, 104))
        s.append(text(x + 20, 125, label, 13, "#8B949E"))
        s.append('<g class="in">' + text(x + 20, 172, value, 34, weight=700) + '</g>')

    # Contribution heatmap
    s.append(box(248, 218, 928, 236))
    s.append(text(270, 252, "Contribution Activity", 17, weight=600))
    last_month = ""
    for col, week in enumerate(calendar["weeks"][-52:]):
        x = 271 + col * 17
        month = week["contributionDays"][0]["date"][5:7]
        if month != last_month and 0 < col < 50:
            names = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
            s.append(text(x, 284, names[int(month) - 1], 11, "#8B949E"))
        last_month = month
        for day in week["contributionDays"]:
            colour = GREEN[LEVELS[day["contributionLevel"]]]
            s.append(f'<rect x="{x}" y="{296 + day["weekday"] * 17}" width="13" '
                     f'height="13" rx="3" fill="{colour}"/>')
    s.append(text(1045, 436, "Less", 11, "#8B949E", anchor="end"))
    for i, colour in enumerate(GREEN):
        s.append(f'<rect x="{1055 + i * 17}" y="426" width="13" height="13" rx="3" fill="{colour}"/>')
    s.append(text(1145, 436, "More", 11, "#8B949E"))

    # Recently updated repositories
    s.append(box(248, 472, 928, 224))
    s.append(text(270, 506, "Recently Updated", 17, weight=600))
    for i, repo in enumerate(repos["nodes"]):
        y = 542 + i * 32
        language = repo["primaryLanguage"] or {"name": "—", "color": None}
        s.append(f'<line x1="270" y1="{y - 21}" x2="1154" y2="{y - 21}" stroke="#21262D"/>')
        s.append(text(270, y, repo["name"], 14, weight=600))
        s.append(f'<circle cx="760" cy="{y - 5}" r="5" fill="{language["color"] or "#8B949E"}"/>')
        s.append(text(774, y, language["name"], 13, "#C9D1D9"))
        s.append(text(1154, y, (repo["pushedAt"] or "")[:10], 13, "#8B949E", anchor="end"))

    s.append("</svg>")
    return "\n".join(s)


if __name__ == "__main__":
    os.makedirs("assets", exist_ok=True)
    with open("assets/dashboard.svg", "w", encoding="utf-8") as file:
        file.write(build(fetch()))
