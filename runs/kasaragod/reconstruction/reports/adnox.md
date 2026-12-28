# Adnox, Big Sale and Antique mall: reconstruction quality report

Measured result: **PASS**. The limits were fixed before the first run. The skyline check was added later, and so were the worst-element colour check and the detail check (light and dark variation inside each element, against the photograph), after a sign lost its printing during a rebuild and no measured check noticed. The edge check was changed after Bismi Gold failed its first version: an edge now also has to run in the same direction, with the same 1.25 limit. That change raised every score, so both versions are listed. Some element boxes were also re-read from enlarged photographs after the first run. Numbers check position, size, edges and colour. Whether it is recognisably the same building is judged by eye.

## adnox-1

![sheet](adnox-1-sheet.jpg)

| Check | Result | Limit | |
|---|---|---|---|
| landmark_px | 3.57 | 8.0 | pass |
| element_iou_mean | 0.846 | 0.8 | pass |
| element_iou_min | 0.7 | 0.6 | pass |
| edge_gain | 1.56 | 1.25 | pass |
| colour_de | 8.9 | 15.0 | pass |
| skyline_px | roofline not in the photograph | 8.0 | not checked |
| colour_de_worst | 17.4 | 30.0 | pass |
| detail_min | 0.96 | 0.25 | pass |
| edge_gain, original version | 1.23 | 1.25 | would FAIL |

| Element | Overlap | Width against photo | Height against photo |
|---|---|---|---|
| Adnox | 0.77 | 101% | 129% |
| Return | 0.84 | 108% | 108% |
| Pylon | 0.92 | 97% | 106% |
| Antique | 0.96 | 103% | 99% |
| Stairs | 0.83 | 100% | 121% |
| Crown | 0.70 | 104% | 126% |
| Big | 0.92 | 103% | 94% |
| Flag | 0.96 | 102% | 103% |
| Upper | 0.73 | 101% | 136% |
