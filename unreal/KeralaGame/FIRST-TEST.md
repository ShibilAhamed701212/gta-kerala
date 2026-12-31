# First test on a PC with Unreal

This is the first time the code meets Unreal, so step 3 will probably show errors. That is normal. Send them to Claude, get the fix, and run step 3 again.

## Before you pay for a PC

Ask the rental company two things:

1. Is **Unreal Engine 5.9** installed? 5.8 should also do.
2. Is **Visual Studio** installed, with "Game development with C++"? Without it the code cannot be built, and installing it uses up paid time.

If you use your own PC, install both first. Visual Studio Community is free. In its installer, tick **Desktop development with C++**, **.NET desktop development** and **Game development with C++**.

## The steps

**1. Get the files.** This works once the pull request with this code is merged. Open the repository on GitHub, press **Code**, then **Download ZIP**. Right-click the ZIP and choose **Extract All**. Pick a short place such as `C:\kerala`, because long folder names can break the build.

**2. Open the folder** `unreal`, then `KeralaGame`.

**3. Double-click `build.bat`.** Windows may ask if you trust it: choose **More info**, then **Run anyway**. Wait until it says "It built". If it shows errors, send Claude the file `build-log.txt` from the same folder.

**4. Double-click `KeralaGame.uproject`.** The first time, Unreal prepares its graphics for a while. If it asks which version to use, pick the one you have.

**5. Press the green Play button** at the top, then click inside the picture. The first start takes some seconds. You should stand on Main Road in the town, with plain boxes for buildings, simple trees, hills in the distance and yellowish cars.

If the world does not load or is very slow, open `Config\DefaultGame.ini` with Notepad, change `kerala.json` to `test-street.json`, save it, and press Play again. That is a small flat street for testing people and cars.

| Key | On foot | In a car |
|---|---|---|
| W A S D | Walk | Drive, brake, steer |
| Shift | Run | |
| Space | Jump | Handbrake |
| E | Get in | Get out, when slow |
| R | | Turn the car upright |
| Mouse | Look | Look |

Press **Esc** to stop.

**6. Bring in the real buildings.** In the **Tools** menu choose **Execute Python Script**, and pick `import_models.py` in the `Tools` folder. It takes some minutes. When it finishes, press Play again. Most boxes and simple trees should now be real houses, shops and palms. Some shops on Main Road stay plain boxes, because their models are not in this folder yet.

**7. Try two players on one PC.** Next to the Play button, open the small menu with three dots. Set **Number of Players** to 2 and **Net Mode** to **Play As Listen Server**. Press Play. Two windows open. Click one to play in it, and press **Shift + F1** to get the mouse back.

## What to tell Claude

A yes or no for each is enough. A screen recording is even better.

- [ ] It built
- [ ] You see the town, the hills, the sky and the sun
- [ ] You can drive out of the town on a highway without falling through the ground or seeing holes
- [ ] Buildings and trees appear smoothly, without long stops
- [ ] The sea, the lagoon bridge and the tunnel look right
- [ ] Walking, running and jumping feel right
- [ ] The camera does not shake or go through walls
- [ ] You can get in and out of the car and the auto
- [ ] The car stands still when parked, and does not bounce or slide
- [ ] It speeds up, brakes and turns without tipping over
- [ ] After step 6, buildings face the road, signs can be read, and you cannot walk through walls
- [ ] With two players, each sees the other walk, drive, and get in and out
- [ ] One player cannot get into a car the other is driving

If something looks wrong, also send the newest file from `Saved\Logs`.

**Remember to stop the rented PC when you are done**, or it may keep charging.
