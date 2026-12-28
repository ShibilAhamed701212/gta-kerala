# SBI, Kallarackal's: reconstruction quality report

Measured result: **PASS**. The limits were fixed before the first run. The skyline check was added later, and so were the worst-element colour check and the detail check (light and dark variation inside each element, against the photograph), after a sign lost its printing during a rebuild and no measured check noticed. The edge check was changed after Bismi Gold failed its first version: an edge now also has to run in the same direction, with the same 1.25 limit. That change raised every score, so both versions are listed. Some element boxes were also re-read from enlarged photographs after the first run. Numbers check position, size, edges and colour. Whether it is recognisably the same building is judged by eye.

## sbi-1

![sheet](sbi-1-sheet.jpg)

| Check | Result | Limit | |
|---|---|---|---|
| landmark_px | 6.0 | 8.0 | pass |
| element_iou_mean | 0.88 | 0.8 | pass |
| element_iou_min | 0.694 | 0.6 | pass |
| edge_gain | 1.59 | 1.25 | pass |
| colour_de | 5.2 | 15.0 | pass |
| skyline_px | 0.7 | 8.0 | pass |
| colour_de_worst | 10.3 | 30.0 | pass |
| detail_min | 0.62 | 0.25 | pass |
| edge_gain, original version | 1.29 | 1.25 | would pass |

| Element | Overlap | Width against photo | Height against photo |
|---|---|---|---|
| Main SBI board | 0.89 | 100% | 91% |
| Old restaurant board | 0.85 | 101% | 98% |
| Side SBI board | 0.95 | 100% | 99% |
| E-corner board | 0.93 | 101% | 103% |
| Inner SBI board | 0.88 | 99% | 101% |
| Name in letters | 0.91 | 99% | 106% |
| Lower left window | 0.91 | 107% | 102% |
| Upper left window | 0.94 | 105% | 99% |
| Canopy | 0.69 | 106% | 110% |
| Blue string, left | 0.83 | 102% | 103% |
| Upper right window | 0.91 | 106% | 104% |
