# Kasaragod layout check and photo match, 27 December 2026

## What was checked
The project's layout was compared by eye with Google Maps satellite view and tilted Google Earth view at the railway station, Thayalangadi, MG Road, KSRTC and NH 66. Streets, rail lines, coast and most building positions agree. Google Earth shows flat imagery on terrain here, with no 3D buildings.

Google's terms prohibit tracing or measuring its imagery into other data, so no geometry was taken from it. It showed where to look. Corrections come from the open sources below.

## Corrected layer
`assets/maps/towns/kasaragod/verified/` replaces `precise/` in the game. `precise/` is unchanged; to go back, change the two `verified/` paths in `src/kasaragod.js`.

| Item | Result | Source |
|---|---|---|
| Buildings | 21,542 before, 25,501 now | Google Open Buildings polygons below the old 0.72 cut (2,711) and presence grid shapes (1,255) |
| Heights | 11,679 set from the grid, 30 from OSM, 9,826 of the original buildings still estimated | Open Buildings 2.5D Temporal v1, 2023, CC BY 4.0. About 4 m effective resolution, model output, not a survey |
| Trees | 37,023 crowns in the centre, plus estimated infill | Meta / WRI canopy height map, CC BY 4.0, (c) 2016 Maxar. It misses slim palms. Species are guessed |
| Platforms | 2, with canopies | OSM ways 1311408268, 1311408269. Canopy shape estimated |
| NH 66 flyover | Raised | OSM ways 1435811463, 1435811464. The 7.5 m deck height and ramps are estimates |

The 1,255 grid shapes have approximate outlines. Buildings with a low presence score were kept and marked with `presence`, not deleted.

## Photo-matched buildings
Photographs are on Wikimedia Commons. They are references only; none is used as a texture. Sizes come from footprints and proportions, not measurement.

| Building | Record | Photo | Licence | Match |
|---|---|---|---|---|
| Railway station | osm:way/361384492 | Kasaragod Railway Station 2026 (1), (2); front view in 2025 | CC0; CC BY-SA 4.0 | Certain |
| Shokamatha Cultural Hall, Chilli's | roof:6613 | Chillis Supermarket Kasaragod | CC0 | Strong |
| States Cafe, Holydayz | osm:way/803012869 | Restaurants near Kasaragod Railway Station (1) | CC0 | Strong |
| Our Lady of Dolours Church arch | placed by photo position | Madonna Convent area in Thayalangadi (1) | CC0 | Strong, position within a few metres |
| New Malabar Hotel | roof:6699 | Restaurants near ... (3) | CC0 | Likely, neighbouring roof possible |
| Tosta Bakery | roof:6730 | Restaurants near ... (4) | CC0 | Strong |
| V.V. Temple gatehouse | roof:6107 | V.V.Temple Thayalangadi | CC0 | Likely |
| Madonna Convent | osm:way/786585422 | Madonna Convent area in Thayalangadi (2) | CC0 | Strong site, hidden lower floor estimated |

## MG Road, old bus stand stretch
Read from Mapillary photographs by Anjasasok (30 May 2022) and Smijo_Saji (2 June 2022), CC BY-SA 4.0, viewed as reference. Not used as textures. Shops may have changed since 2022. Specs are in `src/kasaragod-mgroad.js`.

| Side | Record | Shops, in street order | Match |
|---|---|---|---|
| South-east | osm:way/800976183 | vivo, Aramana Jewellers, Akshaya e Centre, Kitchen Plastic & Toys | Likely |
| South-east | roof:5572 | SALCO, Deenar Jewellery | Likely |
| South-east | roof:6266 | Vinayaka Jewellery, Different Tailor | Likely |
| South-east | roof:6265 | Maharaja Wedding Centre | Strong |
| South-east | roof:6269 | Rukya's Foot Wear | Likely |
| South-east | roof:6261 | S.R. Juice Centre, N Setharam | Likely |
| South-east | added 5, roof:6256 | Aishwarya, Chemnad Traders, A.K. Brothers, Mumbai Vada Pav, Kajal, City Fancy, K. Kannan & Sons, Walkwell | Strong, seen in two sequences and fixed by the Firdouse Road corner |
| South-east | roof:6255, added 90 | Maco Mart, Kohinoor Tailors, Riza Collections, a cycle shop | Uncertain footprint |
| North-west | osm:way/1117201563 | Deepa Gold, Big Offer at the cross-road corner | Strong at that end; other bays left blank |
| North-west | roof:5563 | Club-14, Zeenath Silks, Canara Bank, Gents Garage | Uncertain footprint, stands further back than in the photo |
| North-west | placed by photo position | Ikkas Bakery | Likely |

### North stretch, General Hospital junction to the flyover
Photographs by smitha (30 May to 1 June 2022) and Anjasasok (30 May 2022), Mapillary, CC BY-SA 4.0.

| Side | Record | Places | Match |
|---|---|---|---|
| South-east | added 11604-7618-30 | KG 2 Design, Ruby Medicals, Al Jeelani Medicals, Indian Ayurvedic Pharmacy | Likely |
| South-east | roof:9587 | Life Insurance Corporation | Likely |
| South-east | roof:9874 | Sharada Medicals, New Canara, Bismi Gold | Likely, Blender model |
| South-east | roof:9875, 9876 | Xerox and service point; a travel agency (sign partly read), Jet International, Popular Autos | Likely |
| South-east | osm:way/802852203 | Mariyam Gold, City Gold | Strong, corner site |
| South-east | osm:way/1064908746 | Bake Palace, Power Health Club | Strong |
| North-west | roof:5606 | Juice Camp, Fresh, AdSpot | Uncertain footprint |
| North-west | added 11605-7618-8 | Offers | Likely |
| North-west | osm:way/803471548 | Qatar Gold, Ethihad, Outfit (one building; an earlier version split it in two) | Strong, Blender model |
| North-west | added 11605-7618-345 | Black and yellow shop, Shima Jewellers. The photograph shows "HIMA"; the full name is from the open places data | Strong |
| North-west | osm:way/1065910626, 802852201 | Malabar Gold & Diamonds, SBI (Kallarackal's) | Strong, both seen in one photo; Malabar is a Blender model |
| North-west | osm:way/1065911160, 1064908747 | Sri Krishna Hardware; Baby World, Juice Mahal, Kasaragod Cycle Company | Strong; Sri Krishna is a Blender model |
| North-west | roof:9847 | Reflex, Golden Trading Company | Likely |

Seen but not built, because no footprint fits: the fuel station and Express Travel at the state highway corner, Stocks footwear, the lottery kiosk, and the building with the HDFC Bank sign beside KG 2.
Not photographed: the south-east side from the state highway turning to the flyover. It is still generated.

Phone camera compass values were unreliable here, so side and order come from how shops move between consecutive photos.

Bay widths, shop stock, umbrellas and exact colours are estimates. Other MG Road buildings, and everything else in town, are still generated and carry invented shop names.

The compound wall and lettering at Madonna Convent are not built yet. Shop interiors do not exist.

## Rebuild
`scripts/geospatial/correct_kasaragod.py WORK HEIGHTS`, `scripts/geospatial/kasaragod_trees.py CACHE`, then `KSD_RECORDS=verified blender -b --factory-startup -P pipeline/blender/kasaragod.py -- WORK --runtime`.

## Buildings reconstructed in Blender

Malabar Gold, Qatar Gold with Outfit, Bismi Gold with New Canara and Sharada Medicals, and Sri Krishna Hardware with the timber-faced showroom beside it.

- Method: `pipeline/blender/reconstruct/`. `landmarks.json` holds pixel positions read from each photograph, `calibrate.py` solves the camera and unknown dimensions, `triangulate.py` places a point seen in two photographs, and each building has its own script. `arch.py` holds joinery only (frames, panes, cladding, lettering), with no whole-building template.
- Sources: eight Mapillary photographs (CC BY-SA 4.0), credited in `runs/kasaragod/reconstruction/refs/CREDITS.md`. They are references only and are never used as textures. Scale comes from the OpenStreetMap and Open Buildings footprints.
- Files: `assets/maps/towns/kasaragod/buildings/` has the source `.blend`, the full `.glb` and the lighter `-far.glb` for each.
- Rebuild one: `/Applications/Blender.app/Contents/MacOS/blender -b --factory-startup --python-exit-code 1 -P pipeline/blender/reconstruct/bismi.py`
- Check: `compare.py` writes the side-by-side, overlay, difference and quality report to `runs/kasaragod/reconstruction/reports/`. `game_view.mjs` photographs the running game from the same solved cameras.
- In the game: `src/kasaragod-blender.js` places them, removes the plain boxes underneath, and lays paving that follows the street.
- Estimates: sides and backs no photograph shows, interiors, small print on boards, and the depth of the neighbouring showroom. `roof:9877` is left out because the photographs show Bismi's open driveway there.
- Bismi is the weakest match. It still fails the first version of the edge check (1.13 and 1.16 against 1.25). The check was changed for every building (an edge must also run the same way), which raised all the scores, and Bismi passes that version at 1.36 and 1.34. The reports list both.
- The detail check rejects a sign that has lost its printing. It was tested by blanking the Sharada Medicals board.
- Box edges are bevelled in the near versions only. The distant versions use plain boxes and flat lettering.
- The version in the first comparison pictures is kept in `runs/kasaragod/versions/blender-buildings-2026-12-27/` (Blender files, GLBs, scripts, game code, reports and pictures).

### Added 28 December 2026

- SBI in Kallarackal's (`osm:way/802852201`), Baby World with Juice Mahal and Kasaragod Cycle Company (`osm:way/1064908747`), and Reflex with Golden Trading Company and Powrnami (`roof:9847`). Each has its own folder in `pipeline/blender/reconstruct/sites/`; the README there gives the steps.
- All three pass `compare.py`. By the first version of the edge check, SBI passes (1.29 against 1.25); the Cycle Company building (1.13 to 1.15) and Reflex (1.13 to 1.15) do not.
- Guesses: sides, backs and interiors; the Cycle Company courtyard, which is really sunk below the pavement and is level with it in the model; the scale of Reflex, which assumes its aluminium shopfront is 2.1 m high; the last bay at each end of the Reflex row. The board left of REFLEX is cut off by the photograph and is blank.
- Plain paints are now merged into at most three materials per building. This restored a 16.7 ms median frame beside SBI, from 33.3 ms.
- `scripts/geospatial/kasaragod_photo_front_row.py` counts front-row buildings on the photographed streets: 268, of which 146 on MG Road.
