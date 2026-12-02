# Iteration record (lane-haiku)

Cycle 1 (clay): observed head ~30% too wide at cheek, chin ~1.5 cm low, eyes too far apart, neck too thick. Cause: geometry. Op: build_head.py params_v1. Before/after: cycle_01_compare.jpg. Result: baseline. Decision: keep as base.

Cycle 2 (clay): fixed width (rx 0.072 to 0.063), chin (bottom_squash 0.88 to 0.72), eye spacing (x 0.031 to 0.028), neck radius 0.055 to 0.045. Before/after: cycle_01 to cycle_02_compare.jpg. Result: improved. Keep.

Cycle 3 (clay): nose tip, bridge, nostril width, brow ridge. Cause: geometry (nose reading weak). Result: nose reads better. Keep. cycle_03_compare.jpg.

Cycle 4 (clay): added nasolabial and lower cheek hollows. Result: introduced a sharp pit beside the nostril. Decision: revise.

Cycle 5 (clay): nasolabial moved outward and shallower. Result: pit removed, improved. Keep. cycle_05_compare.jpg.

Cycle 6 (clay): paired lip-seam bumps at +/-0.014 m. Result: marginal change (uncertain). Keep. cycle_06_compare.jpg. clay_checkpoint.blend saved from this cycle.

Cycle 7 (hair): full hair shell at rx 0.100. Cause: hair. Result: closed shell hides face. Revert.

Cycle 8 (hair): face-window cut, rx 0.097. Result: shell still covers cheeks at front. Revise.

Cycle 9 (hair): front-half shell below hairline removed. Result: face visible; silhouette round rather than mop. Keep as v1. cycle_09_compare.jpg.

Verification: candidate_v1.glb reopened in fresh Blender (verify_v1_front.png, verify_v1_compare.jpg).
