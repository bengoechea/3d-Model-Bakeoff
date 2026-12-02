# Bakeoff prompt (Ken's, verbatim)

**Completion criterion:** A detected, tool-addressable mismatch must trigger an actual asset modification and a new verification render. A critique without an executed correction is an incomplete attempt.

Create the most faithful 3D likeness of Richard Feynman you can from the supplied reference photographs. This is an agent bakeoff evaluating both the resulting likeness and your ability to iteratively improve an actual 3D asset using tools.

Your deliverable is the edited 3D model—not merely a visual critique, a proposed workflow, or an image that resembles a 3D render.

### Objective
Match the subject’s reference-specific facial morphology, proportions, silhouette, hair, and overall appearance as closely as the available evidence and tools permit. Prioritize recognizable likeness over generic attractiveness, symmetry, or stylistic polish.

Use the supplied photographs as the source of truth. If they depict different ages or appearances, identify that conflict and select a consistent target before modeling. Do not silently average incompatible references.

### Required workflow
1. Inspect the available tools and the initial model. Identify which tools can actually modify mesh geometry, sculpted detail, hair, materials, cameras, and lighting. Use the capabilities that are available; do not invent tool names or claim edits you did not execute.
2. Establish reference views. Match the render camera’s viewpoint, framing, and perspective to each applicable photograph as closely as possible. Distinguish camera, pose, expression, and lighting differences from actual morphology differences.
3. Render the current model and compare it with the references. Identify the most consequential visible mismatches, using landmarks, proportions, contours, and silhouettes where possible.
4. Turn those observations into concrete edits to the underlying 3D asset. Specify the region, direction of change, and intended visual effect, then execute the edits with tools.
5. Render the modified model from the same comparison views. Check whether each targeted mismatch decreased and whether the edit introduced problems in other views.
6. Keep beneficial changes; revise or revert changes that worsen the match. Repeat until the stopping conditions below are met.

### Critical requirement: close the correction loop
Detecting a mismatch is not sufficient. Every actionable morphology mismatch you report must lead to one of the following:

- An executed edit to the underlying 3D model, followed by a verification render.
- A specific explanation of why the evidence is ambiguous and a decision not to make an unsupported edit.
- An explicit tool limitation, identifying the unavailable capability that prevents the correction.

Do not repeatedly describe the same mismatch without attempting to correct it. Do not substitute camera adjustments, lighting changes, texture painting, or post-processing for a geometry correction when the underlying problem is geometry.

### Priorities
Work from large-scale likeness to fine detail:

- Head shape and silhouette; cranial, facial, and jaw proportions.
- Relative placement and shape of eyes, brows, nose, mouth, chin, cheekbones, and ears.
- Hairline, hair volume, and characteristic asymmetries supported by the references.
- Expression, surface detail, materials, and lighting.

Evaluate changes across all usable reference views. Do not improve one photograph’s match by creating an obvious contradiction in another. Where photographs do not constrain a feature, use a conservative interpretation and mark it as uncertain.

### Iteration record
Maintain a concise record for each correction cycle:

- Observed mismatch.
- Whether its cause is geometry, camera, pose/expression, hair, material, or lighting.
- Actual tool operation performed and affected asset.
- Before-and-after comparison from a consistent view.
- Result: improved, worsened, or uncertain.
- Decision: keep, revise, or revert.

### Stopping conditions
Do not stop after the first comparison or a critique-only pass. Continue while meaningful, tool-addressable mismatches remain and the execution budget permits.

Stop when further edits produce no meaningful improvement, the execution budget is exhausted, or a specific tool limitation blocks progress. State which condition applies. Do not claim an exact match when the evidence or results do not support it.

### Final deliverables
Provide:

1. The final editable 3D asset, with its dependent resources where supported.
2. Final renders from the reference-matched comparison views.
3. A concise record of the changes actually executed.
4. The most important remaining discrepancies, uncertainties, and tool limitations.

Begin by inspecting the available tools and assets, then proceed to actual modeling and iterative correction. Do not end with a plan alone.
