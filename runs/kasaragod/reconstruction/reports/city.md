# City Stores and Hi-Mark Flowers, Mark Trade Centre: reconstruction quality report

Measured result: **REJECT**. The limits were fixed before the first run. The skyline check was added later, and so were the worst-element colour check and the detail check (light and dark variation inside each element, against the photograph), after a sign lost its printing during a rebuild and no measured check noticed. The edge check was changed after Bismi Gold failed its first version: an edge now also has to run in the same direction, with the same 1.25 limit. That change raised every score, so both versions are listed. Some element boxes were also re-read from enlarged photographs after the first run. Numbers check position, size, edges and colour. Whether it is recognisably the same building is judged by eye.

## city-1

![sheet](city-1-sheet.jpg)

| Check | Result | Limit | |
|---|---|---|---|
| landmark_px | 2.59 | 8.0 | pass |
| element_iou_mean | 0.972 | 0.8 | pass |
| element_iou_min | 0.937 | 0.6 | pass |
| edge_gain | 1.24 | 1.25 | FAIL |
| colour_de | 9.0 | 15.0 | pass |
| skyline_px | roofline not in the photograph | 8.0 | not checked |
| colour_de_worst | 16.2 | 30.0 | pass |
| detail_min | 0.53 | 0.25 | pass |
| edge_gain, original version | 1.11 | 1.25 | would FAIL |

| Element | Overlap | Width against photo | Height against photo |
|---|---|---|---|
| HiMark | 0.94 | 100% | 94% |
| Family | 0.98 | 100% | 99% |
| City | 0.98 | 101% | 99% |
| Blue | 0.99 | 100% | 99% |

## city-2

![sheet](city-2-sheet.jpg)

| Check | Result | Limit | |
|---|---|---|---|
| landmark_px | 2.29 | 8.0 | pass |
| element_iou_mean | 0.884 | 0.8 | pass |
| element_iou_min | 0.831 | 0.6 | pass |
| edge_gain | 1.31 | 1.25 | pass |
| colour_de | 4.1 | 15.0 | pass |
| skyline_px | roofline not in the photograph | 8.0 | not checked |
| colour_de_worst | 9.6 | 30.0 | pass |
| detail_min | 0.77 | 0.25 | pass |
| edge_gain, original version | 1.14 | 1.25 | would FAIL |

| Element | Overlap | Width against photo | Height against photo |
|---|---|---|---|
| City | 0.89 | 99% | 90% |
| Right | 0.89 | 100% | 89% |
| Family | 0.93 | 98% | 94% |
| Shelf | 0.83 | 100% | 118% |
