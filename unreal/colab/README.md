# Running the Unreal game on Google Colab

For a Colab machine with an L4 graphics card, driven by Google's `colab` command line tool.

1. Here: `image_links.py` turns Epic's Unreal image into short-lived download links. It needs a GitHub account that has joined EpicGames.
2. On Colab: `unpack_image.py links.json home/ue4/UnrealEngine /content/ue` unpacks the engine without Docker.
3. On Colab: `game.sh prepare`, then `build`, `import` and `look`. Logs and pictures go to `/content/out`.

Colab wipes the machine when it stops, so copy `/content/out` off it and push code fixes as you go.

**Tested so far:** steps 1 and 2 on a small public image and a made-up one. `check.py` ran on a Colab T4: 3D graphics work there, also for a normal user. It needs the pointer to NVIDIA's EGL driver that `game.sh prepare` adds. `game.sh` has not run yet, and nothing here has met Unreal. The engine's folder inside the image is from memory.
