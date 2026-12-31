"""Pack Glowshoal with local Soda, MiniScript, fonts and art. No network calls."""
from hashlib import sha256
from pathlib import Path
from soda_web import package, zipped

SRC = Path(__file__).resolve().parent
ROOT=SRC.parent
ART=ROOT/'assets'
OUT=ROOT/'dist'
STYLE="""
body,html{background:#04112c}
#canvas:focus-visible{outline:3px solid #ffe478;outline-offset:-3px}
#rotate{display:none}
@media(max-aspect-ratio:4/5){#rotate{position:fixed;top:12%;width:86%;text-align:center;color:#d1ffef;font:700 clamp(14px,4vw,25px) system-ui;display:block}}
#commands,#announcer{position:fixed;top:0;left:0;width:1px;height:1px;clip-path:inset(100%);overflow:hidden;white-space:nowrap}
#commands:focus-within{left:1%;top:0;padding:8px;background:#061535;width:98%;height:auto;max-height:100%;clip-path:none;display:flex;gap:8px;justify-content:center;flex-wrap:wrap;overflow:auto}
#commands button{color:#062144;background:#c9ffed;border:0;border-radius:8px;padding:10px;font:700 16px system-ui}
#commands button:focus{outline:4px solid #ffbb47}

#status{background:radial-gradient(ellipse at 50% -15%,#0bdbd3 0%,#116587 47%,#07173b 90%);font:800 clamp(15px,3vmin,32px) system-ui;color:#d9fffa;padding-top:12%}
#status::before,#status::after{content:"";position:absolute;display:block;border-radius:50%;width:9%;aspect-ratio:1;top:29%;border:min(4px,.42vw) solid #79ffe7;box-shadow:inset 1vw 1vw 1vw #c4ffff22,0 0 3vw #9af4fb69;animation:float 2s ease-in-out infinite}
#status::after{border:0;background:linear-gradient(160deg,#fff4a1,#ff974a);border-radius:70% 40%;width:4.9%;height:5.7%;top:35%;animation-delay:-.25s}
@keyframes float{0%,100%{transform:translateY(10%)}50%{transform:translateY(-9%)}}
@media(prefers-reduced-motion:reduce){#status::before,#status::after{animation:none}}
"""
def make(debug=False):
    names=['main','course','swim','paint','menus','loop']
    script='\n'.join((SRC/(n+'.ms')).read_text() for n in names)
    if debug:
        fields='screen i zone t distance y shape aim next score saved hearts streak coach pearls hits neat precise passed drift muted wave focus'.split()
        message='    print "QA|"'+ '+"|"+'.join('+g.'+f if i==0 else 'g.'+f for i,f in enumerate(fields))
        script=script.replace('// TEST FRAME',message)
    data={p.name:p.read_bytes() for p in sorted(ART.glob('*.png'))}
    data.update({'main.ms':script,'tide.txt':'0','Lilita.ttf':(SRC/'LilitaOne-Regular.ttf').read_bytes(),
                 'Nunito.ttf':(ART/'NunitoHeavy.ttf').read_bytes()})
    js=(SRC/'access.js').read_text()+'\n'+(SRC/'score.js').read_text()+'\n'+(SRC/'bridge.js').read_text()
    files=package(data,1280,720,'Glowshoal',style=STYLE,prelude=js)
    html=files['index.html'].decode().replace('Loading…','Gathering the shoal…')
    access='Glowshoal. Enter starts. Steer with Up and Down or W and S. Use 1 for Ring, 2 for Ribbon, 3 for V. Space cycles shapes. P pauses, M toggles sound, D toggles drift, H opens help, L opens reefs. Escape returns.'
    files['index.html']=html.replace('aria-label="Glowshoal"','aria-label="'+access+'"').encode()
    for notice in [SRC/'Lilita-OFL.txt',SRC/'Nunito-OFL.txt',ROOT/'LICENSE']:
        files['licenses.txt']+=b'\n\n'+notice.read_bytes()
    files['licenses.txt']+=b'\n\nGlowshoal. Original art and sound by Omar Motion, CC BY 4.0. https://creativecommons.org/licenses/by/4.0/\n'
    return files

if __name__=='__main__':
    files=make()
    OUT.mkdir(exist_ok=True)
    for name,data in files.items(): (OUT/name).write_bytes(data)
    data=zipped(files,(2026,12,31))
    (OUT/'Glowshoal.zip').write_bytes(data)
    print('Glowshoal.zip',len(data),'bytes',sha256(data).hexdigest())
