# K R & Sons, Madeena Medicals, A.R., Thahira Medicals, Suit Well and KeyeM: reconstruction quality report

Measured result: **REJECT**. The limits were fixed before the first run. The skyline check was added later, and so were the worst-element colour check and the detail check (light and dark variation inside each element, against the photograph), after a sign lost its printing during a rebuild and no measured check noticed. The edge check was changed after Bismi Gold failed its first version: an edge now also has to run in the same direction, with the same 1.25 limit. That change raised every score, so both versions are listed. Some element boxes were also re-read from enlarged photographs after the first run. Numbers check position, size, edges and colour. Whether it is recognisably the same building is judged by eye.

## w122

![sheet](w122-sheet.jpg)

| Check | Result | Limit | |
|---|---|---|---|
| landmark_px | 5.36 | 8.0 | pass |
| element_iou_mean | 0.752 | 0.8 | FAIL |
| element_iou_min | 0.396 | 0.6 | FAIL |
| edge_gain | 1.07 | 1.25 | FAIL |
| colour_de | 2.1 | 15.0 | pass |
| skyline_px | roofline not in the photograph | 8.0 | not checked |
| colour_de_worst | 10.6 | 30.0 | pass |
| detail_min | 1.15 | 0.25 | pass |
| edge_gain, original version | 1.02 | 1.25 | would FAIL |

| Element | Overlap | Width against photo | Height against photo |
|---|---|---|---|
| KR | 0.97 | 99% | 100% |
| Madeena | 0.89 | 100% | 95% |
| Thahira | 0.40 | 69% | 86% |

## w124

![sheet](w124-sheet.jpg)

| Check | Result | Limit | |
|---|---|---|---|
| landmark_px | 3.99 | 8.0 | pass |
| element_iou_mean | 0.842 | 0.8 | pass |
| element_iou_min | 0.764 | 0.6 | pass |
| edge_gain | 1.11 | 1.25 | FAIL |
| colour_de | 9.2 | 15.0 | pass |
| skyline_px | roofline not in the photograph | 8.0 | not checked |
| colour_de_worst | 13.3 | 30.0 | pass |
| detail_min | 1.2 | 0.25 | pass |
| edge_gain, original version | 1.02 | 1.25 | would FAIL |

| Element | Overlap | Width against photo | Height against photo |
|---|---|---|---|
| Thahira | 0.76 | 96% | 110% |
| Suit | 0.81 | 92% | 96% |
| Keyem | 0.96 | 101% | 98% |
