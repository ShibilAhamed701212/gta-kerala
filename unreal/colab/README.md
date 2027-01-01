# Running the Unreal game on Google Colab

For a Colab machine with an L4 graphics card, driven by Google's `colab` command line tool.

1. Here: `image_links.py` turns Epic's Unreal image into short-lived download links. It needs a GitHub account that has joined EpicGames.
2. On Colab: `unpack_image.py links.json home/ue4/UnrealEngine /content/ue` unpacks the engine without Docker.
3. On Colab: `game.sh prepare`, then `build`, `import` and `look`. Logs and pictures go to `/content/out`.

Colab wipes the machine when it stops, so copy `/content/out` off it and push code fixes as you go.

**Tested so far (1 January 2027, Colab T4 with 50 GB of memory):** everything here. The engine unpacked from Epic's `dev-slim-5.9` image, the game built, all 145 models came in (about 50 minutes) and the robot walked, drove off and took 12 pictures at 45 to 49 frames a second in full HD. To bring in only some models, start `game.sh import` with `KERALA_MODELS="juice kannan"`. The robot's steps are in `KeralaGame/Tools/tests`; choose a file with `ROBOT=`. Not tested yet: two players, and the changes made after the T4 was switched off (Bekal Fort from its real pieces, 21 newer shops, the longer drive).

## Playing it from a browser

`game.sh live` starts the game and `live.py`, which makes a video of it and passes keys back. The page is `live.html`. In a
notebook that is connected to the same machine, run:

```python
from google.colab import output
output.serve_kernel_port_as_iframe(8000, height=760)
```

Only the owner of the notebook can open it, through Colab itself. There is no public address. The machine goes off when
nobody has pressed a key for 20 minutes, or after `IDLE` minutes (`IDLE=0` for never). `STAY_ON=1` only says so, for tests.

The machine has to belong to the notebook, so connect the notebook first and work on that machine from the command line.
