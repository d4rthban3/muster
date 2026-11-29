# look-load-basics: how Muster's site pages and look load and run (before / after)

How measured: headless Chrome, 1280x800 at 2x, pages served from this computer (before = main 0.3.197, after = this
branch), cold cache with 150 ms latency and 200 KB/s, processor slowed 4x, median of 3 runs; then 2 s idle, 120
pointer moves over about 2.5 s, 2 s idle again, counted from Chrome's own trace and performance counters. The machine
was loaded (load 20 to 70), so millisecond figures are noisy; counts (frames, passes, repaints) are steady. The test
and the two scripts used are not part of the change.

## Faults, worst first
1. FIXED. Pointer glow on all 7 site pages restyled the whole page and repainted the screen at every pointer frame.
2. NOT FIXED, needs a choice (the owner would see it). The optional glass background in the Claude app redraws every
   frame while nothing happens, because its two glows glide smoothly. In Chrome, 5 s idle, two runs each (processor not
   slowed): smooth glide as it is, 281-283 frames, 562-566 repaints, 91-132 ms main-thread time, 22-30 ms paint.
   Tried and taken out again: two small steps a second gives 10 frames, 20 repaints, 34-35 ms, 1 ms paint, with stills
   matching within 2 steps in 255, but the motion itself becomes stepped. A still background draws no frames.
   To compare the two by eye: glass-compare.html in this folder, opened from this computer.
3. NOT FIXED, needs a choice. Site fonts arrive about 0.4-0.5 s after the first paint, so the text changes font once.
   Preloading them: fonts in about 250 ms sooner, first paint about 180 ms later (5-run medians, two rounds:
   first paint 540-616 ms without, 720-1000 ms with; fonts 1036-1127 ms without, 764-1047 ms with).
4. Noted, left as is. A question card is 12 small pictures, 26,000 characters, 5 with a blur; drawn once, still.
5. Chat-open cost of the look was fixed in look-fast-load.

Found fine: 3 to 8 requests, 15 to 91 KB per page; no frame is drawn while a page sits idle.

## Load and idle (before / after)
| page | requests | KB | first paint ms | loaded ms | fonts in ms | frames, 2 s idle |
|---|---|---|---|---|---|---|
| index | 8 / 8 | 91 / 91 | 620 / 764 | 1078 / 1094 | 1160 / 1483 | 0 / 0 |
| checklist | 8 / 8 | 78 / 78 | 592 / 668 | 1041 / 1114 | 1075 / 1190 | 0 / 0 |
| chatgpt | 8 / 8 | 80 / 81 | 536 / 756 | 994 / 1208 | 1021 / 1293 | 0 / 0 |
| grokbot | 8 / 8 | 78 / 78 | 600 / 648 | 1056 / 1092 | 1115 / 1162 | 0 / 0 |
| cursor | 8 / 8 | 80 / 80 | 640 / 600 | 1093 / 1059 | 1162 / 1103 | 0 / 0 |
| compatibility | 8 / 8 | 78 / 79 | 608 / 552 | 1049 / 1007 | 1126 / 1030 | 0 / 0 |
| setup | 3 / 3 | 15 / 15 | 460 / 764 | 588 / 900 | 645 / 928 | 0 / 0 |

Load times differ only by machine noise: nothing about loading changed (the pages carry a few hundred bytes more).
Checked again at lower load, before and after taken turn about: first paint 464-596 before and 484-528 after (index,
checklist); setup 248-532 before and 288-408 after (six runs of 5 loads each).

## 120 pointer moves (before / after)
| page | main-thread ms | style ms | style passes | repaints | paint ms |
|---|---|---|---|---|---|
| index | 3628 / 788 | 2472 / 80 | 363 / 443 | 726 / 2 | 410 / 1 |
| checklist | 1801 / 634 | 1073 / 58 | 286 / 290 | 572 / 2 | 199 / 2 |
| chatgpt | 1192 / 844 | 668 / 82 | 257 / 281 | 514 / 2 | 144 / 2 |
| grokbot | 1744 / 692 | 1038 / 65 | 259 / 269 | 518 / 2 | 208 / 1 |
| cursor | 1959 / 404 | 1214 / 39 | 272 / 259 | 544 / 2 | 237 / 3 |
| compatibility | 1994 / 398 | 1162 / 38 | 276 / 258 | 552 / 2 | 255 / 1 |
| setup | 2531 / 557 | 1539 / 49 | 350 / 262 | 700 / 2 | 316 / 1 |

## Looks the same
Screens with the glow resting at one point, light and dark, install page and setup page: no pixel differs by more than
2 steps in 255. The glass background is unchanged.
Picture: index-light-glow-before-after.png.

Not measured: the live Claude app, real phones, Safari or Firefox, a real network.
