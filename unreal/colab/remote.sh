#!/bin/bash
# Runs here. Starts a long job on the Colab machine, or shows how it is going.
#   remote.sh start NAME 'shell command'     remote.sh show NAME
# The job keeps running when this tool stops. Its log is /content/out/NAME.txt on the machine.
set -euo pipefail
session="${SESSION:-kerala}"
code=$(python3 - "$@" <<'P'
import sys
what, name, *rest = sys.argv[1:]
if what == "start":
    print(f"""import os, subprocess
os.makedirs("/content/out", exist_ok=True)
log = open("/content/out/{name}.txt", "w")
subprocess.Popen(["bash", "-c", {rest[0] + chr(10) + 'echo "ENDED $?"'!r}], stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
print("started {name}")""")
else:
    print(f"""import subprocess
print(subprocess.run("tail -n 15 /content/out/{name}.txt; uptime; df -h /content | tail -1; free -g | sed -n 2p", shell=True, text=True, capture_output=True).stdout)""")
P
)
[ "$1" = start ] && tries=1 || tries=4   # looking again is safe, starting twice is not
for ((i = 1; i <= tries; i++)); do
	if reply=$(printf '%s\n' "$code" | timeout 45 colab exec -s "$session" --timeout 40 2>&1); then
		printf '%s\n' "$reply"
		exit 0
	fi
	sleep 2
done
printf '%s\n' "$reply" | tail -n 2
exit 1
