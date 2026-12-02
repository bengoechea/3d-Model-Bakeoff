# lane-sonnet iteration record (Feynman 3D bakeoff)
Method: de novo loft head+bust in numpy -> Blender (scripts/build_head.py, params.py). Orthographic (weak-perspective) cameras solved per photo
by least squares on hand-marked landmarks (scripts/photos.json) with soft angle priors. Residuals in mm are (photo - model) in the model scale
(crop scale k stated per photo in photos.json: front 1.6x of a 500x540 orig crop, profile_large 1.4x of 640x620, profile_forest 2.4x of 360x360, tv 2.8x of 330x340).
Neutral clay is fitted first; the smile is a separate shape key (later cycles). Cycle composites: renders/cNN_<view>_comp.jpg = photo | model-only | edge overlay.

## Cycle 0 (baseline, c00)
Mismatch: none measured yet. Mean landmark err (orig px): front 15.7, profile_large 19.4, forest 10.1, tv 4.2. Camera fits drifted (pitch 16 deg front) because geometry was off. Decision: refit landmark definitions (eye centre, menton at table point), downweight smile dimples.

## Cycle 1 (c01) - landmark definitions + lip/chin depth + brows + eye aperture
Mismatch (geometry): profile lips/chin 6-9 mm too far forward (residuals seam -9.5/-8.5 mm), brows 3-8 mm too high, eye aperture too tall; camera pitch drifted to 16 deg because of it.
Operation: edited SECT table (F at stomion/lower lip/sulcus/pogonion/menton reduced 3-5 mm), brow_ridge path lowered 5 mm, eye aperture b 6.2->5.2 mm, eyeball recessed 2 mm; refit cameras.
Result: improved. Mean landmark err (orig px) profile_large 19.4->9.5, forest 10.1->7.4; pitch 16->7 deg. Decision: keep.

## Cycle 2 (c02) - face width
Mismatch (geometry): model face 68 px (=27 mm, orig-px crop 500x540 front) wider than the photographed skin edges at cheek rows y=460/510/560 (rows hand-marked in photos.json).
Operation: SECT half-width W lowered at z=0..-0.064 (e.g. z=-0.020: 66->54.5 mm), cheek features moved inward 4 mm.
Result: improved: summed edge excess at row 460 68 -> 28 px. Decision: keep (further 3 mm trim in cycle 3).

