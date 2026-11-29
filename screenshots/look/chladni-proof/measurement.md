# chladni-proof: a light pointer-follow background on one proof page

Look at it: open look/proof/chladni.html from this computer in a browser. Nothing is published. The three links at the
top show it on, off, and as a still picture.

## Frame budget (stated, and met in the measurement)
- Pointer moving: at most 30 draws a second, at most 2.5 ms of main-thread time per drawn frame (processor slowed 4x).
- Figure melting into the next (3 s out of every 9): at most 10 draws a second.
- Pointer and figure resting, tab hidden, motion turned off, or slow device: no draws.
- Graphics: one triangle at half the page's CSS size, one short formula per pixel. A draw over 12 ms at start means a still picture.

## Measured
Headless Chrome on an Apple M5 Pro (real graphics chip), 1280x800 at 2x, local pages, 150 ms latency, 200 KB/s,
processor slowed 4x, median of 3, two rounds; machine load 29 to 43.

| the proof page | background off | background on |
|---|---|---|
| frames, 2 s resting | 0 | 0 |
| frames, 2 s while a figure melts | 0 | 20 |
| main-thread ms, same 2 s | 1-2 | 18-22 |
| frames over 120 pointer moves (about 4.4 s) | 0 | 133-134 (30 a second) |
| main-thread ms, same moves | 103-164 | 261-347 (0.7-1.8 ms more per frame) |
| style passes, repaints | 0, 0 | 0, 0 |

One draw, timed at start while waiting for the graphics chip: 0.6-2.2 ms.

Behaviour, counted: draws in 3 s of the first rest 0; melting 20 in 2 s; pointer moving 30.2 a second; tab told it is
hidden, 10 s with the pointer moving: 0 draws, and it carries on when shown; motion turned off: 0 draws in 10 s after
the still picture; 2-core device: still picture, 0 draws.

## Load time
Install page as look-load-basics left it against the proof page, turn about, 5 loads each, three rounds:
first paint 444-504 ms (basics) and 448-532 ms (proof); loaded 909-960 and 909-987 ms. The same within noise.
The background starts only after the page has loaded. Page weight 91 KB to 99 KB (the script).

## Not measured
Phones, Safari, Firefox, Windows or an older graphics chip, battery use, graphics-chip load over time. "Tab hidden"
was simulated by telling the page it was hidden.
