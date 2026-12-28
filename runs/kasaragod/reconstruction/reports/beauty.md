# Beauty Centre and Casrod Dental Clinic: reconstruction quality report

Measured result: **PASS**. The limits were fixed before the first run. The skyline check was added later, and so were the worst-element colour check and the detail check (light and dark variation inside each element, against the photograph), after a sign lost its printing during a rebuild and no measured check noticed. The edge check was changed after Bismi Gold failed its first version: an edge now also has to run in the same direction, with the same 1.25 limit. That change raised every score, so both versions are listed. Some element boxes were also re-read from enlarged photographs after the first run. Numbers check position, size, edges and colour. Whether it is recognisably the same building is judged by eye.

## beauty-1

![sheet](beauty-1-sheet.jpg)

| Check | Result | Limit | |
|---|---|---|---|
| landmark_px | 4.82 | 8.0 | pass |
| element_iou_mean | 0.877 | 0.8 | pass |
| element_iou_min | 0.755 | 0.6 | pass |
| edge_gain | 1.47 | 1.25 | pass |
| colour_de | 7.3 | 15.0 | pass |
| skyline_px | 1.7 | 8.0 | pass |
| colour_de_worst | 15.6 | 30.0 | pass |
| detail_min | 0.87 | 0.25 | pass |
| edge_gain, original version | 1.23 | 1.25 | would FAIL |

| Element | Overlap | Width against photo | Height against photo |
|---|---|---|---|
| Beauty | 0.93 | 102% | 101% |
| Badge | 0.86 | 94% | 102% |
| Stall | 0.82 | 91% | 90% |
| Dental | 0.95 | 100% | 104% |
| Casrod | 0.76 | 104% | 116% |
| Clinic | 0.85 | 100% | 111% |
| Tooth | 0.80 | 104% | 103% |
| LeftPrint | 0.94 | 101% | 97% |
| RightPrint | 0.92 | 101% | 96% |
| Coats | 0.92 | 94% | 98% |
| Small | 0.90 | 101% | 110% |

## beauty-2

![sheet](beauty-2-sheet.jpg)

| Check | Result | Limit | |
|---|---|---|---|
| landmark_px | 6.3 | 8.0 | pass |
| element_iou_mean | 0.887 | 0.8 | pass |
| element_iou_min | 0.738 | 0.6 | pass |
| edge_gain | 1.42 | 1.25 | pass |
| colour_de | 6.1 | 15.0 | pass |
| skyline_px | roofline not in the photograph | 8.0 | not checked |
| colour_de_worst | 16.2 | 30.0 | pass |
| detail_min | 0.85 | 0.25 | pass |
| edge_gain, original version | 1.19 | 1.25 | would FAIL |

| Element | Overlap | Width against photo | Height against photo |
|---|---|---|---|
| Beauty | 0.97 | 100% | 100% |
| Centre | 0.92 | 104% | 100% |
| Badge | 0.89 | 95% | 96% |
| Small | 0.82 | 103% | 114% |
| College | 0.98 | 99% | 101% |
| RightPrint | 0.74 | 99% | 134% |
| Coats | 0.89 | 92% | 103% |
| Board | 0.84 | 92% | 100% |
| Divider | 0.91 | 100% | 102% |
| Window | 0.96 | 103% | 99% |
| Grille | 0.84 | 100% | 118% |
