#!/bin/zsh
# usage: cycle.sh TAG   -> build, fit cameras, render clay views, composites
cd "$(dirname $0)/.."
T=$1
scripts/run_blender.sh scripts/build_head.py work/$T.blend work/${T}_lm.json || exit 1
python3 scripts/fit_cam.py work/${T}_lm.json work/${T}_cams.json || exit 1
scripts/run_blender.sh scripts/render_views.py work/$T.blend work/${T}_cams.json renders $T clay || exit 1
python3 scripts/composite.py $T work/${T}_cams.json work/${T}_lm.json front profile_large profile_forest tv_left
python3 scripts/edges.py $T; python3 scripts/resid.py work/${T}_lm.json work/${T}_cams.json
