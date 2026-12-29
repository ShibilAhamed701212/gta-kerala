# Madeena Gulf Tech and the tiled shops east of Canara ATM: reconstruction quality report

Measured result: **REJECT**. The limits were fixed before the first run. The skyline check was added later, and so were the worst-element colour check and the detail check (light and dark variation inside each element, against the photograph), after a sign lost its printing during a rebuild and no measured check noticed. The edge check was changed after Bismi Gold failed its first version: an edge now also has to run in the same direction, with the same 1.25 limit. That change raised every score, so both versions are listed. Some element boxes were also re-read from enlarged photographs after the first run. Numbers check position, size, edges and colour. Whether it is recognisably the same building is judged by eye.

## w095

![sheet](w095-sheet.jpg)

| Check | Result | Limit | |
|---|---|---|---|
| landmark_px | 4.26 | 8.0 | pass |
| element_iou_mean | 0.752 | 0.8 | FAIL |
| element_iou_min | 0.429 | 0.6 | FAIL |
| edge_gain | 1.16 | 1.25 | FAIL |
| colour_de | 10.3 | 15.0 | pass |
| skyline_px | roofline not in the photograph | 8.0 | not checked |
| colour_de_worst | 15.8 | 30.0 | pass |
| detail_min | 0.89 | 0.25 | pass |
| edge_gain, original version | 1.07 | 1.25 | would FAIL |

| Element | Overlap | Width against photo | Height against photo |
|---|---|---|---|
| Board | 0.94 | 102% | 96% |
| Fashion | 0.95 | 99% | 95% |
| Tin | 0.63 | 135% | 98% |
| Rust | 0.68 | 130% | 86% |
| Glass | 0.79 | 100% | 123% |
| Bars | 0.86 | 102% | 88% |
| Dress | 0.73 | 109% | 100% |
| Pillar | 0.43 | 118% | 197% |
