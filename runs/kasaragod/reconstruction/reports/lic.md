# Life Insurance Corporation of India: reconstruction quality report

Measured result: **REJECT**. The limits were fixed before the first run. The skyline check was added later, and so were the worst-element colour check and the detail check (light and dark variation inside each element, against the photograph), after a sign lost its printing during a rebuild and no measured check noticed. The edge check was changed after Bismi Gold failed its first version: an edge now also has to run in the same direction, with the same 1.25 limit. That change raised every score, so both versions are listed. Some element boxes were also re-read from enlarged photographs after the first run. Numbers check position, size, edges and colour. Whether it is recognisably the same building is judged by eye.

## w057

![sheet](w057-sheet.jpg)

| Check | Result | Limit | |
|---|---|---|---|
| landmark_px | 3.36 | 8.0 | pass |
| element_iou_mean | 0.793 | 0.8 | FAIL |
| element_iou_min | 0.505 | 0.6 | FAIL |
| edge_gain | 1.19 | 1.25 | FAIL |
| colour_de | 6.3 | 15.0 | pass |
| skyline_px | roofline not in the photograph | 8.0 | not checked |
| colour_de_worst | 12.1 | 30.0 | pass |
| detail_min | 0.9 | 0.25 | pass |
| edge_gain, original version | 1.08 | 1.25 | would FAIL |

| Element | Overlap | Width against photo | Height against photo |
|---|---|---|---|
| AC | 0.82 | 108% | 108% |
| Sign | 0.95 | 101% | 102% |
| Upper | 0.51 | 100% | 198% |
| Lower | 0.60 | 100% | 162% |
| Canopy | 0.94 | 104% | 98% |
| Generator | 0.83 | 102% | 112% |
| Glass | 0.90 | 100% | 106% |
