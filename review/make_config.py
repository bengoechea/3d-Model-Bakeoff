#!/usr/bin/env python3
"""Build review-config.json: every image under the given photo dirs + every GLB in review/models.
usage: python3 make_config.py <project_root> "<title>" <photo_dir>=<group label> [...]"""
import os, sys, json, urllib.parse
root = os.path.abspath(sys.argv[1]); title = sys.argv[2]
IMG = (".png", ".jpg", ".jpeg", ".webp", ".gif")
def url(p): return "/" + urllib.parse.quote(os.path.relpath(p, root))
photos = []
for spec in sys.argv[3:]:
    d, _, group = spec.partition("=")
    full = os.path.join(root, d)
    for f in sorted(os.listdir(full)):
        if f.lower().endswith(IMG): photos.append({"name": f, "url": url(os.path.join(full, f)), "group": group or d})
mdir = os.path.join(root, "review", "models"); notes = {}
np = os.path.join(mdir, "notes.json")
if os.path.exists(np): notes = json.load(open(np))
models = [{"name": f, "url": url(os.path.join(mdir, f)), "note": notes.get(f, "")} for f in sorted(os.listdir(mdir)) if f.endswith(".glb")]
cfg = {"title": title, "subtitle": "Compare. Mark a region. Direct your agent.", "feedbackEndpoint": "/feedback", "clay": True,
       "defaultModel": notes.get("_default", ""), "photos": photos, "models": models}
json.dump(cfg, open(os.path.join(root, "review", "review-config.json"), "w"), indent=2)
print("photos", len(photos), "models", len(models))
