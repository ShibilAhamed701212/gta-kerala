# Maharaja Wedding Centre: reconstruction quality report

Measured result: **PASS**. The limits were fixed before the first run. The skyline check was added later, and so were the worst-element colour check and the detail check (light and dark variation inside each element, against the photograph), after a sign lost its printing during a rebuild and no measured check noticed. The edge check was changed after Bismi Gold failed its first version: an edge now also has to run in the same direction, with the same 1.25 limit. That change raised every score, so both versions are listed. Some element boxes were also re-read from enlarged photographs after the first run. Numbers check position, size, edges and colour. Whether it is recognisably the same building is judged by eye.

## maharaja-1

![sheet](maharaja-1-sheet.jpg)

| Check | Result | Limit | |
|---|---|---|---|
| landmark_px | 4.4 | 8.0 | pass |
| element_iou_mean | 0.908 | 0.8 | pass |
| element_iou_min | 0.836 | 0.6 | pass |
| edge_gain | 1.67 | 1.25 | pass |
| colour_de | 5.6 | 15.0 | pass |
| skyline_px | roofline not in the photograph | 8.0 | not checked |
| colour_de_worst | 13.0 | 30.0 | pass |
| detail_min | 0.63 | 0.25 | pass |
| edge_gain, original version | 1.3 | 1.25 | would pass |

| Element | Overlap | Width against photo | Height against photo |
|---|---|---|---|
| Fascia | 0.97 | 100% | 98% |
| Cap | 0.98 | 100% | 101% |
| Maharaja | 0.91 | 100% | 101% |
| Wedding | 0.87 | 100% | 92% |
| Centre | 0.85 | 99% | 87% |
| Crown | 0.84 | 98% | 100% |
| Textile | 0.89 | 100% | 97% |
| Super | 0.84 | 97% | 86% |
| Market | 0.91 | 97% | 94% |
| Internet | 0.86 | 97% | 93% |
| Cafe | 0.91 | 99% | 96% |
| Self | 0.97 | 99% | 100% |
| Tailors | 0.92 | 100% | 93% |
| Faded board | 0.96 | 100% | 97% |
| West glazing | 0.92 | 102% | 97% |
| Xerox | 0.90 | 108% | 100% |
| Office | 0.94 | 96% | 98% |
