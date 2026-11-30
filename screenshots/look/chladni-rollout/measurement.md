# chladni-rollout: the approved background on Muster's site pages

How: docs/chladni.js (the proof's script, only its first comment changed) replaces docs/spot.js; the patches behind words
that sit on the page are in docs/style.css. One difference from the proof: the script is fetched after the page has
loaded (a few inline words), because fetching it with the page delayed first paint by 15 to 35 ms on two pages.
The setup page (served only on the user's computer, outside the site) is unchanged and keeps its glow.

Text clear: background painted solid green then red, same screen shot both times, six pages, 1280 and 390 wide, dark and
light, top and bottom (terminal part opened): 0 pixels reached behind any text box in all 48 views. (Words scrolled out
of sight inside the compatibility table are left out of the boxes.)
Stills (top of each page): <page>-<wide|phone>-<dark|light>.png.

Load (headless Chrome, 150 ms latency, 200 KB/s, processor slowed 4x, 5 loads each, two rounds, machine load about 4):
first paint, today's site 460-472 ms, new 460-476 ms on index, checklist and compatibility; loaded 925-937 and
924-932 ms. Same. Requests 8 and 8; page weight +7 KB, fetched after load.

Frames (index and checklist, median of 3):
| | today's site | new |
|---|---|---|
| frames, 2 s resting | 0 | 0 |
| frames and main-thread ms, a further 2 s | 0, 0 | 19, 12-13 (a figure melting: 3 s of every 9) |
| 120 pointer moves: frames, main-thread ms | 244-251, 217-219 | 123-127, 121-141 |
The budget (30 draws a second moving, 10 melting, 2.5 ms a frame) is met. Idle, the new page does draw during a melt,
which today's page does not.

Not measured: phones, Safari, Firefox, older graphics chips, battery, the published site.
