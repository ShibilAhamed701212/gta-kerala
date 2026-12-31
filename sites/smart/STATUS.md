# Smart • standalone row

14.8 m span constrained by supplied endpoints. Pixel corners on the lane window, pier, watch board, garment fascia, stair and end table recorded in measure.py. The single solved view sees the lane. All local poses fitted for comparison, including a local alignment of the lane view using its supplied lens. No second solved camera on this block.

| GLB | Triangles | Size in metres X × Y × Z |
|---|---:|---|
| smart.glb | 39550 | 15.882 × 8.532 × 10.692 |
| smart-far.glb | 13572 | 15.882 × 8.48 × 10.642 |

metres, Y up, +Z towards viewer, +X right. Origin at midpoint of front baseline at floor level. Separate signs and collision nodes. Both exports checked with the Khronos validator.

**By eye** — Side shutter and Dubai Mobile opening, projecting balcony, fascia heights, cabinet setbacks, hanging dresses and umbrellas. Stair rises inside the left of Fathima Garments. Narrow online service frontage inferred from the crop.

**Designed** — Upper front out of shot, right-hand roof termination, stair landing and closed plaster back with door and barred vents.

**Limitations** — Provisional bay widths. Side vanishing point, arcade depth, lettering, garment prints, reflections and lighting approximate. The upper board figures are omitted.

[Image by Smijo_Saji, Jun 2, 2022](https://www.mapillary.com/app/?pKey=102168262505919&focus=photo) · CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/

![102168262505919](https://raw.githubusercontent.com/ShibilAhamed701212/gta-kerala/library/smart/sites/smart/102168262505919.jpg)

[Image by Smijo_Saji, Jun 2, 2022](https://www.mapillary.com/app/?pKey=1105205000035097&focus=photo) · CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/

![1105205000035097](https://raw.githubusercontent.com/ShibilAhamed701212/gta-kerala/library/smart/sites/smart/1105205000035097.jpg)

[Image by Smijo_Saji, Jun 2, 2022](https://www.mapillary.com/app/?pKey=545455697035457&focus=photo) · CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/

![545455697035457](https://raw.githubusercontent.com/ShibilAhamed701212/gta-kerala/library/smart/sites/smart/545455697035457.jpg)

[Image by Smijo_Saji, Jun 2, 2022](https://www.mapillary.com/app/?pKey=887700099291661&focus=photo) · CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/

![887700099291661](https://raw.githubusercontent.com/ShibilAhamed701212/gta-kerala/library/smart/sites/smart/887700099291661.jpg)

Rebuild from this directory with Python (art.py then measure.py), then Blender in background (build.py then render.py). Pass the viewer frames to compare.py in site.json order.
