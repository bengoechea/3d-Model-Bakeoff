# Receipt: lane-haiku, candidate_v1 (frozen before opening reserved photos)

## Files
- candidate_v1.glb: sha256 7edbe50323bd62f8e2a83fbf6e06679696261cd9f0b245c2e3a941eca46c2237 (computed with shasum -a 256, read back after reopening in a fresh Blender run; hash unchanged)
- candidate_v1.glb triangles: 24920 (build report and fresh-import count agree)
- candidate_v1_model.blend (editable scene), clay_checkpoint.blend (cycle 6, neutral head+neck+torso, no hair)
- Units: metres, Z up, face toward -Y. Eye midpoint at origin. Head dims read back from GLB: X 0.1257, Y 0.1946, Z 0.1926.
- Parts: Head (subsurf level 1 applied, 64x40 UV sphere base), Neck (cylinder), Torso (sphere), Hair (shell with face window). Clay material; hair material grey. No textures, eyes, teeth, or rig.
- Licences/bases: no external base mesh. Built de novo from Blender primitives (Blender 4.5.1 LTS, bundled factory-startup). No downloads.

## Front camera (matched to 01-fitting-photos/front-classroom.png at half res, 780x1076)
- Orthographic, ortho_scale 0.7618 (1076 px x 0.000708 m/px), location (0.00566, -5.0, -0.2296), rotation (90, 0, 0) deg.
- Mapping: render px = photo px / 2. Eye midpoint at render px (382, 213.5) maps to origin.
- Not a perspective solve. Focal length not estimated; orthographic chosen for clay.

## Fit (fitting photos only, cycles 1 to 6 clay)
- Cycle 1 measured against photo: head about 30 percent too wide at cheek level, chin about 1.5 cm low, eyes too far apart, neck too thick. Fixed in cycle 2.
- Cycle 3: nose tip and bridge strengthened. Cycle 4 added nasolabial and cheek hollows, which left a nostril pit. Cycle 5 removed the pit. Cycle 6 added paired lip-seam bumps (marginal change).
- Hair cycles 7 to 9 (cap 4): closed shell covered the face, then a face window was cut, then the front-half shell below the hairline was removed.
- Measured numbers: none. Alignment was judged visually on composites (photo | model-only | overlay). I did not compute landmark or IoU errors, so no crop-pixel error figures are reported.

## Held-out review (after freeze)
- 02-reserved-review-photos/threequarter-classroom.jpg: opened. Head turned well away from the front camera, so no matched overlay was made. Not evaluated.
- 02-reserved-review-photos/lecture-hall-profile.png: opened. Profile pose with raised hands, no matched camera. Not evaluated.
- No v2 revisions made.

## Unseen or inferred
- Whole back and sides of skull (no rear or full-left photo in fitting set). Shell hair is a sphere, not a measured groom.
- Ears: not modelled (hair covers them in front view; no ear geometry added).
- Neutral expression: the model is a neutral-ish clay, not the classroom smile. Smile not fitted.
- Shirt: torso is a sphere primitive, no collar or buttons.

## Remaining misses (ranked)
1. Likeness of features (eyes, cheeks, lips, jaw) is coarse: displacement bumps on a sphere, not a sculpt. Skin and eye detail absent.
2. Hair silhouette is a rounded shell, not the mop shape or parting in the photo.
3. Smile and expression (lip corners, dimples) not modelled.
4. Torso/shirt and neck are primitives; not matched to photo collar.
5. Side/profile anatomy not checked against any matched profile view.

## Tool limitations
- No interactive sculpt brushes; all geometry edits are scripted bump displacements (sigma, displacement vector).
- Blender Workbench render only (no Cycles, per preamble budget).
- No camera solve (phase correlation, SIFT, ECC) run; alignment is a fixed analytic mapping.
- Landmark positions are my visual reads, not an automated detector.

## Abandoned or reverted
- Hair cycle 7 (closed shell): reverted, replaced by face window in cycle 8 and front cut in cycle 9.
- Cycle 4 nasolabial placement: reverted/moved in cycle 5 due to nostril pit.
