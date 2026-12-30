"""Inject filtered auto-found jobs into the dashboard. Usage: build.py filtered.json index.html [drop_regex_file]"""
import sys, json, re
src, html_path = sys.argv[1:3]
drops = [l.strip() for l in open(sys.argv[3])] if len(sys.argv) > 3 else []
jobs = json.load(open(src, encoding="utf-8"))
keep = []
for j in jobs:
    label = f'{j["co"]} | {j["role"]}'
    if any(d and re.search(d, label, re.I) for d in drops): continue
    j.pop("_hits", None)
    keep.append(j)
html = open(html_path, encoding="utf-8").read()
payload = json.dumps(keep, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
new, n = re.subn(r"/\*AUTO_JOBS_START\*/.*?/\*AUTO_JOBS_END\*/", lambda m: "/*AUTO_JOBS_START*/" + payload + "/*AUTO_JOBS_END*/", html, flags=re.S)
assert n == 1, "marker not found"
open(html_path, "w", encoding="utf-8").write(new)
print("injected", len(keep), "of", len(jobs))
