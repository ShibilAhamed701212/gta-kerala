# Aramana Silks Bazar: reconstruction quality report

Measured result: **PASS**. The limits were fixed before the first run. The skyline check was added later, and so were the worst-element colour check and the detail check (light and dark variation inside each element, against the photograph), after a sign lost its printing during a rebuild and no measured check noticed. The edge check was changed after Bismi Gold failed its first version: an edge now also has to run in the same direction, with the same 1.25 limit. That change raised every score, so both versions are listed. Some element boxes were also re-read from enlarged photographs after the first run. Numbers check position, size, edges and colour. Whether it is recognisably the same building is judged by eye.

## silks-1

![sheet](silks-1-sheet.jpg)

| Check | Result | Limit | |
|---|---|---|---|
| landmark_px | 3.82 | 8.0 | pass |
| element_iou_mean | 0.914 | 0.8 | pass |
| element_iou_min | 0.811 | 0.6 | pass |
| edge_gain | 1.5 | 1.25 | pass |
| colour_de | 8.7 | 15.0 | pass |
| skyline_px | roofline not in the photograph | 8.0 | not checked |
| colour_de_worst | 16.9 | 30.0 | pass |
| detail_min | 0.64 | 0.25 | pass |
| edge_gain, original version | 1.25 | 1.25 | would pass |

| Element | Overlap | Width against photo | Height against photo |
|---|---|---|---|
| Aramana | 0.96 | 102% | 102% |
| Silks | 0.90 | 102% | 104% |
| Bazar | 0.95 | 100% | 104% |
| Crossbeam | 0.92 | 99% | 106% |
| Louvers | 0.91 | 103% | 107% |
| Curtains | 0.93 | 101% | 106% |
| West | 0.93 | 102% | 99% |
| East | 0.94 | 106% | 100% |
| Terminal | 0.81 | 122% | 100% |
| Offer | 0.89 | 103% | 109% |
| Display | 0.92 | 105% | 100% |
| Step | 0.92 | 103% | 106% |
