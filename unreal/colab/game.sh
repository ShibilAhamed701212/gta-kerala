#!/bin/bash
# Builds and runs the game on the Colab machine. Steps: prepare, build, paint, import, weather, look, live.
#   bash game.sh build
# Every step writes its log to $OUT, so a new machine or person can see where it stopped.
set -uo pipefail
ENGINE="${ENGINE:-/content/ue}"
GAME="${GAME:-/content/gta-kerala/unreal/KeralaGame}"
OUT="${OUT:-/content/out}"
mkdir -p "$OUT"
EDITOR="$ENGINE/Engine/Binaries/Linux/UnrealEditor-Cmd"

as_player() { # Unreal will not start as root
	# A clean start, because Colab's own settings (a preloaded memory library) crash Unreal's build tool
	env -i PATH=/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin LANG=C.UTF-8 HOME=/home/kerala USER=kerala XDG_RUNTIME_DIR=/tmp/kerala-run KERALA_MODELS="${KERALA_MODELS:-}" \
		runuser -u kerala -- "$@"
}

prepare() {
	apt-get update -qq
	DEBIAN_FRONTEND=noninteractive apt-get install -y -qq vulkan-tools libvulkan1 libgl1 libegl1 libxext6 libx11-6 \
		libnss3 libasound2-dev libxkbcommon0 zstd \
		libatk1.0-0t64 libatk-bridge2.0-0t64 libcups2t64 libdbus-1-3 libdrm2 libgbm1 libpango-1.0-0 libcairo2 \
		libxcomposite1 libxdamage1 libxfixes3 libxrandr2 libxcursor1 libxi6 libxss1 libxtst6 libatspi2.0-0t64 >/dev/null || return 1
	# Unreal 5.9's own .NET 10.0.7 crashes on the way Colab limits its programs. Ubuntu's newer 10.0.16 does not.
	DEBIAN_FRONTEND=noninteractive apt-get install -y -qq dotnet-runtime-10.0 >/dev/null || return 1
	local net
	net=$(echo "$ENGINE"/Engine/Binaries/ThirdParty/DotNet/10.0/linux-x64)
	cp -a /usr/lib/dotnet/shared/Microsoft.NETCore.App/10.0.* "$net/shared/Microsoft.NETCore.App/"
	cp -a /usr/lib/dotnet/host/fxr/10.0.* "$net/host/fxr/"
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
	# Start from nothing. If Unreal replaces a model itself, the new one comes out without its colours.
	local made="$GAME/Content/Kerala" name
	if [ -z "${KERALA_MODELS:-}" ]; then
		rm -rf -- "$made"/{Buildings,World,Vehicles,People}
	else
		for name in $KERALA_MODELS; do
			find "$made"/{Buildings,World,Vehicles,People} -maxdepth 2 \( -name "$name" -o -name "${name}_glass" -o -name "${name}_wheel_*" \
				-o -name "$name.uasset" -o -name "${name}_glass.uasset" -o -name "${name}_[IWRS]*.uasset" \) -prune -exec rm -rf -- {} + 2>/dev/null
		done
	fi
	as_player "$EDITOR" "$GAME/KeralaGame.uproject" -run=pythonscript -script="$GAME/Tools/import_models.py" \
		-unattended -nosplash -stdout -FullStdOutLogOutput
}

colours() { # only needed again after fix_materials.py changes, import runs it too
	as_player "$EDITOR" "$GAME/KeralaGame.uproject" -run=pythonscript -script="$GAME/Tools/fix_materials.py" \
		-unattended -nosplash -stdout -FullStdOutLogOutput
}

paint() {
	as_player "$EDITOR" "$GAME/KeralaGame.uproject" -run=pythonscript -script="$GAME/Tools/make_materials.py" \
		-unattended -nosplash -stdout -FullStdOutLogOutput
}

weather() { # rain marks, dust and other wall colours, after an import
	as_player "$EDITOR" "$GAME/KeralaGame.uproject" -run=pythonscript -script="$GAME/Tools/weather.py" \
		-unattended -nosplash -stdout -FullStdOutLogOutput
}

look() { # a robot plays the steps in $ROBOT and takes the pictures
	local shots="$GAME/Saved/Screenshots/Robot"
	rm -rf -- "$shots"
	as_player timeout 1200 "$EDITOR" "$GAME/KeralaGame.uproject" -game -RenderOffscreen -vulkan -unattended -nosplash \
		-nosound -ExecCmds="DisableAllScreenMessages" -ResX=1920 -ResY=1080 -ForceRes -stdout -FullStdOutLogOutput \
		-KGRobot="${ROBOT:-$GAME/Tools/tests/robot-tour.txt}"
	local code=$?
	rm -rf -- "$OUT/pictures"
	mkdir -p "$OUT/pictures"
	python3 - "$shots" "$OUT/pictures" <<'P' || return 1
import sys
from pathlib import Path
from PIL import Image
made = sorted(Path(sys.argv[1]).glob("*.png"))
for path in made:
    Image.open(path).convert("RGB").save(Path(sys.argv[2], path.stem + ".jpg"), quality=88)
print(len(made), "pictures")
sys.exit(not made)
P
	return $code
}

live() { # somebody plays it in the notebook. IDLE is the minutes without a key before the machine goes off
	# SIZE, PICTURES and RATE are for a stronger GPU and a fast line: SIZE=1920x1080 PICTURES=60 RATE=14M
	local size="${SIZE:-1280x720}" pictures="${PICTURES:-30}"
	python3 -u "$(dirname "$0")/live.py" --size "$size" --pictures "$pictures" --rate "${RATE:-6M}" --level "${LEVEL:-0}" --idle "${IDLE:-20}" ${STAY_ON:+--stay-on} &
	local page=$!
	as_player "$EDITOR" "$GAME/KeralaGame.uproject" -game -RenderOffscreen -vulkan -unattended -nosplash -nosound \
		-ExecCmds="DisableAllScreenMessages, t.MaxFPS 60" -ResX="${size%x*}" -ResY="${size#*x}" -ForceRes -stdout -FullStdOutLogOutput -KGLive=9001 -KGLivePictures="$pictures"
	local code=$?
	kill "$page"
	return $code
}

case "${1:-}" in
	prepare | build | import | colours | paint | weather | look | live) ;;
	*) echo "Use: game.sh prepare|build|import|colours|paint|weather|look|live"; exit 2 ;;
esac
"$1" >"$OUT/$1.log" 2>&1
code=$?
tail -n 25 "$OUT/$1.log"
grep -iE "(^|[^a-z])(fatal )?error[ :]" "$OUT/$1.log" | sort -u | head -n 40 >"$OUT/$1-errors.txt"
echo "$1 finished with $code. Different error lines: $(wc -l <"$OUT/$1-errors.txt")"
exit $code
