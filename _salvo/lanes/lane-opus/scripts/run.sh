#!/bin/zsh
# usage: run.sh TAG [norender]
L="/Users/kenbengoetxea/Project Management/Core-Functions/3D-Model-Bakeoff/_salvo/lanes/lane-opus"
/Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --python "$L/scripts/build.py" -- "$L" "$L/params/$1.json" "$1" $2 2>&1 | grep -E "^\[build\]|Error|Traceback|File \"|line [0-9]" | head -60
