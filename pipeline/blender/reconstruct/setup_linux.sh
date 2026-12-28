#!/usr/bin/env bash
# Prepare a Linux x64 machine with no graphics card. Needs internet, so run it as the environment's setup script.
set -euo pipefail
SUDO=""; [ "$(id -u)" = 0 ] || SUDO=sudo
$SUDO apt-get update -qq
$SUDO apt-get install -y -qq xz-utils curl fontconfig libx11-6 libxi6 libxxf86vm1 libxfixes3 libxrender1 libxkbcommon0 libsm6 libice6 libgl1 libegl1 libgomp1 \
  fonts-liberation fonts-noto-core
$SUDO apt-get install -y -qq fonts-roboto-slab || echo "Roboto Slab is not packaged here; choose another open slab serif"
if [ ! -x "$HOME/blender/blender" ]; then
  mkdir -p "$HOME/blender"
  curl -fsSL https://download.blender.org/release/Blender5.3/blender-5.3.1-linux-x64.tar.xz -o /tmp/blender.tar.xz
  tar -xJf /tmp/blender.tar.xz -C "$HOME/blender" --strip-components=1
  rm /tmp/blender.tar.xz
fi
python3 -m pip install -q --user numpy scipy pillow opencv-python-headless || python3 -m pip install -q --user --break-system-packages numpy scipy pillow opencv-python-headless
# headless Chromium draws the printed sign boards; nothing here is added to the repository
cd "$(git rev-parse --show-toplevel)"
npm install --no-save --no-package-lock @playwright/test@1.66.1
npx playwright install --with-deps chromium
"$HOME/blender/blender" --version | head -1
