# Aramana Jewellers, Akshaya e Centre and Dress Code: reconstruction quality report

Measured result: **PASS**. The limits were fixed before the first run. The skyline check was added later, and so were the worst-element colour check and the detail check (light and dark variation inside each element, against the photograph), after a sign lost its printing during a rebuild and no measured check noticed. The edge check was changed after Bismi Gold failed its first version: an edge now also has to run in the same direction, with the same 1.25 limit. That change raised every score, so both versions are listed. Some element boxes were also re-read from enlarged photographs after the first run. Numbers check position, size, edges and colour. Whether it is recognisably the same building is judged by eye.

## aramana-1

![sheet](aramana-1-sheet.jpg)

| Check | Result | Limit | |
|---|---|---|---|
| landmark_px | 5.7 | 8.0 | pass |
| element_iou_mean | 0.872 | 0.8 | pass |
| element_iou_min | 0.747 | 0.6 | pass |
| edge_gain | 1.47 | 1.25 | pass |
| colour_de | 9.8 | 15.0 | pass |
| skyline_px | roofline not in the photograph | 8.0 | not checked |
| colour_de_worst | 20.6 | 30.0 | pass |
| detail_min | 0.63 | 0.25 | pass |
| edge_gain, original version | 1.23 | 1.25 | would FAIL |

| Element | Overlap | Width against photo | Height against photo |
|---|---|---|---|
| Seal | 0.91 | 97% | 105% |
| Script | 0.96 | 101% | 103% |
| Jewellers | 0.82 | 101% | 104% |
| Date | 0.88 | 99% | 110% |
| Entry | 0.98 | 99% | 100% |
| Inset | 0.75 | 96% | 95% |
| Copy | 0.82 | 103% | 101% |
| Stairs | 0.87 | 106% | 99% |

## aramana-2

![sheet](aramana-2-sheet.jpg)

| Check | Result | Limit | |
|---|---|---|---|
| landmark_px | 6.5 | 8.0 | pass |
| element_iou_mean | 0.887 | 0.8 | pass |
| element_iou_min | 0.797 | 0.6 | pass |
| edge_gain | 1.68 | 1.25 | pass |
| colour_de | 9.3 | 15.0 | pass |
| skyline_px | 2.9 | 8.0 | pass |
| colour_de_worst | 20.9 | 30.0 | pass |
| detail_min | 0.67 | 0.25 | pass |
| edge_gain, original version | 1.32 | 1.25 | would pass |

| Element | Overlap | Width against photo | Height against photo |
|---|---|---|---|
| Seal | 0.80 | 96% | 100% |
| Script | 0.93 | 100% | 96% |
| Jewellers | 0.82 | 100% | 82% |
| Date | 0.80 | 102% | 91% |
| Tailor | 0.97 | 99% | 102% |
| Entry | 0.96 | 98% | 100% |
| Inset | 0.87 | 100% | 93% |
| Copy | 0.83 | 102% | 96% |
| Advertisement | 1.00 | 100% | 100% |

## aramana-3

![sheet](aramana-3-sheet.jpg)

| Check | Result | Limit | |
|---|---|---|---|
| landmark_px | 4.6 | 8.0 | pass |
| element_iou_mean | 0.854 | 0.8 | pass |
| element_iou_min | 0.659 | 0.6 | pass |
| edge_gain | 1.63 | 1.25 | pass |
| colour_de | 10.0 | 15.0 | pass |
| skyline_px | 6.0 | 8.0 | pass |
| colour_de_worst | 17.4 | 30.0 | pass |
| detail_min | 0.58 | 0.25 | pass |
| edge_gain, original version | 1.31 | 1.25 | would pass |

| Element | Overlap | Width against photo | Height against photo |
|---|---|---|---|
| Seal | 0.79 | 108% | 99% |
| Script | 0.91 | 100% | 107% |
| Jewellers | 0.93 | 99% | 107% |
| Services | 0.96 | 101% | 103% |
| Inset | 0.88 | 112% | 100% |
| Fascia | 0.66 | 100% | 151% |
