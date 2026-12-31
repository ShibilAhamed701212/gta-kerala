# Komal • standalone row

OpenSfM ray intersections from image pixels in measure.py. KL14 board corners separated by 2.86 m with residual norms 0.04 and 0.07 m, upper gold board 0.094 m, furniture right column 0.024 m in the two clearest frames. Komal right edge is weakly constrained at the crop. Coordinates relative to 12.499,74.987 before recentering.

| GLB | Triangles | Size in metres X × Y × Z |
|---|---:|---|
| komal.glb | 32974 | 20.92 × 9.062 × 11.042 |
| komal-far.glb | 6838 | 20.92 × 9.014 × 10.78 |

metres, Y up, +Z towards viewer, +X right. Origin at midpoint of front baseline at floor level. Separate signs and collision nodes. Both exports checked with the Khronos validator.

**By eye** — Left shutter widths and depth, roof slopes and colour, merchandise, shutters, awnings, wire sag and tile wear. Simplified board graphics omit portraits, contact details and unclear lettering. Lightened the plaster and roof finish after daylight comparison.

**Designed** — 8 m depth, rear roof slopes, gable ends, closed back, hidden partitions and stair landing. Floor level reconciles the varying threshold elevations. Rear plaster, timber door and barred ventilation windows are designed.

**Limitations** — White City and Jio only visible in the leftmost view. No neighbouring buildings. Roof ridge and glazing reflections cannot be matched exactly. Camera height variation leaves threshold error at the left edge.

[Image by Anjasasok, May 30, 2022](https://www.mapillary.com/app/?pKey=957198308288663&focus=photo) · CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/

![957198308288663](https://raw.githubusercontent.com/ShibilAhamed701212/gta-kerala/library/komal/sites/komal/957198308288663.jpg)

[Image by Anjasasok, May 30, 2022](https://www.mapillary.com/app/?pKey=745598383121793&focus=photo) · CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/

![745598383121793](https://raw.githubusercontent.com/ShibilAhamed701212/gta-kerala/library/komal/sites/komal/745598383121793.jpg)

[Image by Anjasasok, May 30, 2022](https://www.mapillary.com/app/?pKey=733852671138566&focus=photo) · CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/

![733852671138566](https://raw.githubusercontent.com/ShibilAhamed701212/gta-kerala/library/komal/sites/komal/733852671138566.jpg)

Rebuild from this directory with Python (art.py then measure.py), then Blender in background (build.py then render.py). Pass the viewer frames to compare.py in site.json order.

Rear verification, close and far

![Rear](https://raw.githubusercontent.com/ShibilAhamed701212/gta-kerala/library/komal/sites/komal/rear.jpg)
