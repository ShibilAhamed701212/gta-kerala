# MG Road

Street 1 is partial. The mesh spans chainage 191.678 to 407.404 m along the supplied OpenStreetMap line. The two boundary sections are shared join targets for streets 4 and 2. Three.js uses metres east, up and south at 12.5009051, 74.9897368. Crown height is zero. Set the shop pavement datum to 0.19 m above the carriageway for the checks here.

## Evidence and limits

- The station offsets are measured perpendicular to the OSM line, positive left when moving towards the flyover. The coordinates in axis.json are latitude first. It includes the separate [southbound way](https://www.openstreetmap.org/way/800313830) for street 5. © OpenStreetMap contributors, ODbL.
- measure.py intersects rays through photograph pixels with the pavement or a road plane 18 cm lower. In kannan-1 the two worn stripes project to offsets −3.70 and −3.42 m. The Setharam edge line projects to −6.33 m, and the Maharaja kerb top to −7.33 m. Camera roll, unknown crossfall and the difference between shop threshold and pavement affect these results. The stripes, paint and pavement taper between observations. Widths include the parking margin.
- The right side is better constrained. The far side is mostly plain except at Silver Arcade, City and the shops in w122 and w124. Around Monarch and at the southwest boundary the unobserved surface is plain. Only part of the camera-facing street has been surveyed. No assumption of continuous drains, trees, signals or a bus stop. The palm crowns in w122 and w124 are behind the roofs and their trunks cannot be located on the street.
- Poles, street furniture, cable lengths, heights, lean and sag are estimates. The transformer at Silver is from w117. Wear, chips, aggregate, patches and cracks are procedural approximations. No vehicle or pedestrian models. Drain cover layout is unresolved. The two 25 m lane returns are provisional beyond their visible mouths. Further side streets and exact corner radii need additional views.
- The older PR meshes do not all fit their supplied endpoints. The combined CKH and Rukya model stays rigid about Mubarak, and Kannan extends beyond its nominal right endpoint. The comparison cameras follow their own model. Neighbouring façades may disagree. No building geometry is included in the street exports.

## Reproduction

Run texture.py once to regenerate aggregate.jpg with NumPy, SciPy and Pillow. Run Blender in background with --python build.py. For checks, collect the near GLBs for kannan, setharam, maharaja (PR 4), aishwarya (PR 6) and ckh-rukya (PR 7) in one folder, each with its cameras.json named after the GLB stem plus .json. Pass that folder to measure.py and to Blender after --python check.py --. Run compare_views.py with the building reference folders as arguments. See refs/CREDITS.md for licensing.

## Queue

Next are the missing frontages along street 1, then street 2 to Deira, street 3 through General Hospital, street 4 from Bank Road, and street 5 to the flyover, with the adjacent rows after each street. Nakshathra and Madeena are already in PR 13. Dream, Safa, Kadavath and the small market stall have earlier local drafts for review on the Bank Road pass.

## Visual checks

The full-size matches use the original 1211 × 908 cameras. Kannan's edge stripe follows the photo, though the kerb is largely hidden in the reference. The round sign was moved left and down. At CKH the street pole now sits by the end of the board. The edge stripe still diverges at the bottom left, and the separate shop step creates a second striped edge. On the corner return the Aishwarya side threshold sits above the flat lane. At Setharam the cable bundle was lifted above the oil board. The kerb ramp by Maharaja was widened. The Rukya return and upstairs infill do not meet Maharaja as they do in the photo. These legacy meshes were left unchanged.

## Adjacent row register

| Record | Coverage |
|---|---|
| 6260 | No confirmed photo match. Gift Palace in w118 is opposite Badriya but has no reliable tie to this roof. |
| 6259, 6258 | [PR 15](https://github.com/ShibilAhamed701212/gta-kerala/pull/15) covers the provisional 21.7 m K R & Sons to KeyeM frontage. Partial. The rest of the roof line is unresolved. |
| 6264 | No confirmed photo past the fan stall. |
| 6267, 6268 | No confirmed assignment. Shukriya and Jyothi in w036 and w037 are near this group. The camera positions alone do not identify which wall they face. |
| 6266 | [PR 16](https://github.com/ShibilAhamed701212/gta-kerala/pull/16) covers the Vinayaka corner and Different Tailor. w127 passes, remainder unseen. |
| Street 2 | [PR 17](https://github.com/ShibilAhamed701212/gta-kerala/pull/17) in progress. |
