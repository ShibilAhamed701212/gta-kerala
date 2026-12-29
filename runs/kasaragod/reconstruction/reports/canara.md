# Canara to Mangalore Fruit Stall: reconstruction quality report

Measured result: **REJECT**. The limits were fixed before the first run. The skyline check was added later, and so were the worst-element colour check and the detail check (light and dark variation inside each element, against the photograph), after a sign lost its printing during a rebuild and no measured check noticed. The edge check was changed after Bismi Gold failed its first version: an edge now also has to run in the same direction, with the same 1.25 limit. That change raised every score, so both versions are listed. Some element boxes were also re-read from enlarged photographs after the first run. Numbers check position, size, edges and colour. Whether it is recognisably the same building is judged by eye.

## p007

![sheet](p007-sheet.jpg)

| Check | Result | Limit | |
|---|---|---|---|
| landmark_px | 4.15 | 8.0 | pass |
| element_iou_mean | 0.923 | 0.8 | pass |
| element_iou_min | 0.855 | 0.6 | pass |
| edge_gain | 1.21 | 1.25 | FAIL |
| colour_de | 7.0 | 15.0 | pass |
| skyline_px | roofline not in the photograph | 8.0 | not checked |
| colour_de_worst | 7.7 | 30.0 | pass |
| detail_min | 0.73 | 0.25 | pass |
| edge_gain, original version | 1.09 | 1.25 | would FAIL |

| Element | Overlap | Width against photo | Height against photo |
|---|---|---|---|
| Nav | 0.94 | 101% | 95% |
| Ananda | 0.91 | 104% | 98% |
| Soumya | 0.98 | 100% | 101% |
| Fruit | 0.92 | 100% | 93% |
| Brick | 0.93 | 100% | 94% |
| Cover | 0.85 | 103% | 113% |

## p008

![sheet](p008-sheet.jpg)

| Check | Result | Limit | |
|---|---|---|---|
| landmark_px | 7.28 | 8.0 | pass |
| element_iou_mean | 0.881 | 0.8 | pass |
| element_iou_min | 0.775 | 0.6 | pass |
| edge_gain | 1.35 | 1.25 | pass |
| colour_de | 6.4 | 15.0 | pass |
| skyline_px | roofline not in the photograph | 8.0 | not checked |
| colour_de_worst | 20.7 | 30.0 | pass |
| detail_min | 0.69 | 0.25 | pass |
| edge_gain, original version | 1.13 | 1.25 | would FAIL |

| Element | Overlap | Width against photo | Height against photo |
|---|---|---|---|
| Nav | 0.90 | 103% | 92% |
| Gold | 0.90 | 100% | 90% |
| Pudi | 0.96 | 102% | 102% |
| Ananda | 0.89 | 99% | 90% |
| Shutter | 0.86 | 108% | 101% |
| Barrels | 0.78 | 89% | 107% |

## p009

![sheet](p009-sheet.jpg)

| Check | Result | Limit | |
|---|---|---|---|
| landmark_px | 5.18 | 8.0 | pass |
| element_iou_mean | 0.917 | 0.8 | pass |
| element_iou_min | 0.842 | 0.6 | pass |
| edge_gain | 1.33 | 1.25 | pass |
| colour_de | 8.8 | 15.0 | pass |
| skyline_px | roofline not in the photograph | 8.0 | not checked |
| colour_de_worst | 9.9 | 30.0 | pass |
| detail_min | 0.45 | 0.25 | pass |
| edge_gain, original version | 1.16 | 1.25 | would FAIL |

| Element | Overlap | Width against photo | Height against photo |
|---|---|---|---|
| Pudi | 0.99 | 100% | 101% |
| Canara | 0.84 | 99% | 85% |
| Rail | 0.93 | 102% | 95% |
| Door | 0.90 | 103% | 106% |

## p010

![sheet](p010-sheet.jpg)

| Check | Result | Limit | |
|---|---|---|---|
| landmark_px | 5.93 | 8.0 | pass |
| element_iou_mean | 0.883 | 0.8 | pass |
| element_iou_min | 0.713 | 0.6 | pass |
| edge_gain | 1.27 | 1.25 | pass |
| colour_de | 6.7 | 15.0 | pass |
| skyline_px | roofline not in the photograph | 8.0 | not checked |
| colour_de_worst | 12.8 | 30.0 | pass |
| detail_min | 0.64 | 0.25 | pass |
| edge_gain, original version | 1.14 | 1.25 | would FAIL |

| Element | Overlap | Width against photo | Height against photo |
|---|---|---|---|
| Pudi | 0.97 | 99% | 99% |
| Canara | 0.90 | 100% | 110% |
| Rail | 0.71 | 101% | 139% |
| Door | 0.94 | 97% | 101% |
