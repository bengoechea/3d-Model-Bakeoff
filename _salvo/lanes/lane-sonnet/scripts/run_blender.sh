#!/bin/zsh
# usage: run_blender.sh script.py [args after --]
S="$1"; shift
/Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --python "$S" -- "$@" 2>&1 | grep -v -E "^(Blender|Read prefs|Warning|$)" | tail -25
