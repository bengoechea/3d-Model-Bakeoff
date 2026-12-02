# Learnings ledger — lane-opus (sculptor, then orchestrator of lane-sonnet)

Format follows `_salvo/LEARNINGS.md`. Times are PT on 2026-12-02. Entries marked "belief" have no evidence on disk.

## As sculptor (own model, parked at c02)

### O01 · 15:40 · lane-opus
- **Tried:** sorting numeric-curve knots by height for `np.interp`. My knots were listed top-down, so z was decreasing.
- **Result:** `np.interp` with decreasing xp returned the end value everywhere, without warning.
  - c01 head width was ±0.061 m at every height, against the ±0.077 m intended.
  - After sorting (c02) the width was ±0.073 m at z=0.
  - The face-width (kx) curve, both lateral-falloff curves (ww, nw) and the neck/torso curves were all silently wrong.
- **Evidence:**
  - `data/cams_c01.json` vs `data/cams_c02.json`, "widths" field
  - fix in `scripts/build.py` `knots()`
  - `params/c02.json` note
- **Verdict:** WORKS as a fix (n=1). The bug class is real and silent.
- **Rule:** any script that interpolates hand-written curve points must sort them, or assert that xp increases. Dump a numeric cross-section table every build, so a wrong silhouette shows as a number before anyone looks at a render.

### O02 · 15:35 · lane-opus
- **Tried:** a projection self-check: Blender's `world_to_camera_view` vs my own numpy pinhole projection of the nose-tip landmark, per view.
- **Result:**
  - The first run disagreed by 46 px (front) and 101 px (profile-forest) on non-square crops.
  - Square crops (tv) agreed at 0.0 px, which isolated the error: Blender's lens shift is in units of the sensor-fit (horizontal) dimension, not the larger dimension.
  - After the fix, all four views were at 0.0 px.
- **Evidence:** `[build] ... projcheck` lines from the c00 and c01 runs; `scripts/build.py` `set_cam` (md = rx).
- **Verdict:** WORKS (n=4 views).
- **Rule:** every matched-camera pipeline asserts render-space vs own-projection agreement under 0.5 px before any overlay is trusted. Without that check, an overlay can be off by 100 px and still look plausible.

### O03 · 15:30 · lane-opus
- **Tried:** re-checking the manifest's historical front pins on a zoomed, gridded crop before using them.
- **Result:**
  - Eye pins sit about 2–3 px above the pupil centres.
  - The nose-tip pin sits low on a broad highlight.
  - mouth_corner_right sits at the seam end. mouth_corner_left may sit on the outer cheek crease rather than the seam end; still unresolved.
  - The front lip seam is a strong U: corners 25–38 px above the stomion, confirmed on the 4× grid zoom.
- **Evidence:** `renders/pincheck.jpg`, `renders/zoom_front_mouth.jpg`
- **Verdict:** UNCLEAR (n=1 photo). Pins are usable at a weight of 0.3–0.6, but mouth_corner_left is not trustworthy as a seam end.
- **Rule:** weight expression-sensitive pins low in camera fits. Never let them set yaw.

### O04 · 15:42 · lane-opus
- **Tried:** align-and-measure first, then build. I wrote a parametric radial-field head builder, a camera fit, a projection check and a contour metric before the first correction cycle.
- **Result:**
  - After about 14 min the pipeline worked: 4 matched views, about 1 s per build plus render, and metrics.
  - The model was only an uncorrected baseline (c02) when the role change arrived. No correction cycle was executed.
  - Time went on two pipeline bugs (O01, O02) and on writing about 450 lines up front.
- **Evidence:** `scripts/build.py`, `scripts/compose.py`, `renders/cycle_c02_composite.jpg`, `STATUS.json`.
- **Verdict:** UNCLEAR (n=1). The tooling is now reusable for review (O05). The sculpting speed was poor.
- **Rule:** when time-boxed, build the crudest editable head first and add measurement around it. Instrumentation pays off when it is reused, as it now is for reviewing.

### O05 · 15:40 · lane-opus
- **Tried:** checking the profile outline against an independent photo.
- **Result:** the midline was built from the profile-large trace. On profile-forest, a photo the profile was not built from, it landed within 1.3–2.1 px mean_abs per segment (forest crop at 2× scale, original px). That is about 1–1.5 mm at roughly 1400 px/m.
- **Evidence:** `data/metrics_c02.json`, profile-forest block.
- **Verdict:** WORKS (n=1 cross-check). Driving the sagittal midline directly from a traced profile transfers to a second profile.
- **Rule:** take the midline from the best profile trace. Validate it only on a profile it was not built from.

## As reviewer of handoff_01

### O06 · 15:50 · lane-opus
- **Tried:** comparing camera yaw from my own pinhole landmark fit with Sonnet's front camera.
- **Result:**
  - I fit 8 manifest pins on front-classroom: eyes weight 1, mouth 0.3, menton 0.3, yaw prior σ=10°. That gave yaw +3.3°, elevation +5.6°, roll 1.1°, RMS_w 6.2 px.
  - Sonnet's marker has yaw 13.6°.
  - The contour metric showed equal and opposite cheek errors, +56.5 px right and −30.6 px left. That is the signature of a rotation or offset, not a width error.
  - The opaque render looked visibly turned, so measurement and eye agreed.
- **Evidence:**
  - `[build] front-classroom cam` line, c02 run
  - `review/h01_contour_metrics.json`
  - `review/h01_matched_review.jpg`
  - `lanes/lane-sonnet/HANDOFF_01.json` cameras.front.ypr
- **Verdict:** WORKS as a diagnostic (n=1). Whether 3° is right is not yet verified on Sonnet's side.
- **Rule:**
  - Compare an independent camera fit before directing geometry.
  - Read left/right contour errors as a pair: equal and opposite means camera; same sign means width.

### O07 · 15:50 · lane-opus
- **Tried:** checking which handoff_01 measurements matched what I saw on the opaque renders.
- **Result:**
  - **Matched:** the nose-bridge deficit. profile-large was −13.4 px and profile-forest −5.9 px, the same sign in both photos, and the opaque profile does read as a small straight nose.
  - **Matched:** the front cheek pair (O06).
  - **Did not match:** profile-large forehead first third +27.7 px with no visible problem, and profile-forest disagrees. That reads as a hairline/lighting trace artefact or pitch, so I left it undirected.
  - **Not measured at all:** the worst visible defects. These were the horizontal stair-step banding, the pinched stalk neck and the smirk mouth. My metric only sees traced outlines; it is blind to interior surface quality and to regions without traces.
- **Evidence:** `review/h01_contour_metrics.json`, `review/h01_std_views.jpg`, `directives/D01.md`.
- **Verdict:** contour metrics WORK for outline errors confirmed in two photos (n=2 items). They DO NOT WORK as a likeness score (n=3 large defects unmeasured).
- **Rule:**
  - Trust a contour error only when two photos agree on its sign.
  - Rank by the opaque std views first, then use metrics as acceptance checks.

### O08 · 15:50 · lane-opus (belief)
- **Tried:** limiting D01 to 5 items, each with a numeric acceptance check and a "must not change" field.
- **Result:** not yet known. Sonnet is executing it.
- **Evidence:** `directives/D01.md` only.
- **Verdict:** belief, n=0.
- **Rule:** grade in round 02 whether numeric checks made the items executable, compared with the purely visual checks in D01-2 and D01-4.

## Round 02 verification (15:51 PT)

### O09 · 15:51 PT · lane-opus
- **Tried:** D01 instruction kinds, graded against the h02 renders.
- **Result:**
  - Numeric, single-artefact checks were executed exactly. D01-3 dorsum: −13.4 → −3.7 px and −5.9 → −2.4 px. The D01-1 camera: yaw 13.6° → 0.5°.
  - The visual-only checks came back partial: D01-2 banding remains on the face; D01-4 neck is still a bottle.
  - D01-5 met its numbers (Sonnet's corner residuals) but missed the look: the opaque mouth is a grimace with thick lips.
- **Evidence:** review/h02_contour_metrics.json, review/h02_std_views.jpg, review/h02_face_detail.jpg, lane-sonnet/responses/R01.md.
- **Verdict:** WORKS for numeric outline items (n=2); DOES NOT WORK alone for surface-quality items (n=3 partial).
- **Rule:** pair every numeric check with a named-view "no X visible" clause. Name the realistic tool route when a tool limit is likely.

### O10 · 15:51 PT · lane-opus
- **Tried:** my cheek-contour acceptance check (D01-1).
- **Result:**
  - The check measured the ear and skull silhouette, not the face edge. Values went 56.5/−30.6 → 9.1/23.6, and 23.6 is the same sign, so it is an offset rather than a width error.
  - Sonnet's dispute was correct about what the check measured.
  - The worker found the root cause I had missed: its front nose and subnasale pins were mis-marked by about 30 px, and the camera fit absorbed that into yaw.
- **Evidence:** lane-sonnet/responses/R01.md (D01-1); review/h02_matched_review.jpg (red edge on the ear).
- **Verdict:** my check DID NOT WORK as worded (n=1). The underlying defect, face narrower than skull, is real.
- **Rule:**
  - Before using an alpha-edge metric, look at where the red edge actually runs.
  - Hide occluded parts (the ears, under hair in the photo) in metric renders.
  - Ask workers to diff their pins against the manifest before any camera fit.

### O11 · 15:51 PT · lane-opus
- **Tried:** checking which measurements predicted visible likeness.
- **Result:**
  - **Predicted it:** profile nose-bridge values in both photos. The improvement was visible.
  - **Did not predict it:**
    - Cheek alpha distance: confounded by the ears.
    - Smile corner residuals: the numbers passed while the opaque mouth still looked wrong.
    - Profile-large forehead third: +29 px across rounds, never visible. Probably the hairline. I have left it unused for two rounds.
- **Evidence:** h01 vs h02 contour metrics; h02_face_detail.jpg.
- **Verdict:** outline metrics on traced midline profiles WORK (n=3 segments); landmark residuals for expression features DO NOT predict the look (n=1).
- **Rule:** mouth and eye items need a face-detail opaque crop beside the photo as the check, not landmark residuals alone.

### O12 · 15:51 PT · lane-opus
- **One thing to do differently:**
  - Build the face-detail crop (photo | opaque model at the same crop) from round 1 onward. It was the most informative image this round and costs one PIL call.
  - Give workers my pin set, rather than letting each lane hand-mark its own.
- **Evidence:** review/h02_face_detail.jpg.
- **Verdict:** belief, n=1.
- **Rule:** the review script emits the face-detail crop by default from round 03.

### Correction to O06 (15:51 PT)
- The yaw diagnosis stands. The read "equal and opposite cheek errors mean camera" was right in h01.
- In h02 the cheek pair was same-signed for a different reason: the edge was the ear and skull (O10). The pair rule holds only when the edge is the feature.
