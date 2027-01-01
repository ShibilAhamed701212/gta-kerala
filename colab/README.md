# Running the PC game on Google Colab

`GTA-Kerala-Colab-check.ipynb` checks a Colab machine for the PC game: the graphics card, Vulkan (the 3D graphics system Unreal uses on Linux), disk space, the game files, and whether work saved in Google Drive survives to the next machine. It saves `report.json` and a test picture in the Drive folder `gta-kerala-colab`, then switches the machine off.

Open it (once this folder is on main): https://colab.research.google.com/github/ShibilAhamed701212/gta-kerala/blob/main/colab/GTA-Kerala-Colab-check.ipynb

Edit `check.py`, then run `python3 build.py` in this folder to rebuild the notebook.

What is kept where: code in GitHub, results and build files in Drive. The Colab machine itself is wiped every time.
