# Salvo preamble — Feynman 3D bakeoff, wave 1 (2026-12-02)

You are one lane in a bakeoff. Four lanes get the identical prompt and tools; each builds its own
model in its own directory. Your lane name is in your brief; call it <LANE> below.
Read `_salvo/BAKEOFF_PROMPT.md` next — that is the task. This file is the environment and the rules.

## Paths (two spellings of the same folder)
- Mac path (Blender, Desktop Commander, device_stage_files):
  ROOT = /Users/kenbengoetxea/Project Management/Core-Functions/3D-Model-Bakeoff
- device_bash path (Linux VM, file reading/writing only, no Blender):
  $HOME/mnt/3D-Model-Bakeoff
- Packet (READ-ONLY, never modify): ROOT/Feynman 3D Rebuild Baton
- Your lane dir (the ONLY place you write): ROOT/_salvo/lanes/<LANE>

## Tools (load with ToolSearch "select:..." in one call)
- mcp__remote-devices__device_bash — read packet docs, write your scripts (heredoc) into your lane dir.
- mcp__remote-devices__Desktop_Commander__start_process (+ read_process_output) — run things on the Mac.
- mcp__remote-devices__device_stage_files — copy an image to the container, then view it with Read at
  /mnt/user-data/uploads/3D-Model-Bakeoff/<path relative to ROOT>.
- Blender 4.5.1 LTS, headless, proven working:
  /Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup [file.blend] --python script.py
  Bundled Python 3.11 has numpy, scipy, PIL (no cv2). Host `python3` has cv2 4.12, numpy, PIL for
  alignment/measurement/compositing. Render with engine 'BLENDER_WORKBENCH' (clay) or 'BLENDER_EEVEE_NEXT'.
- Do NOT use the mcp__remote-devices__Blender__* tools: the live Blender window is shared with other
  agents and its server is not answering. Headless only.
- Geometry capabilities you really have: bmesh/numpy vertex edits, modifiers (subsurf, mirror, shrinkwrap,
  lattice, displace), shape keys, sculpt-like falloff deformations you script yourself, curves/particles
  for hair, materials, cameras, lights. No interactive sculpt brushes. Say so where it limits you.

## Hard rules
1. Write only inside your lane dir. Do not read or write other lanes' dirs. Do not touch the packet.
2. Local only: no downloads, no pip/brew installs, no web image search, no hosted generators
   (no Higgsfield, no image-to-3D services), no base-mesh downloads. Model de novo from Blender primitives.
   The photos are third-party private reference — they do not leave this machine/session.
3. Held-out split. Fit ONLY on `01-fitting-photos/` (+ `04-art-direction/` for era, hair, clothes; anatomy
   from photos, not the painting). Do NOT open `02-reserved-review-photos/` or `03-supplemental-photos/`
   until you have exported `candidate_v1.glb` and written its sha256 into RECEIPT.md. After that, open
   them, compare, and if you revise, save additively as v2 (never overwrite v1).
4. Target look: mature classroom Feynman, roughly sixties; front-classroom.png is the primary likeness
   and smile reference. Read the packet's `START HERE.md`, `Build and Review Brief.md`, and
   `Lessons from the Previous Model.md` (short). `Reference Manifest.json` is 113 KB — query the fields
   you need with python, never cat it whole. Its historical pixel marks must be re-checked before reuse.
5. No deleting (rm fails in this VM). Version filenames instead; unique name per cycle
   (e.g. cycle_03_front.jpg) so staged copies are never stale.
6. Machine is shared and busy: no Cycles, renders ≤1024 px, mesh ≤200k triangles, each Blender run <60 s.

## Token economy (quality floor stays)
- Per cycle, build ONE composite on the host (photo crop | model-only render | 50% overlay or edge
  overlay, ≤1400 px wide, JPEG) and view that, instead of staging many separate images.
- Measure with code first (landmark distances, silhouette IoU/edge distance in stated crop pixels);
  look at images to check that the measurement means what you think.
- Keep scripts parameterised and re-run them; do not re-type whole scripts each cycle.
- Judge likeness on the OPAQUE model-only render. A blended overlay can flatter a wrong mesh.

## Budget and stopping
- Minimum 6 executed correction cycles on clay geometry; up to 14. Then clay checkpoint
  (`clay_checkpoint.blend`), then hair/shirt/materials (≤4 cycles), then freeze v1, then held-out
  review and at most 3 additive v2 cycles. Stop earlier only per the prompt's stopping conditions,
  and say which one applied.

## What you write in your lane dir
- `STATUS.json` after every cycle: {"lane","phase","cycle","last_result","updated"} — the orchestrator
  reads this for status, so keep it current.
- `ITERATIONS.md` — the prompt's iteration record, one short block per cycle, with before/after
  composite filenames and any numbers WITH crop dimensions.
- `scripts/`, `renders/` (per-cycle composites, final model-only clay + textured: front, three-quarter,
  both profiles, plus matched overlays for each photo used), `candidate_v1.blend`, `candidate_v1.glb`
  (and v2 if made), `clay_checkpoint.blend`.
- `RECEIPT.md`: sha256 of each GLB (computed, not recalled), units/axes, parts, triangle count,
  per-view camera (focal length, position, rotation), fit vs held-out photos, feature errors with crop
  size, inferred/unseen regions, tool limitations, remaining misses ranked.

## Verification floor (not negotiable)
- Every number in RECEIPT.md is read back from a file or command output immediately before you write it.
- Reopen the exported GLB in a fresh Blender run and render from it; the final renders come from the GLB.
- Declare what you abandoned or reverted. Do not claim a match the renders do not show.

## What you return to the orchestrator (≤200 words, no image dumps)
status (complete / stopped-budget / blocked + reason) · cycles executed (clay, surface, v2) ·
GLB path + sha256 · triangle count · top 3 remaining misses · tool limitations hit · what you abandoned.
