# Bhima Jewellers: reconstruction quality report

Measured result: **REJECT**. The limits were fixed before the first run. The skyline check was added later, and so were the worst-element colour check and the detail check (light and dark variation inside each element, against the photograph), after a sign lost its printing during a rebuild and no measured check noticed. The edge check was changed after Bismi Gold failed its first version: an edge now also has to run in the same direction, with the same 1.25 limit. That change raised every score, so both versions are listed. Some element boxes were also re-read from enlarged photographs after the first run. Numbers check position, size, edges and colour. Whether it is recognisably the same building is judged by eye.

## bhima-1

![sheet](bhima-1-sheet.jpg)

| Check | Result | Limit | |
|---|---|---|---|
| landmark_px | 3.98 | 8.0 | pass |
| element_iou_mean | 0.887 | 0.8 | pass |
| element_iou_min | 0.682 | 0.6 | pass |
| edge_gain | 1.68 | 1.25 | pass |
| colour_de | 5.9 | 15.0 | pass |
| skyline_px | 0.8 | 8.0 | pass |
| colour_de_worst | 16.5 | 30.0 | pass |
| detail_min | 0.93 | 0.25 | pass |
| edge_gain, original version | 1.3 | 1.25 | would pass |

| Element | Overlap | Width against photo | Height against photo |
|---|---|---|---|
| Tower | 0.97 | 98% | 100% |
| Return | 0.96 | 98% | 98% |
| Corner | 0.91 | 96% | 95% |
| Name | 0.87 | 102% | 104% |
| Wall | 0.93 | 94% | 101% |
| Hedge | 0.68 | 112% | 97% |

## bhima-2

![sheet](bhima-2-sheet.jpg)

| Check | Result | Limit | |
|---|---|---|---|
| landmark_px | 4.73 | 8.0 | pass |
| element_iou_mean | 0.902 | 0.8 | pass |
| element_iou_min | 0.669 | 0.6 | pass |
| edge_gain | 1.7 | 1.25 | pass |
| colour_de | 12.2 | 15.0 | pass |
| skyline_px | 3.0 | 8.0 | pass |
| colour_de_worst | 17.7 | 30.0 | pass |
| detail_min | 1.07 | 0.25 | pass |
| edge_gain, original version | 1.33 | 1.25 | would pass |

| Element | Overlap | Width against photo | Height against photo |
|---|---|---|---|
| Header | 0.96 | 99% | 98% |
| Return | 0.98 | 100% | 98% |
| Corner | 0.92 | 95% | 96% |
| Name | 0.91 | 99% | 105% |
| Wing | 0.96 | 97% | 101% |
| Canopy | 0.84 | 100% | 86% |
| Hedge | 0.67 | 102% | 110% |
| Wall | 0.98 | 100% | 98% |

## bhima-3

![sheet](bhima-3-sheet.jpg)

| Check | Result | Limit | |
|---|---|---|---|
| landmark_px | 5.25 | 8.0 | pass |
| element_iou_mean | 0.797 | 0.8 | FAIL |
| element_iou_min | 0.538 | 0.6 | FAIL |
| edge_gain | 1.86 | 1.25 | pass |
| colour_de | 4.1 | 15.0 | pass |
| skyline_px | 4.0 | 8.0 | pass |
| colour_de_worst | 20.9 | 30.0 | pass |
| detail_min | 1.21 | 0.25 | pass |
| edge_gain, original version | 1.42 | 1.25 | would pass |

| Element | Overlap | Width against photo | Height against photo |
|---|---|---|---|
| Header | 0.97 | 99% | 98% |
| Corner | 0.90 | 93% | 97% |
| Name | 0.96 | 101% | 103% |
| Canopy | 0.80 | 99% | 103% |
| Hedge | 0.76 | 91% | 99% |
| Stair | 0.67 | 119% | 113% |
| Glass | 0.78 | 103% | 111% |
| Wing | 0.54 | 160% | 100% |
