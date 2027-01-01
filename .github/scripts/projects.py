import html, json, os, re, urllib.request

USER = "Xandriane"
COUNT = 3

headers = {"Accept": "application/vnd.github+json"}
if os.getenv("GITHUB_TOKEN"):
    headers["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"

url = f"https://api.github.com/users/{USER}/repos?type=owner&per_page=100"
repos = json.load(urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30))

repos = [r for r in repos if not r["fork"] and not r["archived"] and r["name"].lower() != USER.lower()]
# Most stars first, then most recently pushed. For newest only, remove the star count.
repos.sort(key=lambda r: (r["stargazers_count"], r["pushed_at"] or ""), reverse=True)

lines = []
for r in repos[:COUNT]:
    desc = html.escape(" ".join((r["description"] or "Description coming soon.").split()))
    lang = f" · `{r['language']}`" if r["language"] else ""
    lines.append(f"- **[{r['name']}]({r['html_url']})**{lang}<br>{desc}")

if not lines:
    raise SystemExit("No repos found; README left unchanged.")

with open("README.md", encoding="utf-8") as f:
    readme = f.read()
block = "<!-- PROJECTS:START -->\n" + "\n".join(lines) + "\n<!-- PROJECTS:END -->"
readme, n = re.subn(r"<!-- PROJECTS:START -->.*?<!-- PROJECTS:END -->", lambda m: block, readme, flags=re.S)
if n != 1:
    raise SystemExit("Expected exactly one pair of PROJECTS markers.")
with open("README.md", "w", encoding="utf-8") as f:
    f.write(readme)
