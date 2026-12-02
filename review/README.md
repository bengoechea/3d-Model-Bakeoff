# Avatar Review — canonical first-review tool for 3D model creation

Set as the standard by Ken on 2026-12-02: every new 3D model gets its first human review here,
with the reference photos beside the actual model, before any further agent rounds are trusted.

## What it does
- Left: reference photos, any number. Back / Forward buttons, ← → keys, and a small thumbnail strip grouped by role.
- Middle: the real GLB, rotatable, with a model picker (rounds, lanes) and a Clay toggle for judging form without texture.
- Right: observations. Draw a rectangle on the photo and on the model, write the comment, send.
- Feedback is saved to `review/feedback/avatar-feedback-<timestamp>.json`, which agents read from disk.

## Run it (from the project root, on the machine that has the files)
1. Put review copies of models in `review/models/` (self-contained `.glb`). From a `.blend`:
   `Blender --background --factory-startup model.blend --python review/export_glb.py -- "$PWD/review/models/name.glb" [smile=1.0]`
   The exporter applies modifiers, sets shape keys, and flips any mesh that is wound inside-out (and says so).
2. Optional: `review/models/notes.json` maps file name to a one-line note; `"_default"` picks the model shown first.
3. Build the config: `python3 review/make_config.py "$PWD" "<title>" "<photo dir>=<group label>" [...]`
4. Start the server: `python3 review/review_server.py "$PWD" 8765` (binds 127.0.0.1 only, Python stdlib only).
5. Open `http://127.0.0.1:8765/review/avatar-review.html?config=review-config.json` in the Claude in-app browser.

## Agent mirror
- `GET /health` · `GET /feedback` (list saved files) · `POST /feedback` (save one review as JSON).
- Rectangles are normalized viewport coordinates with the saved camera; they are not 3D surface coordinates.

## Checks worth running before a review
- `review/check_normals.py` — signed volume per mesh; negative means inside-out. Offline renderers that draw
  both sides hide this; real-time viewers do not.

Without `?config=` the page still works standalone: upload photos and a GLB by hand, feedback downloads as JSON.
