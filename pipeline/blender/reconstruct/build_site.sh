#!/usr/bin/env bash
# Draw the boards, build one building and check it against its photographs.  ./build_site.sh maharaja
set -euo pipefail
cd "$(dirname "$0")"; n=$1
B=${BLENDER:-}; [ -n "$B" ] || for p in "$HOME/blender/blender" /Applications/Blender.app/Contents/MacOS/blender; do if [ -x "$p" ]; then B=$p; break; fi; done
if [ -f "sites/$n/signs.mjs" ]; then node signs.mjs "$n"; fi
"$B" -b --factory-startup --python-exit-code 1 -P "sites/$n/build.py" | grep -E 'BUILT|FONT|Error|Traceback' || { echo 'Blender build failed'; exit 1; }
${PYTHON:-python3} compare.py "$n"
