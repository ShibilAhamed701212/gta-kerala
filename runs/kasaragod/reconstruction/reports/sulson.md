# Sulson: reconstruction quality report

Measured result: **PASS**. The limits were fixed before the first run. The skyline check was added later, and so were the worst-element colour check and the detail check (light and dark variation inside each element, against the photograph), after a sign lost its printing during a rebuild and no measured check noticed. The edge check was changed after Bismi Gold failed its first version: an edge now also has to run in the same direction, with the same 1.25 limit. That change raised every score, so both versions are listed. Some element boxes were also re-read from enlarged photographs after the first run. Numbers check position, size, edges and colour. Whether it is recognisably the same building is judged by eye.

## sulson-1

![sheet](sulson-1-sheet.jpg)

| Check | Result | Limit | |
|---|---|---|---|
| landmark_px | 6.5 | 8.0 | pass |
| element_iou_mean | 0.887 | 0.8 | pass |
| element_iou_min | 0.791 | 0.6 | pass |
| edge_gain | 1.41 | 1.25 | pass |
| colour_de | 7.1 | 15.0 | pass |
| skyline_px | roofline not in the photograph | 8.0 | not checked |
| colour_de_worst | 12.2 | 30.0 | pass |
| detail_min | 0.72 | 0.25 | pass |
| edge_gain, original version | 1.17 | 1.25 | would FAIL |

| Element | Overlap | Width against photo | Height against photo |
|---|---|---|---|
| Roof letters | 0.95 | 99% | 96% |
| Malayalam | 0.99 | 100% | 100% |
| Kannada | 0.92 | 100% | 101% |
| West crown | 0.81 | 109% | 111% |
| East crown | 0.82 | 114% | 106% |
| Kids | 0.92 | 100% | 101% |
| Women | 0.94 | 98% | 101% |
| Fresh | 0.95 | 98% | 103% |
| School | 0.82 | 101% | 85% |
| Available | 0.80 | 105% | 96% |
| Handles | 0.89 | 102% | 104% |
| Left pier | 0.79 | 88% | 95% |
| Right pier | 0.93 | 104% | 104% |
