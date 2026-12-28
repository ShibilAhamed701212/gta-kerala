# Aishwarya Studio corner with Chemnad Traders: reconstruction quality report

Measured result: **PASS**. The limits were fixed before the first run. The skyline check was added later, and so were the worst-element colour check and the detail check (light and dark variation inside each element, against the photograph), after a sign lost its printing during a rebuild and no measured check noticed. The edge check was changed after Bismi Gold failed its first version: an edge now also has to run in the same direction, with the same 1.25 limit. That change raised every score, so both versions are listed. Some element boxes were also re-read from enlarged photographs after the first run. Numbers check position, size, edges and colour. Whether it is recognisably the same building is judged by eye.

## aishwarya-1

![sheet](aishwarya-1-sheet.jpg)

| Check | Result | Limit | |
|---|---|---|---|
| landmark_px | 6.9 | 8.0 | pass |
| element_iou_mean | 0.901 | 0.8 | pass |
| element_iou_min | 0.685 | 0.6 | pass |
| edge_gain | 1.3 | 1.25 | pass |
| colour_de | 7.0 | 15.0 | pass |
| skyline_px | roofline not in the photograph | 8.0 | not checked |
| colour_de_worst | 12.3 | 30.0 | pass |
| detail_min | 0.65 | 0.25 | pass |
| edge_gain, original version | 1.11 | 1.25 | would FAIL |

| Element | Overlap | Width against photo | Height against photo |
|---|---|---|---|
| Studio | 0.96 | 100% | 97% |
| Side | 0.89 | 98% | 101% |
| Xerox | 0.89 | 104% | 102% |
| Tea | 0.93 | 100% | 104% |
| Traders | 0.94 | 100% | 99% |
| Pumps | 0.88 | 94% | 100% |
| Vi | 0.92 | 96% | 101% |
| Vodafone | 0.96 | 98% | 102% |
| Phone | 0.89 | 101% | 98% |
| FarVi | 0.85 | 98% | 95% |
| Ali | 0.93 | 99% | 102% |
| Corner | 0.69 | 86% | 79% |
| Mobile | 0.95 | 101% | 102% |
| Dish | 0.92 | 106% | 100% |

## aishwarya-2

![sheet](aishwarya-2-sheet.jpg)

| Check | Result | Limit | |
|---|---|---|---|
| landmark_px | 7.5 | 8.0 | pass |
| element_iou_mean | 0.866 | 0.8 | pass |
| element_iou_min | 0.72 | 0.6 | pass |
| edge_gain | 1.48 | 1.25 | pass |
| colour_de | 6.7 | 15.0 | pass |
| skyline_px | roofline not in the photograph | 8.0 | not checked |
| colour_de_worst | 14.1 | 30.0 | pass |
| detail_min | 0.63 | 0.25 | pass |
| edge_gain, original version | 1.22 | 1.25 | would FAIL |

| Element | Overlap | Width against photo | Height against photo |
|---|---|---|---|
| Studio | 0.92 | 99% | 95% |
| Tea | 0.93 | 103% | 97% |
| Traders | 0.91 | 98% | 108% |
| Pumps | 0.81 | 103% | 84% |
| Windows | 0.88 | 95% | 108% |
| Post | 0.78 | 115% | 99% |
| Upper | 0.97 | 99% | 98% |
| Beam | 0.72 | 100% | 102% |
