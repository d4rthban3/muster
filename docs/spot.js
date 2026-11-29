(function(){var d=document.documentElement,tx=0,ty=0,cx=0,cy=0,on=false,run=false;
var still=matchMedia('(prefers-reduced-motion: reduce)').matches;
// the glow is its own layer: moving it changes one transform, so nothing else on the page is restyled or repainted
var g=document.createElement('div');g.className='spot';g.setAttribute('aria-hidden','true');document.body.appendChild(g);
function put(x,y){g.style.transform='translate3d('+x.toFixed(1)+'px,'+y.toFixed(1)+'px,0)'}
function step(){cx+=(tx-cx)*.18;cy+=(ty-cy)*.18;put(cx,cy);
if(Math.abs(tx-cx)>.5||Math.abs(ty-cy)>.5){requestAnimationFrame(step)}else{run=false}}
function go(x,y){tx=x;ty=y;if(!on){cx=tx;cy=ty;on=true;put(cx,cy);d.classList.add('spot-on')}
if(still){cx=tx;cy=ty;put(tx,ty);return}
if(!run){run=true;requestAnimationFrame(step)}}
addEventListener('pointermove',function(e){go(e.clientX,e.clientY)},{passive:true});
['touchstart','touchmove'].forEach(function(n){addEventListener(n,function(e){var t=e.touches[0];if(t)go(t.clientX,t.clientY)},{passive:true})});})();
