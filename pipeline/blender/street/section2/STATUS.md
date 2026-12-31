# Street 2 • partial

Axis from longitude 74.9900 to 74.9913, chainage 407.404–587.106 m. The opening carriageway section is identical to the closing section of PR 14. All assets are world coordinates, metres east, up and south. The collision rectangles in collision-2.json are the street_2 part of the collision list.

Red paving and interrupted black and white rails appear at Sulson, Salco, Aramana and Silks. The stair and glazing datums are different on each building. For check.py the camera heights are corrected by the site ground offsets in fronts.json. Measured pixel anchors on the Adnox view are (920,492) on the kerb top, (908,575) on the outer line and (750,702) on a dash. Local depths below the camera are −1.90, −4.45 and −7.12 m along the building Y axis. Adnox starts at local x = −11 and includes the kerb already. The rail top estimate uses 0.9 m over pavement in the Sulson and Salco views. The shop line comes from the supplied endpoints.

Unknown widths between visible thresholds and kerbs, cable paths, pole heights, colours in shadows and the extension of the Silks passage are estimates. The visible arches and lights belong to the shops. Most cameras here frame the shops above the road. Ground opposite the shops and through the unobserved Deira end stays plain. Drain details, trees, other return geometry and any street furniture outside the views remain unresolved. Street 3 follows this section.

Run build.py with Blender, then check.py with the near GLBs and solved camera files from PRs 6 and 8 in a directory passed after --. Name the camera files by site, e.g. salco.json. Pass the corresponding photo directories to compare_views.py.
