// Input, local medals and audio. The world and all scoring live in MiniScript.
(() => {
  const original = Module.print, slot = 'omar-motion.glowshoal.v1';
  const codes = {Enter:1,Escape:2,KeyP:2,KeyR:3,KeyM:4,KeyD:5,KeyH:6,
    KeyW:7,ArrowUp:7,KeyS:8,ArrowDown:8,ArrowLeft:9,ArrowRight:10,
    Digit1:11,Digit2:12,Digit3:13,Numpad1:11,Numpad2:12,Numpad3:13,
    Space:14,KeyL:15,KeyQ:9,KeyE:10,Home:16};
  const calm = !!window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
  let active = false, first = true, queue = [], pressed = new Set(), drags = new Map();
  let muted=false, drift=calm, recent=0, best=[0,0,0,0], medals=[0,0,0];
  function safe(saved, base, max) {
    if (!Array.isArray(saved) || saved.length !== base.length) return base;
    return saved.map(x=>Number.isInteger(x) && x>=0 && x<=max ? x:0);
  }
  try {
    const obj=JSON.parse(localStorage.getItem(slot) || '{}');
    best=safe(obj.best,best,99999999);
    medals=safe(obj.medals,medals,3);
    if (typeof obj.drift==='boolean') drift=obj.drift;
    muted=obj.muted===true;
    if (Number.isInteger(obj.recent) && obj.recent>=0 && obj.recent<=2) recent=obj.recent;
  } catch {}
  function save() {
    try { localStorage.setItem(slot,JSON.stringify({muted,drift,recent,best,medals})); } catch {}
  }
  tideAudio.mute(muted);
  const enqueue = (code,x=0,y=0)=>{
    if (!active) return;
    if (code===22 && queue.at(-1)?.[0]===22) queue.pop();
    if (queue.length<120 || code<0 || code===21 || code===17 || code===18)
      queue.push([code,Math.round(x),Math.round(y)]);
  };
  const position = e => {
    const b=surface.getBoundingClientRect();
    return [(e.clientX-b.left)*1280/b.width,(e.clientY-b.top)*720/b.height];
  };
  surface.addEventListener('pointerdown',e=>{
    if (!active || e.button!==0) return;
    e.preventDefault(); tideAudio.unlock();
    const [x,y]=position(e);
    // Only one finger owns depth. A second finger can change formation.
    const depth=y>=94 && y<591 && ![...drags.values()].includes(true);
    drags.set(e.pointerId,depth);
    try { surface.setPointerCapture(e.pointerId); } catch {}
    if (depth || y<94 || y>=591) enqueue(20,x,y);
  });
  surface.addEventListener('pointermove',e=>{
    if (drags.get(e.pointerId)) enqueue(22,...position(e));
  });
  for (const name of ['pointerup','pointercancel','lostpointercapture']) {
    window.addEventListener(name,e=>{
      if (drags.get(e.pointerId)) enqueue(21,...position(e));
      drags.delete(e.pointerId);
    },true);
  }
  window.addEventListener('keydown',e=>{
    // Raylib also registers a window key listener. Keep native Tab traversal
    // and HTML button activation under the browser's control.
    if (e.code==='Tab') { e.stopImmediatePropagation(); return; }
    if (e.target.tagName==='BUTTON' && ['Space','Enter'].includes(e.code)) {
      e.preventDefault(); e.stopImmediatePropagation();
      if (!e.repeat) e.target.click();
      return;
    }
    const key=codes[e.code];
    if (!active || !key || e.ctrlKey || e.altKey || e.metaKey) return;
    e.preventDefault();
    if (e.repeat || pressed.has(e.code)) return;
    pressed.add(e.code); tideAudio.unlock(); enqueue(key);
  },true);
  window.addEventListener('keyup',e=>{
    if (!pressed.delete(e.code)) return;
    const key=codes[e.code];
    if ((key===7 || key===8) && ![...pressed].some(c=>codes[c]===key)) enqueue(key+10);
  },true);
  function pause() {
    pressed.clear(); drags.clear(); queue=[]; enqueue(-1); tideAudio.suspend();
  }
  window.addEventListener('blur',pause);
  document.addEventListener('visibilitychange',()=>{if (document.hidden) pause();});
  window.addEventListener('sodaready',()=>{active=true;},{once:true});
  Module.print = line=>{
    if (line==='!poll') {
      const head=[Math.round(performance.now())];
      if (first) head.push(+muted,+drift,+calm,recent,...best,...medals);
      first=false;
      FS.writeFile('/assets/tide.txt',[head,...queue].map(r=>r.join(',')).join('\n'));
      queue=[]; return;
    }
    if (!line.startsWith('!')) return original(line);
    if (line.startsWith('!read|')) return tideReader.update(line.slice(6).split('|'),enqueue);
    const [name,a,b,c]=line.slice(1).split(',');
    switch (name) {
      case 'cue': tideAudio.cue(a,Number(b)||0); break;
      case 'scene': tideAudio.scene(+a); break;
      case 'save':
        best[a]=Math.max(best[a],+b);
        if (+a<3) medals[a]=Math.max(medals[a],+c);
        save(); break;
      case 'recent': recent=+a; save(); break;
      case 'mute': muted=!!+a; tideAudio.mute(muted); save(); break;
      case 'drift': drift=!!+a; save(); break;
    }
  };
})();
