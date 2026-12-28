# A.K. Brothers to K. Kannan & Sons: reconstruction quality report

Measured result: **REJECT**. The limits were fixed before the first run. The skyline check was added later, and so were the worst-element colour check and the detail check (light and dark variation inside each element, against the photograph), after a sign lost its printing during a rebuild and no measured check noticed. The edge check was changed after Bismi Gold failed its first version: an edge now also has to run in the same direction, with the same 1.25 limit. That change raised every score, so both versions are listed. Some element boxes were also re-read from enlarged photographs after the first run. Numbers check position, size, edges and colour. Whether it is recognisably the same building is judged by eye.

## kannan-1

![sheet](kannan-1-sheet.jpg)

| Check | Result | Limit | |
|---|---|---|---|
| landmark_px | 2.28 | 8.0 | pass |
| element_iou_mean | 0.969 | 0.8 | pass |
| element_iou_min | 0.944 | 0.6 | pass |
| edge_gain | 1.21 | 1.25 | FAIL |
| colour_de | 4.5 | 15.0 | pass |
| skyline_px | roofline not in the photograph | 8.0 | not checked |
| colour_de_worst | 6.5 | 30.0 | pass |
| detail_min | 0.6 | 0.25 | pass |
| edge_gain, original version | 1.07 | 1.25 | would FAIL |

| Element | Overlap | Width against photo | Height against photo |
|---|---|---|---|
| AK Malayalam | 0.98 | 100% | 101% |
| AK English | 0.98 | 99% | 99% |
| Cloth merchant | 0.99 | 100% | 100% |
| Blue tarp | 0.94 | 100% | 98% |
| Tool strip | 0.98 | 100% | 101% |
| Mumbai | 0.95 | 100% | 104% |

## kannan-2

![sheet](kannan-2-sheet.jpg)

| Check | Result | Limit | |
|---|---|---|---|
| landmark_px | 3.19 | 8.0 | pass |
| element_iou_mean | 0.914 | 0.8 | pass |
| element_iou_min | 0.875 | 0.6 | pass |
| edge_gain | 1.33 | 1.25 | pass |
| colour_de | 8.7 | 15.0 | pass |
| skyline_px | roofline not in the photograph | 8.0 | not checked |
| colour_de_worst | 15.5 | 30.0 | pass |
| detail_min | 0.58 | 0.25 | pass |
| edge_gain, original version | 1.12 | 1.25 | would FAIL |

| Element | Overlap | Width against photo | Height against photo |
|---|---|---|---|
| AK English | 0.90 | 95% | 103% |
| Mumbai | 0.93 | 101% | 102% |
| Kajal | 0.97 | 101% | 100% |
| City | 0.91 | 103% | 98% |
| Mumbai parapet | 0.88 | 101% | 108% |
| Upper blue | 0.89 | 101% | 93% |

## kannan-3

![sheet](kannan-3-sheet.jpg)

| Check | Result | Limit | |
|---|---|---|---|
| landmark_px | 2.26 | 8.0 | pass |
| element_iou_mean | 0.893 | 0.8 | pass |
| element_iou_min | 0.675 | 0.6 | pass |
| edge_gain | 1.28 | 1.25 | pass |
| colour_de | 10.6 | 15.0 | pass |
| skyline_px | roofline not in the photograph | 8.0 | not checked |
| colour_de_worst | 17.3 | 30.0 | pass |
| detail_min | 0.3 | 0.25 | pass |
| edge_gain, original version | 1.11 | 1.25 | would FAIL |

| Element | Overlap | Width against photo | Height against photo |
|---|---|---|---|
| Mumbai | 0.95 | 99% | 96% |
| Kajal | 0.92 | 101% | 93% |
| City | 0.95 | 101% | 100% |
| Amano | 0.95 | 101% | 95% |
| Upper blue | 0.97 | 101% | 98% |
| Ironing | 0.97 | 101% | 98% |
| Sewing | 0.99 | 100% | 99% |
| Kannan trays | 0.95 | 101% | 102% |
| Trim | 0.79 | 99% | 125% |
| Name | 0.91 | 96% | 106% |
| Relief 3 | 0.69 | 92% | 93% |
| Relief 5 | 0.68 | 101% | 98% |

## kannan-4

![sheet](kannan-4-sheet.jpg)

| Check | Result | Limit | |
|---|---|---|---|
| landmark_px | 2.16 | 8.0 | pass |
| element_iou_mean | 0.888 | 0.8 | pass |
| element_iou_min | 0.69 | 0.6 | pass |
| edge_gain | 1.51 | 1.25 | pass |
| colour_de | 8.6 | 15.0 | pass |
| skyline_px | roofline not in the photograph | 8.0 | not checked |
| colour_de_worst | 17.4 | 30.0 | pass |
| detail_min | 0.31 | 0.25 | pass |
| edge_gain, original version | 1.21 | 1.25 | would FAIL |

| Element | Overlap | Width against photo | Height against photo |
|---|---|---|---|
| City | 0.92 | 98% | 94% |
| Upper blue | 0.94 | 98% | 96% |
| Ironing | 0.81 | 99% | 92% |
| Sewing | 0.97 | 102% | 101% |
| Kannan trays | 0.97 | 99% | 98% |
| Name | 0.94 | 101% | 94% |
| Trim | 0.89 | 101% | 109% |
| Blue tin | 0.83 | 112% | 106% |
| Tailors | 0.97 | 102% | 101% |
| Footwear | 0.93 | 101% | 96% |
| Relief 5 | 0.80 | 100% | 91% |
| Relief 6 | 0.69 | 93% | 87% |
