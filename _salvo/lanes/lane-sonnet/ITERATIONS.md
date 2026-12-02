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

## Cycle 3 (c03) - nose tip / chin / lips
Mismatch (geometry): nose tip ~2.3 mm too high in 3 views (residual dy +2.4/+2.3/+1.9 mm), pogonion 3.5 mm too low, seam 2-4 mm too forward, brows 3-6 mm high.
Operation: NOSE_F/NOSE_WX tables shifted 2.3 mm down, pogonion bump moved up 3.5 mm and amplified 4->5.5 mm, F at stomion reduced 2 mm, brow_ridge path lowered a further 2.5 mm, chin W +3 mm.
Result: improved (profile_large mean err 9.5->8.0 orig px, forest 7.4->6.7). Decision: keep.

## Cycle 4 (c04) - ears, orbits, skull width
Mismatch (geometry): ears were detached flat discs 18 mm off the head; skull behind the face was pinched by the narrowed cheek table; orbit/brow too shallow.
Operation: new parametric ear mesh (helix rim + concha) attached at the skull half-width; added skull half-width column Ws blended to the back half of each section; orbit amp -4.5->-6 mm, brow amp 3.5->4.8 mm; lid crease and crow's-feet grooves added.
Result: improved (ear reads as an ear in profile_forest comp). Hair hides the ear in front/tv so no photo constraint beyond lobe height. Decision: keep.

## Cycle 5 (c05) - asymmetric smile as shape key
Mismatch (expression): neutral mouth cannot reach the photographed smile (front dimple residuals up to 22.7 mm vertical).
Operation: added shape keys 'smile' (parabolic corner lift, right corner 15.5 mm / left 9.5 mm, cheek bunch, lower-lid raise, outer crease grooves) and 'jaw_open'; smile landmarks tracked per vertex; front fitted at smile=1.0, tv 0.7, profiles 0.5.
Result: improved: front dimple err 47/14 -> 7/10 orig px (crop 500x540). Decision: keep.

## Cycle 6 (c06) - lip-complex height, chin, jaw width, ear height, neck taper
Mismatch (geometry): seam 3-6 mm too low in 3 photos, menton 3-4.5 mm too high, jaw/cheek rows 510-660 narrower than the photo by 10-30 px (orig px), earlobe 5.7 mm low.
Operation: shifted lip complex up 3 mm, lowered chin bottom 3.7 mm, widened W at z=-0.045..-0.088 by 2-4 mm, ear z +5 mm, smoothed neck/trapezius table.
Result: improved: mean landmark err front 15.3->9.6, large 10.6->8.9, forest 7.0->5.9, tv 4.0->3.3 (orig px). Decision: keep.

## Round 01 (D01) - items D01-1..D01-5, snapshot handoff_02.blend
- D01-1 (camera): front pins corrected to manifest values; yaw 13.6->0.7 deg; geometry fitted under old yaw re-checked, no narrowing kept beyond a revert. Cheek metric disputed (skull/ear silhouette). Keep.
- D01-2 (geometry): z-smoothing of section tables; banding gone in std views (review/h02_std_strip.jpg). Keep.
- D01-3 (geometry): NOSE_F dorsum +4 mm; bridge_to_tip large -13.4->-3.7 px, forest -5.9->-2.4 px (crop = orig px). Keep.
- D01-4 (geometry): neck widened/deepened, under-chin reshaped; neck/jaw width ratio 1.06; hourglass reduced not removed. Keep.
- D01-5 (expression): smile key reshaped (x-scale + parabola lift); corners within ~6 px of pins at 1.6x crop; neutral lip lift tried and reverted. Keep.
