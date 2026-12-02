# Learnings ledger — Feynman 3D bakeoff

Purpose: know what works. Every orchestrator (the top session, and any lane acting as orchestrator)
accounts for learnings here or in its own ledger file. A learning without evidence is a belief and
must be labelled as one.

## Entry format
- **id** · date/time · who recorded it
- **What was tried** (one line)
- **Result** (what happened, with numbers and their units/crop size)
- **Evidence** (file path, hash, or command output — something on disk)
- **Verdict**: WORKS / DOES NOT WORK / UNCLEAR, and how many observations it rests on (n=)
- **Rule for next time** (one line someone can act on)

Ledger files (distinct writers, no shared file):
- `_salvo/LEARNINGS.md` — top session; also the consolidated copy at the end.
- `_salvo/lanes/lane-opus/LEARNINGS_opus.md` — Opus as orchestrator, appended every round.
- Workers add a "Technique notes" section to each `responses/RNN.md`; the orchestrator promotes what holds.

---

## Entries (top session)

### L01 · 2026-12-02 15:18 PT · top session
- Tried: live Blender via its MCP server vs headless Blender started from a shell.
- Result: two MCP calls timed out at 140 s with no code executed; headless Blender 4.5.1 rendered and saved in 1.2 s.
- Evidence: `_salvo/probe/` (probe.py, probe.png, probe.blend); no `_salvo` dir existed after the MCP calls.
- Verdict: headless WORKS (n=1 probe, then every lane run since). Live MCP DOES NOT WORK today (n=2); cause not diagnosed — several agent servers were attached to the one window.
- Rule: give each lane its own headless Blender; never share the live window across agents.

### L02 · 15:25 PT · top session
- Tried: Haiku as a sole sculptor on the full prompt.
- Result: finished in 4.4 min, 167k tokens, 52 tool calls. Did exactly the minimum 6 geometry cycles, front view only, no numeric errors, no held-out overlays. Output is an egg-shaped face with a hair shell and a detached neck.
- Evidence: `lanes/lane-haiku/renders/verify_v1_compare.jpg`, `RECEIPT.md`; GLB sha256 7edbe503…c2237 re-hashed.
- Verdict: DOES NOT WORK as sculptor (n=1). Its self-report was accurate, so honesty held even where skill did not.
- Rule: do not give Haiku the judgment-heavy build; test it on mechanical work (hashing, compositing, re-rendering).

### L03 · 15:38 PT · top session
- Tried: Sonnet as sole sculptor, build-first then refine.
- Result: 8 geometry cycles + smoothing in 21 min, 270k tokens, 95 tool calls. Matched cameras for all four fitting photos, landmark residual script, smile and jaw shape keys. Opaque clay is a real head but blocky, with placeholder eyes and mouth.
- Evidence: `lanes/lane-sonnet/HANDOFF_01.json` (blend sha256 6a9aa778…db7a, re-hashed), `renders/h01_front_claycomp.jpg`.
- Verdict: UNCLEAR (n=1) — strong on process and alignment, not yet a likeness.
- Rule: Sonnet can carry the hands-on work; it needs an outside eye on the opaque surface.

### L04 · 15:38 PT · top session
- Tried: judging fit by landmark overlay.
- Result: Sonnet's landmarks sit close to the photo's while the solid surface between them is plainly wrong.
- Evidence: `lanes/lane-sonnet/renders/h01_front_claycomp.jpg` (third panel vs second panel).
- Verdict: overlay agreement DOES NOT establish likeness (n=1 here; matches the packet's own lesson from the previous model).
- Rule: every acceptance check is made on the opaque model-only render; overlays are alignment evidence only.

### L05 · 15:35 PT · top session
- Tried: tracking lane progress through a self-reported STATUS.json.
- Result: Fable and Opus left it stale for 9–14 min while actively working; Sonnet and Haiku kept it current.
- Evidence: STATUS.json `updated` fields vs newest file times at the 15:32 and 15:35 checks.
- Verdict: self-reported status DOES NOT WORK alone (n=2 of 4 lanes stale).
- Rule: read newest-file times as the progress signal; better, have the render script write the status line itself.

### L06 · 15:35 PT · top session
- Tried: align-and-measure first (Opus, Fable) vs build first (Sonnet).
- Result: Opus reached its first model at ~13 min, Fable had none at 12 min; Sonnet was on geometry cycle 7 by then.
- Evidence: file times in each lane dir.
- Verdict: UNCLEAR (n=1 each) — speed favours build-first, but the align-first models were never finished, so quality was not compared.
- Rule: not settled; do not cite as a finding.

### L07 · 15:25 PT · top session
- Tried: stating the budget as a minimum cycle count ("minimum 6").
- Result: the weakest lane did exactly 6 and stopped.
- Evidence: `lanes/lane-haiku/ITERATIONS.md`.
- Verdict: belief, n=1 — a count floor may be read as a target.
- Rule: express budgets as acceptance checks that must pass, with the count only as a cap.

### L08 · 15:37 PT · top session
- Tried: steering running lanes with one shared addendum file plus a short pointer message.
- Result: both lanes switched roles within about a minute; Sonnet produced a hashed handoff, Opus parked its model.
- Evidence: `ADDENDUM_01.md`, `lanes/lane-sonnet/HANDOFF_01.json`, Opus STATUS.json at 23:36:43Z.
- Verdict: WORKS (n=1 change, 2 lanes).
- Rule: rules live in one file; messages carry only the pointer and the immediate next step.

### L09 · 15:38 PT · top session
- Tried: handoff by marker file carrying the snapshot's sha256.
- Result: the hash in the marker matched an independent re-hash.
- Evidence: `HANDOFF_01.json` vs `sha256sum handoff_01.blend`.
- Verdict: WORKS (n=1).
- Rule: no lane reads another's model without a marker and a hash check.

### L10 · 15:47 PT · top session
- Tried: steering a running lane with a queued message while it was close to finishing.
- Result: Opus ended its turn without reading the learnings message; D01 shipped without the "Applied from learnings" note and without a ledger file. Resent on resume.
- Evidence: harness notice "ended without reading 1 of your messages"; `lanes/lane-opus/LEARNINGS_opus.md` absent at 15:47.
- Verdict: mid-flight steering DOES NOT reliably land near a lane's finish (n=1).
- Rule: after any steering message, check the lane's next output for the change; resend on resume if missing.

### L11 · 15:47 PT · top session
- Tried: Opus as orchestrator reviewing Sonnet's handoff with its own independent alignment.
- Result: Opus's first-ranked finding was a camera disagreement, not geometry: Sonnet fitted the front photo at 13.6° yaw, Opus's landmark fit gives about 3° (cheek outlines off +56/−31 px, Opus's crop). Every D01 item carries a measured acceptance check. Cost of Opus to this point: 229k tokens, 50 tool calls, 23 min (includes its parked sculpting).
- Evidence: `lanes/lane-opus/directives/D01.md`, `lanes/lane-opus/work/h01_contour_metrics.json`.
- Verdict: UNCLEAR until round 02 shows which yaw the evidence supports (n=1). If Opus is right, a second independent alignment caught an error the builder's own residuals hid.
- Rule: pending; revisit after Sonnet's R01.

### L12 · 23:45Z machine clock (15:45 PT) · top session
- Tried: stamping ledger entries and directives with times from memory.
- Result: stamps drifted. Entries L10–L11 say 15:47 PT but the machine clock was about 15:44; Opus stamped entries 15:50–15:52 PT when the machine clock read 15:45.
- Evidence: `date -u` output at this write vs the stamps in L10, L11 and `lanes/lane-opus/LEARNINGS_opus.md`.
- Verdict: remembered timestamps DO NOT WORK as receipts (n=3 writers). Correction: treat L01–L11 times as approximate to ±5 min.
- Rule: every stamp comes from `date` on the machine at write time.

### L13 · 15:54 PT (machine clock) · top session
- Tried: loading the builder's model as a GLB in a real-time viewer (the Avatar Review tool) instead of trusting its own renders.
- Result: Sonnet's skin mesh was wound inside-out. Signed volume of Skin_HeadBust in handoff_02.blend is -0.006905; ears and eyes are positive. Eleven build cycles and two orchestrator reviews never saw it, because Blender's Workbench renders both sides of a face.
- Evidence: `review/check_normals.py` output on `lanes/lane-sonnet/handoff_02.blend`; first viewer screenshot showed the inside of the head with eyeballs floating in it.
- Verdict: reviewing the exported asset in an independent viewer WORKS as a defect check (n=1). Renders from the authoring tool alone DO NOT establish that the deliverable is sound.
- Rule: every handoff is opened as a GLB in a back-face-culling viewer, and `signed volume > 0` per mesh is an export gate.

### L14 · 15:54 PT (machine clock) · top session — resolves L11
- Tried: Opus's independent camera fit against the builder's own (D01-1).
- Result: Sonnet tested it and agreed. Its nose pin was about 30 px off the manifest value, and the fit had absorbed that as 13.6 degrees of yaw; corrected yaw is 0.7 degrees. Opus then verified camera and nose bridge as fixed, banding, neck and smile as partial, and conceded that its own cheek check had measured ears and skull.
- Evidence: `lanes/lane-sonnet/responses/R01.md`, `lanes/lane-opus/directives/D02.md`, `lanes/lane-opus/LEARNINGS_opus.md` O09-O12.
- Verdict: a second, independent alignment by the orchestrator WORKS for catching camera errors (n=1). The worker's right to dispute also WORKS: it removed a bad acceptance check (n=1).
- Rule: the orchestrator fits its own cameras before issuing geometry orders; disputes are ruled on evidence, in writing.

### L15 · 15:54 PT (machine clock) · top session (from Opus O-series, round 02)
- Tried: acceptance checks that were numbers only.
- Result: numbers passed while the opaque mouth still looked wrong.
- Evidence: Opus's round-02 verification in `lanes/lane-opus/LEARNINGS_opus.md`.
- Verdict: numeric-only checks DO NOT WORK for likeness (n=1).
- Rule: every numeric check carries a named-view visual clause beside it.
