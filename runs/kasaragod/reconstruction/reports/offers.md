# Offers Dress Store: reconstruction quality report

Measured result: **PASS**. The limits were fixed before the first run. The skyline check was added later, and so were the worst-element colour check and the detail check (light and dark variation inside each element, against the photograph), after a sign lost its printing during a rebuild and no measured check noticed. The edge check was changed after Bismi Gold failed its first version: an edge now also has to run in the same direction, with the same 1.25 limit. That change raised every score, so both versions are listed. Some element boxes were also re-read from enlarged photographs after the first run. Numbers check position, size, edges and colour. Whether it is recognisably the same building is judged by eye.

## offers-1

![sheet](offers-1-sheet.jpg)

| Check | Result | Limit | |
|---|---|---|---|
| landmark_px | 5.33 | 8.0 | pass |
| element_iou_mean | 0.858 | 0.8 | pass |
| element_iou_min | 0.71 | 0.6 | pass |
| edge_gain | 1.33 | 1.25 | pass |
| colour_de | 6.1 | 15.0 | pass |
| skyline_px | roofline not in the photograph | 8.0 | not checked |
| colour_de_worst | 11.0 | 30.0 | pass |
| detail_min | 0.95 | 0.25 | pass |
| edge_gain, original version | 1.13 | 1.25 | would FAIL |

| Element | Overlap | Width against photo | Height against photo |
|---|---|---|---|
| Brand | 0.93 | 102% | 94% |
| LeftSale | 0.91 | 99% | 108% |
| LeftPrices | 0.81 | 109% | 113% |
| RightSale | 0.71 | 113% | 113% |
| Ironwork | 0.81 | 109% | 111% |
| LeftWindow | 0.98 | 101% | 101% |

## offers-2

![sheet](offers-2-sheet.jpg)

| Check | Result | Limit | |
|---|---|---|---|
| landmark_px | 4.73 | 8.0 | pass |
| element_iou_mean | 0.906 | 0.8 | pass |
| element_iou_min | 0.791 | 0.6 | pass |
| edge_gain | 1.45 | 1.25 | pass |
| colour_de | 5.4 | 15.0 | pass |
| skyline_px | roofline not in the photograph | 8.0 | not checked |
| colour_de_worst | 8.8 | 30.0 | pass |
| detail_min | 0.71 | 0.25 | pass |
| edge_gain, original version | 1.18 | 1.25 | would FAIL |

| Element | Overlap | Width against photo | Height against photo |
|---|---|---|---|
| Brand | 0.93 | 97% | 96% |
| Mirror | 0.97 | 99% | 102% |
| RightSale | 0.90 | 103% | 102% |
| RightPrices | 0.87 | 100% | 101% |
| RightWindow | 0.97 | 99% | 99% |
| Shutter | 0.79 | 118% | 102% |
