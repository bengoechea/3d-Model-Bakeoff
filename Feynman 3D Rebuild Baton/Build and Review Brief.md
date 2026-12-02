# Build and review brief

## The look

Use Feynman’s mature, animated classroom look, roughly in his sixties. The classroom front is the primary likeness and expression reference. Capture the connected forehead-to-throat silhouette, cheek and jaw proportions, eye shape and aperture, and how the smile pulls unevenly into the cheeks. Match the relationship of nose, philtrum, lip contact and chin. Use wavy, asymmetric, collar-length hair with grey and an open-collar white shirt. Match the flow, parting and coverage on each side. Aim the eyes toward the camera in a neutral presentation when the chosen reference permits it.

Use the painting in 04-art-direction for era, hair and clothing. Measure anatomy from photographs. Hair hides both ear tips in the frontal classroom photo. Distinguish skin, ears, hair and camera effects when evaluating width. Full left profile, a neutral frontal photo of the right era, and rear coverage are missing. Document estimates for unseen anatomy and neutral expression.

## Fit and review photos

| View | Role |
|---|---|
| front-classroom | Primary frontal likeness and smile. Hair hides both ears. |
| profile-forest | Right near-profile, usable forehead-to-throat silhouette. Jaw open. |
| profile-large | Near-true right profile, visible bone structure only. Different expression and lighting. |
| tv-threequarter-left-1983 | Complementary left cheek and ear. Finger hides the underside of the chin. |
| threequarter-classroom | Reserved for review. Similar session to the front. Much of the difference is head tilt. |
| lecture-hall-profile | Reserved for review. Small, glasses, shadow, and high camera. Visible profile structure only. |

Use the two supplemental photos for post-freeze cross-checks, within their occlusions and age differences. The historic workflow already used the review photos. Keeping them reserved during this new run tests transfer within this run. An independent acquisition-level test requires an additional approved photo.

## Build sequence

1. **Align before sculpting.** Keep photos and crops fixed and record them. Fit camera orientation, focal length or its plausible range, and expression per photo. Once a provisional render exists, try phase correlation, feature matching with outlier rejection (SIFT and RANSAC), and enhanced correlation (ECC). Compare these with landmark alignment and score candidates on the same independently marked visible points. Track failures and uncertainty. Apply the chosen projection to the render. Reproject the 3D model when changing viewing angle.
2. **Fit neutral geometry in clay.** Resolve eye shape and spacing, cheek width, temples, nose depth, chin and jaw volume, and the underside of the chin together. Use visible anatomical correspondences and outlines. Separate the head from the hair silhouette, skin colour and cast shadows. Check the bust from front, three-quarter and both profiles. Record inferred regions.
3. **Fit the smile as an expression.** Mark the contact seam between the lips, the ends of that seam and the outer dimples as distinct features. Check absolute mouth placement and relative left/right lift separately. Keep neutral anatomy and jaw motion available. Judge the smile with the opaque model visible.
4. **Finish surface and groom.** Add skin and age detail, eye materials, asymmetrical hair and clothes after the clay checkpoint. Keep cast shadows out of the colour map where feasible. Preserve correct-looking silhouette on head turn.
5. **Freeze and inspect.** Hash the first export before opening the two reserved views. Save revisions additively if later review informs another pass. Reopen the exact exported GLB and compare it to the known crops using its actual geometry.

## Return

- Editable Blender or native scene and standalone GLB with embedded resources. Record units, axes, parts, triangle counts, dependencies, and the licenses and versions of any base or generator you used.
- Neutral clay and textured model-only renders from front, three-quarter and profile. Include the asymmetric smile. Add a head-turn check to show depth.
- Five matched photo overlays and corresponding model-only views, using front classroom, three-quarter classroom, forest profile, close-up profile and lecture hall. Match crop, camera, and reference pose across each comparison.
- A short receipt with file hash, per-view camera and pose, held-out split, visible feature errors, remaining differences and unsupported assumptions. If rigged, show blink, lip closure, jaw opening, and teeth clearance. A static likeness is an acceptable first checkpoint. Label the remaining rigging work.
- Keep the old project and all originals intact. Start local. Any host that needs photos or licensed input requires its own authorization.

**Review priority:** judge likeness first in untextured views and then on the fully opaque export. Inspect cheeks, eyes and the jaw in isolation. Treat overlays as alignment evidence and let Ken review the likeness.
