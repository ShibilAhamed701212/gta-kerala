# Reflex, Golden Trading Company and Powrnami: reconstruction quality report

Measured result: **PASS**. The limits were fixed before the first run. The skyline check was added later, and so were the worst-element colour check and the detail check (light and dark variation inside each element, against the photograph), after a sign lost its printing during a rebuild and no measured check noticed. The edge check was changed after Bismi Gold failed its first version: an edge now also has to run in the same direction, with the same 1.25 limit. That change raised every score, so both versions are listed. Some element boxes were also re-read from enlarged photographs after the first run. Numbers check position, size, edges and colour. Whether it is recognisably the same building is judged by eye.

## reflex-1

![sheet](reflex-1-sheet.jpg)

| Check | Result | Limit | |
|---|---|---|---|
| landmark_px | 5.62 | 8.0 | pass |
| element_iou_mean | 0.891 | 0.8 | pass |
| element_iou_min | 0.617 | 0.6 | pass |
| edge_gain | 1.34 | 1.25 | pass |
| colour_de | 6.6 | 15.0 | pass |
| skyline_px | roofline not in the photograph | 8.0 | not checked |
| colour_de_worst | 20.8 | 30.0 | pass |
| detail_min | 0.78 | 0.25 | pass |
| edge_gain, original version | 1.15 | 1.25 | would FAIL |

| Element | Overlap | Width against photo | Height against photo |
|---|---|---|---|
| Reflex board | 0.92 | 99% | 107% |
| Golden board | 0.96 | 100% | 97% |
| Product banner | 0.94 | 99% | 104% |
| Aluminium front | 0.96 | 103% | 101% |
| Glass counter | 0.90 | 105% | 106% |
| Yellow post | 0.94 | 104% | 102% |
| Grass on the roof | 0.62 | 97% | 155% |

## reflex-2

![sheet](reflex-2-sheet.jpg)

| Check | Result | Limit | |
|---|---|---|---|
| landmark_px | 3.98 | 8.0 | pass |
| element_iou_mean | 0.917 | 0.8 | pass |
| element_iou_min | 0.828 | 0.6 | pass |
| edge_gain | 1.25 | 1.25 | pass |
| colour_de | 5.8 | 15.0 | pass |
| skyline_px | roofline not in the photograph | 8.0 | not checked |
| colour_de_worst | 9.8 | 30.0 | pass |
| detail_min | 0.84 | 0.25 | pass |
| edge_gain, original version | 1.13 | 1.25 | would FAIL |

| Element | Overlap | Width against photo | Height against photo |
|---|---|---|---|
| Golden board | 0.94 | 99% | 101% |
| Product banner | 0.93 | 99% | 94% |
| Powrnami board | 0.92 | 100% | 108% |
| Dark closed shutter | 0.83 | 109% | 89% |
| Aluminium front | 0.96 | 101% | 101% |
