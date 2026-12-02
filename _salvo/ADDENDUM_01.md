# Addendum 01 — structure change by Ken, 2026-12-02 15:35 PT

The bakeoff is no longer four independent sculptors. From now on:

- **lane-opus = orchestrator.** It stops sculpting its own model (files stay). It directs and checks lane-sonnet.
- **lane-sonnet = worker.** It keeps its model and does all hands-on Blender work on it.
- lane-haiku is finished. lane-fable is cancelled; a fresh Fable agent will review Sonnet's frozen export at the end.
- Everything in PREAMBLE.md and BAKEOFF_PROMPT.md still applies unless changed here.

## Read/write rules (replaces "do not read other lanes")
- Opus may READ anything in `lanes/lane-sonnet/`. Opus WRITES only in `lanes/lane-opus/`.
- Sonnet may READ `lanes/lane-opus/directives/`. Sonnet WRITES only in `lanes/lane-sonnet/`.
- Never read a model file the other lane is still writing. Read only files named in a handoff marker,
  and check the sha256 in the marker before trusting the file.

## The round loop (rounds numbered 01, 02, ...; at most 4 rounds before freeze)
1. **Sonnet hands off.** Saves a snapshot `handoff_NN.blend`, renders opaque model-only clay views
   (front, three-quarter, both profiles, plus its matched-camera views for each fitting photo), then writes
   `lanes/lane-sonnet/HANDOFF_NN.json`: {"round", "blend", "sha256", "renders":[...], "cameras": per-photo
   camera params, "notes"}. Then it stops and returns the marker path.
2. **Opus reviews and directs.** Reads the marker, verifies the hash, inspects the opaque renders against the
   fitting photos, and measures with its own scripts where it can (outputs in lane-opus). Writes
   `lanes/lane-opus/directives/DNN.md`: at most 5 corrections, ranked by effect on likeness. Each item has:
   id (DNN-k) · region · direction and rough magnitude · which photo/view shows it · cause class
   (geometry / camera / expression / hair / material) · acceptance check (what must be seen or measured
   to count as fixed) · what must NOT change. Opus also states what it verified from the previous round:
   per item fixed / partial / not fixed / worsened, from its own look at the new renders, not from
   Sonnet's say-so. Then it stops and returns the directive path.
3. **Sonnet executes.** Every item gets a real edit plus verification render, or a written dispute with
   evidence (e.g. the edit breaks another view), or a named tool limitation. Records each in ITERATIONS.md
   tagged with the item id, writes `lanes/lane-sonnet/responses/RNN.md`, then goes to step 1 for the next round.
4. **Opus decides the stop.** When no directive would meaningfully improve the opaque model, or after round 4,
   Opus writes `directives/FREEZE.md` saying which stopping condition applies. Sonnet then finishes hair,
   shirt and materials if not done, exports and hashes `candidate_v1.glb`, and only then are the reserved
   and supplemental photos opened (by both lanes).

## Division of judgment
- Opus owns: what to fix next, whether a fix landed, when to stop. Opus does not edit Sonnet's files.
- Sonnet owns: how to implement an edit, and the right to dispute an item with evidence.
- The orchestrating session relays "your turn" between the two; keep returns to it under 80 words.
