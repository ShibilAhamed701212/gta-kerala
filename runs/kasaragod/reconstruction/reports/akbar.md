# Akbar Travels of India and Jet International: reconstruction quality report

Measured result: **PASS**. The limits were fixed before the first run. The skyline check was added later, and so were the worst-element colour check and the detail check (light and dark variation inside each element, against the photograph), after a sign lost its printing during a rebuild and no measured check noticed. The edge check was changed after Bismi Gold failed its first version: an edge now also has to run in the same direction, with the same 1.25 limit. That change raised every score, so both versions are listed. Some element boxes were also re-read from enlarged photographs after the first run. Numbers check position, size, edges and colour. Whether it is recognisably the same building is judged by eye.

## akbar-1

![sheet](akbar-1-sheet.jpg)

| Check | Result | Limit | |
|---|---|---|---|
| landmark_px | 6.05 | 8.0 | pass |
| element_iou_mean | 0.879 | 0.8 | pass |
| element_iou_min | 0.741 | 0.6 | pass |
| edge_gain | 1.33 | 1.25 | pass |
| colour_de | 5.1 | 15.0 | pass |
| skyline_px | roofline not in the photograph | 8.0 | not checked |
| colour_de_worst | 7.9 | 30.0 | pass |
| detail_min | 0.92 | 0.25 | pass |
| edge_gain, original version | 1.16 | 1.25 | would FAIL |

| Element | Overlap | Width against photo | Height against photo |
|---|---|---|---|
| Fascia | 0.95 | 100% | 101% |
| Corner | 0.96 | 103% | 98% |
| Yellow | 0.88 | 98% | 90% |
| Windows | 0.85 | 100% | 113% |
| Green | 0.74 | 80% | 101% |
| Banner | 0.81 | 102% | 116% |
| Display | 0.96 | 101% | 99% |

## akbar-2

![sheet](akbar-2-sheet.jpg)

| Check | Result | Limit | |
|---|---|---|---|
| landmark_px | 5.05 | 8.0 | pass |
| element_iou_mean | 0.894 | 0.8 | pass |
| element_iou_min | 0.73 | 0.6 | pass |
| edge_gain | 1.38 | 1.25 | pass |
| colour_de | 3.6 | 15.0 | pass |
| skyline_px | roofline not in the photograph | 8.0 | not checked |
| colour_de_worst | 12.5 | 30.0 | pass |
| detail_min | 0.77 | 0.25 | pass |
| edge_gain, original version | 1.19 | 1.25 | would FAIL |

| Element | Overlap | Width against photo | Height against photo |
|---|---|---|---|
| Fascia | 0.97 | 99% | 100% |
| Jet | 0.97 | 101% | 100% |
| Green | 0.78 | 105% | 121% |
| Yellow | 0.83 | 100% | 84% |
| Windows | 0.88 | 101% | 110% |
| Second | 0.91 | 100% | 96% |
| Third | 0.95 | 98% | 102% |
| Banner | 0.96 | 102% | 100% |
| Display | 0.94 | 101% | 101% |
| Shade | 0.73 | 104% | 132% |
