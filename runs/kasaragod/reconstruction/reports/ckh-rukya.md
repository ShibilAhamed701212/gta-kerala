# Mubarak, Peoples Cycle Toys, Medica Medical, C.K. Brothers and CKH Store / Rukya's Foot Wear corner: reconstruction quality report

Measured result: **REJECT**. The limits were fixed before the first run. The skyline check was added later, and so were the worst-element colour check and the detail check (light and dark variation inside each element, against the photograph), after a sign lost its printing during a rebuild and no measured check noticed. The edge check was changed after Bismi Gold failed its first version: an edge now also has to run in the same direction, with the same 1.25 limit. That change raised every score, so both versions are listed. Some element boxes were also re-read from enlarged photographs after the first run. Numbers check position, size, edges and colour. Whether it is recognisably the same building is judged by eye.

## mubarak-1

![sheet](mubarak-1-sheet.jpg)

| Check | Result | Limit | |
|---|---|---|---|
| landmark_px | 2.55 | 8.0 | pass |
| element_iou_mean | 0.925 | 0.8 | pass |
| element_iou_min | 0.864 | 0.6 | pass |
| edge_gain | 1.34 | 1.25 | pass |
| colour_de | 2.9 | 15.0 | pass |
| skyline_px | roofline not in the photograph | 8.0 | not checked |
| colour_de_worst | 5.3 | 30.0 | pass |
| detail_min | 0.96 | 0.25 | pass |
| edge_gain, original version | 1.11 | 1.25 | would FAIL |

| Element | Overlap | Width against photo | Height against photo |
|---|---|---|---|
| Peoples | 0.95 | 101% | 98% |
| Medica | 0.96 | 98% | 102% |
| Mubarak | 0.86 | 100% | 116% |

## mubarak-3

![sheet](mubarak-3-sheet.jpg)

| Check | Result | Limit | |
|---|---|---|---|
| landmark_px | 2.6 | 8.0 | pass |
| element_iou_mean | 0.95 | 0.8 | pass |
| element_iou_min | 0.927 | 0.6 | pass |
| edge_gain | 1.43 | 1.25 | pass |
| colour_de | 2.8 | 15.0 | pass |
| skyline_px | roofline not in the photograph | 8.0 | not checked |
| colour_de_worst | 5.3 | 30.0 | pass |
| detail_min | 0.92 | 0.25 | pass |
| edge_gain, original version | 1.17 | 1.25 | would FAIL |

| Element | Overlap | Width against photo | Height against photo |
|---|---|---|---|
| Peoples | 0.96 | 102% | 99% |
| Medica | 0.96 | 100% | 102% |
| Mubarak | 0.93 | 100% | 107% |

## mubarak-2

![sheet](mubarak-2-sheet.jpg)

| Check | Result | Limit | |
|---|---|---|---|
| landmark_px | 3.76 | 8.0 | pass |
| element_iou_mean | 0.866 | 0.8 | pass |
| element_iou_min | 0.681 | 0.6 | pass |
| edge_gain | 1.27 | 1.25 | pass |
| colour_de | 5.0 | 15.0 | pass |
| skyline_px | roofline not in the photograph | 8.0 | not checked |
| colour_de_worst | 20.3 | 30.0 | pass |
| detail_min | 0.37 | 0.25 | pass |
| edge_gain, original version | 1.15 | 1.25 | would FAIL |

| Element | Overlap | Width against photo | Height against photo |
|---|---|---|---|
| CKH | 0.96 | 99% | 101% |
| Brothers | 0.68 | 100% | 146% |
| Loft | 0.95 | 103% | 100% |

## mubarak-4

![sheet](mubarak-4-sheet.jpg)

| Check | Result | Limit | |
|---|---|---|---|
| landmark_px | 3.56 | 8.0 | pass |
| element_iou_mean | 0.9 | 0.8 | pass |
| element_iou_min | 0.832 | 0.6 | pass |
| edge_gain | 1.16 | 1.25 | FAIL |
| colour_de | 3.0 | 15.0 | pass |
| skyline_px | roofline not in the photograph | 8.0 | not checked |
| colour_de_worst | 6.9 | 30.0 | pass |
| detail_min | 1.05 | 0.25 | pass |
| edge_gain, original version | 1.06 | 1.25 | would FAIL |

| Element | Overlap | Width against photo | Height against photo |
|---|---|---|---|
| Mubarak | 0.94 | 102% | 100% |
| Return | 0.93 | 99% | 94% |
| Peoples | 0.83 | 111% | 108% |

## rukya-1

![sheet](rukya-1-sheet.jpg)

| Check | Result | Limit | |
|---|---|---|---|
| landmark_px | 3.56 | 8.0 | pass |
| element_iou_mean | 0.946 | 0.8 | pass |
| element_iou_min | 0.936 | 0.6 | pass |
| edge_gain | 1.38 | 1.25 | pass |
| colour_de | 7.6 | 15.0 | pass |
| skyline_px | roofline not in the photograph | 8.0 | not checked |
| colour_de_worst | 19.6 | 30.0 | pass |
| detail_min | 0.66 | 0.25 | pass |
| edge_gain, original version | 1.16 | 1.25 | would FAIL |

| Element | Overlap | Width against photo | Height against photo |
|---|---|---|---|
| Wood | 0.94 | 101% | 96% |
| Upper | 0.95 | 101% | 100% |
| Road | 0.94 | 102% | 104% |
| Cap | 0.96 | 100% | 102% |
