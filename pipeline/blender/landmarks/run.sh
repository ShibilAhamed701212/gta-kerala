#!/bin/bash
# Mac: the Blender app. Elsewhere: Blender as a Python module (pip install bpy==5.3.1, Python 3.13; set BPY to that Python)
cd "$(dirname "$0")"; f=$1; shift
if [ -x /Applications/Blender.app/Contents/MacOS/blender ]; then /Applications/Blender.app/Contents/MacOS/blender -b --factory-startup --python-exit-code 1 -P $f -- "$@"; else "${BPY:-$HOME/bl/bin/python}" $f -- "$@"; fi 2>&1 | grep -E "Error|error|Traceback|File \"|DONE|not valid" | grep -vE "Draco|MeshOptimizer" | tail -12
