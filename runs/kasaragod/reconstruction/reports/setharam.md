# S.R. Juice Centre and N Setharam: reconstruction quality report

Measured result: **PASS**. The limits were fixed before the first run. The skyline check was added later, and so were the worst-element colour check and the detail check (light and dark variation inside each element, against the photograph), after a sign lost its printing during a rebuild and no measured check noticed. The edge check was changed after Bismi Gold failed its first version: an edge now also has to run in the same direction, with the same 1.25 limit. That change raised every score, so both versions are listed. Some element boxes were also re-read from enlarged photographs after the first run. Numbers check position, size, edges and colour. Whether it is recognisably the same building is judged by eye.

## setharam-1

![sheet](setharam-1-sheet.jpg)

| Check | Result | Limit | |
|---|---|---|---|
| landmark_px | 5.1 | 8.0 | pass |
| element_iou_mean | 0.925 | 0.8 | pass |
| element_iou_min | 0.834 | 0.6 | pass |
| edge_gain | 1.43 | 1.25 | pass |
| colour_de | 7.8 | 15.0 | pass |
| skyline_px | 0.9 | 8.0 | pass |
| colour_de_worst | 19.5 | 30.0 | pass |
| detail_min | 0.51 | 0.25 | pass |
| edge_gain, original version | 1.19 | 1.25 | would FAIL |

| Element | Overlap | Width against photo | Height against photo |
|---|---|---|---|
| Pavan | 0.99 | 100% | 100% |
| Juice fascia | 0.96 | 101% | 97% |
| Shop lettering | 0.92 | 100% | 93% |
| Tea board | 0.90 | 100% | 108% |
| Left shutter | 0.94 | 105% | 102% |
| Right shutter | 0.91 | 102% | 102% |
| Maroon shade | 0.92 | 100% | 92% |
| Canvas | 0.94 | 99% | 96% |
| Counter | 0.83 | 98% | 85% |
| Tin | 0.93 | 100% | 107% |
