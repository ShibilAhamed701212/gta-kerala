#!/bin/bash
# Builds and runs the game on the Colab machine. Steps: prepare, build, import, look.
#   bash game.sh build
# Every step writes its log to $OUT, so a new machine or person can see where it stopped.
set -uo pipefail
ENGINE="${ENGINE:-/content/ue}"
GAME="${GAME:-/content/gta-kerala/unreal/KeralaGame}"
OUT="${OUT:-/content/out}"
mkdir -p "$OUT"
EDITOR="$ENGINE/Engine/Binaries/Linux/UnrealEditor-Cmd"

as_player() { # Unreal will not start as root
	runuser -u kerala -- env HOME=/home/kerala XDG_RUNTIME_DIR=/tmp/kerala-run "$@"
}

prepare() {
	apt-get update -qq
	DEBIAN_FRONTEND=noninteractive apt-get install -y -qq vulkan-tools libvulkan1 libgl1 libegl1 libxext6 libx11-6 \
		libnss3 libasound2-dev libxkbcommon0 zstd >/dev/null || return 1
	# Colab has the driver but has not told Vulkan about it. Only the EGL file works without a screen.
	echo /usr/lib64-nvidia >/etc/ld.so.conf.d/zz-nvidia.conf && ldconfig
	mkdir -p /etc/vulkan/icd.d
	echo '{"file_format_version":"1.0.0","ICD":{"library_path":"/usr/lib64-nvidia/libEGL_nvidia.so.0","api_version":"1.3.0"}}' \
		>/etc/vulkan/icd.d/nvidia_icd.json
	id kerala >/dev/null 2>&1 || useradd -m kerala
	install -d -o kerala -m 700 /tmp/kerala-run
	chown -R kerala "$ENGINE" "$GAME" "$OUT"
	runuser -u kerala -- vulkaninfo --summary
}

build() {
	as_player "$ENGINE/Engine/Build/BatchFiles/Linux/Build.sh" KeralaGameEditor Linux Development \
		-Project="$GAME/KeralaGame.uproject" -WaitMutex
}

import() {
	as_player "$EDITOR" "$GAME/KeralaGame.uproject" -run=pythonscript -script="$GAME/Tools/import_models.py" \
		-unattended -nosplash -stdout -FullStdOutLogOutput
}

look() { # plays by itself for some seconds and keeps the pictures
	local shots="$GAME/Saved/Screenshots"
	rm -rf -- "$shots"
	timeout 1800 runuser -u kerala -- env HOME=/home/kerala XDG_RUNTIME_DIR=/tmp/kerala-run \
		"$EDITOR" "$GAME/KeralaGame.uproject" -game -RenderOffscreen -vulkan -unattended -nosplash -nosound \
		-ResX=1920 -ResY=1080 -ForceRes -benchmark -fps=10 -benchmarkseconds="${SECONDS_TO_PLAY:-30}" -dumpmovie \
		-stdout -FullStdOutLogOutput
	local code=$?
	mkdir -p "$OUT/pictures"
	find "$shots" -type f 2>/dev/null | sort | tail -n 3 | while read -r f; do cp -- "$f" "$OUT/pictures/"; done
	[ -n "$(ls -A "$OUT/pictures")" ] || { echo "No picture was made"; return 1; }
	return $code
}

case "${1:-}" in
	prepare | build | import | look) ;;
	*) echo "Use: game.sh prepare|build|import|look"; exit 2 ;;
esac
"$1" >"$OUT/$1.log" 2>&1
code=$?
tail -n 25 "$OUT/$1.log"
grep -iE "(^|[^a-z])(fatal )?error[ :]" "$OUT/$1.log" | sort -u | head -n 40 >"$OUT/$1-errors.txt"
echo "$1 finished with $code. Different error lines: $(wc -l <"$OUT/$1-errors.txt")"
exit $code
