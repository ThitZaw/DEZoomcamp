"""Create one GitHub issue per '## ' task in a Markdown file. Skips titles that already exist."""
import json, os, re, subprocess, sys

text = open(sys.argv[1], encoding="utf-8").read()
dry = os.environ.get("DRY_RUN") == "1"

existing = set()
if not dry:
    out = subprocess.check_output(["gh", "issue", "list", "--state", "all", "--limit", "1000", "--json", "title"])
    existing = {i["title"] for i in json.loads(out)}

for block in re.split(r"^## ", text, flags=re.M)[1:]:
    title, _, body = block.partition("\n")
    title = title.strip()
    body = re.sub(r"^Goal:", "**Goal:**", body.strip())
    body = body.replace("\nDescription:", "\n\n**Description:**") + "\n\n_From `docs/tasks.md`._"
    if title in existing:
        print(f"skip (exists): {title}")
    elif dry:
        print(f"--- {title}\n{body}\n")
    else:
        subprocess.run(["gh", "issue", "create", "--title", title, "--body", body], check=True)
        print(f"created: {title}")
