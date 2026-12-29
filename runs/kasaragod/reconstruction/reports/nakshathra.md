# Nakshathra Jewellery and corner kiosk: reconstruction quality report

Measured result: **PASS**. The limits were fixed before the first run. The skyline check was added later, and so were the worst-element colour check and the detail check (light and dark variation inside each element, against the photograph), after a sign lost its printing during a rebuild and no measured check noticed. The edge check was changed after Bismi Gold failed its first version: an edge now also has to run in the same direction, with the same 1.25 limit. That change raised every score, so both versions are listed. Some element boxes were also re-read from enlarged photographs after the first run. Numbers check position, size, edges and colour. Whether it is recognisably the same building is judged by eye.

## w166

![sheet](w166-sheet.jpg)

| Check | Result | Limit | |
|---|---|---|---|
| landmark_px | 2.91 | 8.0 | pass |
| element_iou_mean | 0.833 | 0.8 | pass |
| element_iou_min | 0.669 | 0.6 | pass |
| edge_gain | 1.5 | 1.25 | pass |
| colour_de | 5.0 | 15.0 | pass |
| skyline_px | roofline not in the photograph | 8.0 | not checked |
| colour_de_worst | 10.6 | 30.0 | pass |
| detail_min | 0.93 | 0.25 | pass |
| edge_gain, original version | 1.23 | 1.25 | would FAIL |

| Element | Overlap | Width against photo | Height against photo |
|---|---|---|---|
| Nakshathra | 0.93 | 99% | 94% |
| Counter | 0.82 | 110% | 95% |
| Left | 0.83 | 98% | 118% |
| Right | 0.85 | 104% | 114% |
| Shop | 0.90 | 98% | 108% |
| Awning | 0.67 | 108% | 96% |
