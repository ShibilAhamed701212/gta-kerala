# go.sh <name> <worktree> <mid> <scale> <box json> <ground>
cd ~/hand/wt; QUICK=1 ~/bl/bin/python $2/pipeline/blender/reconstruct/sites/$1/build.py 2>&1 | grep -E "BUILT|Error|line|assert" | tail -5
~/bl/bin/python row.py "$1" "$2" "$3" "$4" "$5" "$6" 2>&1 | grep -E "^$1|Error|line" 
