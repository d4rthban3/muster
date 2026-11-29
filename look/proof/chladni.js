// A proof of Muster's own pointer-follow background (item 131): bright grains gathered on the still lines of
// a vibrating square plate, one figure melting into the next, the lines bending toward the pointer.
// Light by design:
//   drawn at half the CSS size and stretched; one short formula per pixel, no loop
//   at most 30 draws a second while the pointer moves, 10 while a figure melts, none while it rests
//   nothing at all while the tab is hidden; starts only after the page has loaded
//   one still picture when motion is turned off or the device is slow; nothing if there is no WebGL
(function () {
  'use strict'
  var q = location.search
  if (/[?&]bg=off/.test(q)) return
  var SCALE = 0.5, MOVE_MS = 1000 / 30, MORPH_MS = 100, HOLD = 6000, MELT = 3000, SLOW_MS = 12
  var FIGURES = [[3, 5], [2, 7], [4, 7], [5, 8], [3, 8], [1, 6]]
  var VS = 'attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}'
  var FS = [
    'precision mediump float;',
    'uniform vec2 res,ptr;uniform vec4 fig;uniform float melt,pull,column;uniform vec3 ink;',
    'float plate(vec2 x,vec2 n){vec2 a=cos(x*n.x*3.14159265),b=cos(x*n.y*3.14159265);return a.x*b.y-b.x*a.y;}',
    'float hash(vec2 c){vec3 v=fract(vec3(c.xyx)*.1031);v+=dot(v,v.yzx+33.33);return fract((v.x+v.y)*v.z);}',
    'void main(){',
    ' float s=max(res.x,res.y);vec2 x=gl_FragCoord.xy/s;',
    ' vec2 d=x-ptr/s;x+=d*pull*.45*exp(-dot(d,d)*28.);',
    ' float f=mix(plate(x,fig.xy),plate(x,fig.zw),melt);',
    ' float line=exp(-f*f*38.);',
    ' float grain=step(hash(gl_FragCoord.xy),line*.75);',
    ' float a=line*.07+grain*line*.42;',
    // behind the reading column the grains stay faint, so no words sit on a haze
    ' a*=mix(.22,1.,smoothstep(column*.85,column*1.25,abs(gl_FragCoord.x-res.x*.5)));',
    ' gl_FragColor=vec4(ink*a,a);',
    '}'].join('\n')

  var stat = window.__chladni = { draws: 0, mode: 'starting', drawMs: 0 }
  function begin() {
    var c = document.createElement('canvas')
    c.setAttribute('aria-hidden', 'true')
    c.style.cssText = 'position:fixed;left:0;top:0;width:100%;height:100%;z-index:-1;pointer-events:none'
    var gl = c.getContext('webgl', { alpha: true, premultipliedAlpha: true, antialias: false, depth: false, stencil: false, powerPreference: 'low-power' })
    if (!gl) { stat.mode = 'none: no WebGL'; return }
    function shader(type, src) { var s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); return s }
    var prog = gl.createProgram()
    gl.attachShader(prog, shader(gl.VERTEX_SHADER, VS)); gl.attachShader(prog, shader(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(prog)
    if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) { stat.mode = 'none: shader refused'; return }
    gl.useProgram(prog)
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer())
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW)
    var at = gl.getAttribLocation(prog, 'p'); gl.enableVertexAttribArray(at); gl.vertexAttribPointer(at, 2, gl.FLOAT, false, 0, 0)
    var U = {}; ['res', 'ptr', 'fig', 'melt', 'pull', 'ink', 'column'].forEach(function (n) { U[n] = gl.getUniformLocation(prog, n) })
    document.body.appendChild(c)

    var still = matchMedia('(prefers-reduced-motion: reduce)'), dark = matchMedia('(prefers-color-scheme: dark)')
    var weak = (navigator.connection && navigator.connection.saveData) || (navigator.hardwareConcurrency || 8) <= 2 || (navigator.deviceMemory || 8) <= 2
    var slow = !!weak || /[?&]bg=still/.test(q)
    var fig = 0, melt = 0, phase = performance.now(), px = 0, py = 0, tx = 0, ty = 0, pull = 0, want = 0, last = 0, timer = 0, frame = 0

    function ink() {
      var v = getComputedStyle(document.documentElement).getPropertyValue('--purple').trim()
      var m = /^#([0-9a-f]{2})([0-9a-f]{2})([0-9a-f]{2})$/i.exec(v) || [0, '5a', '3a', 'e8']
      gl.uniform3f(U.ink, parseInt(m[1], 16) / 255, parseInt(m[2], 16) / 255, parseInt(m[3], 16) / 255)
    }
    function size() {
      c.width = Math.max(1, Math.round(innerWidth * SCALE)); c.height = Math.max(1, Math.round(innerHeight * SCALE))
      gl.viewport(0, 0, c.width, c.height); gl.uniform2f(U.res, c.width, c.height)
      var main = document.querySelector('main'); gl.uniform1f(U.column, (main ? main.getBoundingClientRect().width : 680) / 2 * SCALE)
    }
    function draw() {
      var a = FIGURES[fig], b = FIGURES[(fig + 1) % FIGURES.length]
      gl.uniform4f(U.fig, a[0], a[1], b[0], b[1])
      gl.uniform1f(U.melt, melt * melt * (3 - 2 * melt))
      gl.uniform2f(U.ptr, px * SCALE, c.height - py * SCALE)
      gl.uniform1f(U.pull, pull)
      gl.drawArrays(gl.TRIANGLES, 0, 3)
      stat.draws++
    }
    function moving() { return Math.abs(tx - px) > 0.5 || Math.abs(ty - py) > 0.5 || Math.abs(want - pull) > 0.01 }
    function stop() { clearTimeout(timer); cancelAnimationFrame(frame); timer = frame = 0 }
    // one waiting step at a time: a frame while the pointer is being followed, else a timer to the next change
    function plan() {
      if (timer || frame || document.hidden || still.matches || slow) return
      if (moving()) { frame = requestAnimationFrame(tick); return }
      var since = performance.now() - phase
      timer = setTimeout(tick, since < HOLD ? HOLD - since : MORPH_MS)
    }
    function tick() {
      timer = frame = 0
      if (document.hidden) return
      var now = performance.now()
      if (moving() && now - last < MOVE_MS - 2) { frame = requestAnimationFrame(tick); return }
      if (moving()) { px += (tx - px) * 0.28; py += (ty - py) * 0.28; pull += (want - pull) * 0.2 }
      var since = now - phase
      if (since >= HOLD + MELT) { fig = (fig + 1) % FIGURES.length; phase = now; melt = 0 } else melt = since > HOLD ? (since - HOLD) / MELT : 0
      last = now
      draw()
      plan()
    }
    function point(x, y) {
      if (still.matches || slow) return
      if (want === 0) { px = x; py = y }
      tx = x; ty = y; want = 1
      // a resting timer gives way to following the pointer
      if (timer) { clearTimeout(timer); timer = 0 }
      plan()
    }
    function settle() { stop(); stat.mode = still.matches ? 'still: motion off' : slow ? 'still: slow device' : 'moving'; if (still.matches || slow) { pull = want = 0; melt = 0 } draw(); plan() }

    addEventListener('pointermove', function (e) { point(e.clientX, e.clientY) }, { passive: true })
    ;['touchstart', 'touchmove'].forEach(function (n) { addEventListener(n, function (e) { var t = e.touches[0]; if (t) point(t.clientX, t.clientY) }, { passive: true }) })
    document.documentElement.addEventListener('pointerleave', function () { want = 0; if (timer) { clearTimeout(timer); timer = 0 } plan() })
    document.addEventListener('visibilitychange', function () {
      if (document.hidden) stop()
      else { phase = performance.now() - Math.min(melt > 0 ? HOLD + melt * MELT : 0, HOLD + MELT); plan() }
    })
    addEventListener('resize', function () { size(); draw() })
    if (still.addEventListener) { still.addEventListener('change', settle); dark.addEventListener('change', function () { ink(); draw() }) }
    c.addEventListener('webglcontextlost', function () { stop(); c.remove(); stat.mode = 'none: context lost' })

    size(); ink(); px = tx = innerWidth / 2; py = ty = innerHeight / 3
    // time three draws, waiting for the graphics chip each time: a slow device keeps the still picture
    var times = [0, 1, 2].map(function () { var t = performance.now(); draw(); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(4)); return performance.now() - t }).sort(function (a, b) { return a - b })
    stat.drawMs = times[1]
    if (times[1] > SLOW_MS) slow = true
    settle()
  }
  function later() { (window.requestIdleCallback || function (f) { setTimeout(f, 200) })(begin, { timeout: 1500 }) }
  if (document.readyState === 'complete') later(); else addEventListener('load', later)
})()
