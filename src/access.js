// A text equivalent for menu commands and infrequent game events. No
// announcements for every frame or every single pearl. A keyboard user can
// Tab to the panel, run a command and return focus to the game.
const tideReader = (() => {
  const group = document.createElement('nav'), hint = document.createElement('div');
  const speaker = document.createElement('div');
  group.id = 'commands';
  group.setAttribute('aria-label', 'Glowshoal controls');
  speaker.id = 'announcer'; speaker.setAttribute('role', 'status');
  speaker.setAttribute('aria-atomic','true');
  hint.id = 'rotate'; hint.textContent = 'Turn your screen sideways for a bigger reef.';
  document.body.append(hint,group,speaker);
  let last = '';
  function menu(id, extra, action) {
    const items = {
      home:[['Dive in or continue',1],['Pick a reef',15],['How to play',6]],
      reefs:[['Sunbeam Bay',20,255,337],['Amethyst Arch',20,640,337],['The Lost Atrium',20,1025,337]],
      pause:[['Resume',2],['Restart reef',3],['How to play',6]],
      guide:[['Go back',2]],
      swim:[['Ring',11],['Ribbon',12],['V formation',13],['Move up',7],['Move down',8],['Pause',2]],
      result:[['Continue',20,640,480],['Replay',3],['Pick a reef',15]]
    }[id]||[];
    if (id==='reefs' && extra) items.push(['Midnight Run',20,640,588]);
    if (id!=='home') items.push(['Title screen',16]);
    items.push(['Toggle drift speed',5],['Toggle sound',4]);
    group.replaceChildren();
    for (const [text,key,x,y] of items) {
      const button = document.createElement('button');
      button.type='button';
      button.textContent=text;
      button.addEventListener('click',()=>{
        tideAudio.unlock();
        surface.focus({preventScroll:true});
        action(key,x,y);
        if (key===7 || key===8) action(key+10);
      });
      group.append(button);
    }
  }
  function update(payload,action) {
    const [id,extra,...rest] = payload;
    if (id!==last) {
      menu(id,+extra,action);
      last=id;
    }
    speaker.textContent = rest.join(', ');
  }
  return {update};
})();
