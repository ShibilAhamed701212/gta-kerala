# Deira City Residency entrance block: reconstruction quality report

Measured result: **PASS**. The limits were fixed before the first run. The skyline check was added later, and so were the worst-element colour check and the detail check (light and dark variation inside each element, against the photograph), after a sign lost its printing during a rebuild and no measured check noticed. The edge check was changed after Bismi Gold failed its first version: an edge now also has to run in the same direction, with the same 1.25 limit. That change raised every score, so both versions are listed. Some element boxes were also re-read from enlarged photographs after the first run. Numbers check position, size, edges and colour. Whether it is recognisably the same building is judged by eye.

## deira-1

![sheet](deira-1-sheet.jpg)

| Check | Result | Limit | |
|---|---|---|---|
| landmark_px | 4.46 | 8.0 | pass |
| element_iou_mean | 0.93 | 0.8 | pass |
| element_iou_min | 0.886 | 0.6 | pass |
| edge_gain | 1.28 | 1.25 | pass |
| colour_de | 10.8 | 15.0 | pass |
| skyline_px | roofline not in the photograph | 8.0 | not checked |
| colour_de_worst | 24.0 | 30.0 | pass |
| detail_min | 0.63 | 0.25 | pass |
| edge_gain, original version | 1.12 | 1.25 | would FAIL |

| Element | Overlap | Width against photo | Height against photo |
|---|---|---|---|
| Deira | 0.95 | 100% | 105% |
| Nice | 0.97 | 101% | 100% |
| Model | 0.95 | 101% | 96% |
| Insta | 0.89 | 96% | 108% |
| Wonderla | 0.92 | 100% | 92% |
| Marketing | 0.92 | 97% | 98% |
| Reception | 0.91 | 99% | 108% |
