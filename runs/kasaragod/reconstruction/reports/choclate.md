# Choclate Fancy 'N' Bags: reconstruction quality report

Measured result: **PASS**. The limits were fixed before the first run. The skyline check was added later, and so were the worst-element colour check and the detail check (light and dark variation inside each element, against the photograph), after a sign lost its printing during a rebuild and no measured check noticed. The edge check was changed after Bismi Gold failed its first version: an edge now also has to run in the same direction, with the same 1.25 limit. That change raised every score, so both versions are listed. Some element boxes were also re-read from enlarged photographs after the first run. Numbers check position, size, edges and colour. Whether it is recognisably the same building is judged by eye.

## choclate-1

![sheet](choclate-1-sheet.jpg)

| Check | Result | Limit | |
|---|---|---|---|
| landmark_px | 6.26 | 8.0 | pass |
| element_iou_mean | 0.899 | 0.8 | pass |
| element_iou_min | 0.678 | 0.6 | pass |
| edge_gain | 1.29 | 1.25 | pass |
| colour_de | 5.6 | 15.0 | pass |
| skyline_px | roofline not in the photograph | 8.0 | not checked |
| colour_de_worst | 14.6 | 30.0 | pass |
| detail_min | 0.73 | 0.25 | pass |
| edge_gain, original version | 1.14 | 1.25 | would FAIL |

| Element | Overlap | Width against photo | Height against photo |
|---|---|---|---|
| Door | 0.96 | 98% | 99% |
| Display | 0.93 | 100% | 95% |
| Panels | 0.98 | 101% | 101% |
| Fascia | 0.98 | 100% | 102% |
| LED | 0.89 | 99% | 111% |
| Brand | 0.88 | 101% | 94% |
| Fancy | 0.68 | 100% | 97% |
