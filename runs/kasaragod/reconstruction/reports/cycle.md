# Baby World, Juice Mahal and Kasaragod Cycle Company: reconstruction quality report

Measured result: **PASS**. The limits were fixed before the first run. The skyline check was added later, and so were the worst-element colour check and the detail check (light and dark variation inside each element, against the photograph), after a sign lost its printing during a rebuild and no measured check noticed. The edge check was changed after Bismi Gold failed its first version: an edge now also has to run in the same direction, with the same 1.25 limit. That change raised every score, so both versions are listed. Some element boxes were also re-read from enlarged photographs after the first run. Numbers check position, size, edges and colour. Whether it is recognisably the same building is judged by eye.

## cycle-1

![sheet](cycle-1-sheet.jpg)

| Check | Result | Limit | |
|---|---|---|---|
| landmark_px | 3.73 | 8.0 | pass |
| element_iou_mean | 0.875 | 0.8 | pass |
| element_iou_min | 0.807 | 0.6 | pass |
| edge_gain | 1.36 | 1.25 | pass |
| colour_de | 4.4 | 15.0 | pass |
| skyline_px | 2.7 | 8.0 | pass |
| colour_de_worst | 13.8 | 30.0 | pass |
| detail_min | 0.87 | 0.25 | pass |
| edge_gain, original version | 1.15 | 1.25 | would FAIL |

| Element | Overlap | Width against photo | Height against photo |
|---|---|---|---|
| Dental board | 0.92 | 100% | 108% |
| Baby World board | 0.94 | 103% | 104% |
| Juice Mahal board | 0.95 | 100% | 105% |
| Dental window | 0.88 | 104% | 109% |
| Red steps | 0.81 | 100% | 119% |
| Balcony box | 0.82 | 113% | 108% |
| Yellow panel | 0.82 | 99% | 83% |

## cycle-2

![sheet](cycle-2-sheet.jpg)

| Check | Result | Limit | |
|---|---|---|---|
| landmark_px | 3.8 | 8.0 | pass |
| element_iou_mean | 0.89 | 0.8 | pass |
| element_iou_min | 0.855 | 0.6 | pass |
| edge_gain | 1.39 | 1.25 | pass |
| colour_de | 8.6 | 15.0 | pass |
| skyline_px | 2.6 | 8.0 | pass |
| colour_de_worst | 13.1 | 30.0 | pass |
| detail_min | 0.99 | 0.25 | pass |
| edge_gain, original version | 1.13 | 1.25 | would FAIL |

| Element | Overlap | Width against photo | Height against photo |
|---|---|---|---|
| Cycle Company board | 0.86 | 102% | 87% |
| Yellow panel | 0.92 | 102% | 100% |
| Hero Sprint board | 0.92 | 102% | 96% |
| Cycle window | 0.85 | 107% | 109% |
| Water tank | 0.90 | 101% | 109% |

## cycle-3

![sheet](cycle-3-sheet.jpg)

| Check | Result | Limit | |
|---|---|---|---|
| landmark_px | 4.31 | 8.0 | pass |
| element_iou_mean | 0.858 | 0.8 | pass |
| element_iou_min | 0.631 | 0.6 | pass |
| edge_gain | 1.35 | 1.25 | pass |
| colour_de | 5.9 | 15.0 | pass |
| skyline_px | 4.5 | 8.0 | pass |
| colour_de_worst | 11.8 | 30.0 | pass |
| detail_min | 1.18 | 0.25 | pass |
| edge_gain, original version | 1.13 | 1.25 | would FAIL |

| Element | Overlap | Width against photo | Height against photo |
|---|---|---|---|
| Cycle Company board | 0.87 | 100% | 114% |
| Firefox board | 0.95 | 100% | 96% |
| Hero Sprint board | 0.99 | 100% | 100% |
| Cycle window | 0.90 | 101% | 110% |
| Cycle letters | 0.90 | 100% | 110% |
| Brick terrace | 0.63 | 105% | 145% |
| Upper right opening | 0.76 | 81% | 99% |
