# Sends a OneSignal push for each NEW review in ratings.json by a reviewer in PUSH_REVIEWERS.
# Michael's rule: only The Administration and The Don get pushes; other reviewers never do.
import json, os, subprocess, sys, urllib.request, urllib.error, re

PUSH_REVIEWERS = ("The Administration", "Administration", "The Don")
ADMIN = ("The Administration", "Administration")

SITE = "https://concessionreport.github.io/"
APP_ID = "b806b139-62cc-4a01-9500-8a957d39413e"
key = os.environ.get("ONESIGNAL_API_KEY", "").strip()
if not key:
    print("No ONESIGNAL_API_KEY secret set; skipping."); sys.exit(0)

def load(rev):
    try:
        return json.loads(subprocess.check_output(["git", "show", f"{rev}:ratings.json"], text=True))
    except Exception:
        return []

before = os.environ.get("BEFORE_SHA") or "HEAD~1"
if re.fullmatch(r"0+", before):
    before = "HEAD~1"
old_ids = {r.get("id") for r in load(before)}
new = [r for r in load("HEAD") if r.get("id") not in old_ids and r.get("reviewer") in PUSH_REVIEWERS]

tpl = open("template.html", encoding="utf-8").read()
names = {}
for m in re.finditer(r'\["([^"]+)","([^"]+)","([^"]+)"\]', tpl):
    sid = re.sub(r"^-|-$", "", re.sub(r"[^a-z0-9]+", "-", m.group(1).lower()))
    names[sid] = m.group(1)

def send(title, body, segment):
    try:
        return send1(title, body, segment, "Key")
    except urllib.error.HTTPError as e:
        if e.code not in (401, 403):
            raise
        return send1(title, body, segment, "Basic")

def send1(title, body, segment, scheme):
    req = urllib.request.Request(
        "https://api.onesignal.com/notifications?c=push",
        data=json.dumps({"app_id": APP_ID, "included_segments": [segment], "isAnyWeb": True,
                         "headings": {"en": title}, "contents": {"en": body}, "url": SITE}).encode(),
        headers={"Authorization": scheme + " " + key, "Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status, r.read().decode()

fail = False
for r in new:
    school = names.get(r["school"], r["school"])
    items = [f'{i["name"]} {i["score"]}' for i in r.get("items", []) if i.get("score") is not None]
    title = f"New review: {school}"
    body = f'{r.get("sport", "")}: ' + (", ".join(items) if items else "read the full review")
    if r.get("reviewer") not in ADMIN:
        body = f'{r.get("sport", "")}, rated by {r["reviewer"]}: ' + (", ".join(items) if items else "read the full review")
    if r.get("overall") is not None:
        body += f' (overall {r["overall"]})'
    for seg in ("Total Subscriptions", "Subscribed Users"):
        try:
            st, txt = send(title, body, seg)
            print(seg, st, txt)
            if '"errors"' not in txt:
                break
        except urllib.error.HTTPError as e:
            print(seg, e.code, e.read().decode())
    else:
        fail = True
if not new:
    print("No new Administration reviews in this push.")
sys.exit(1 if fail else 0)
