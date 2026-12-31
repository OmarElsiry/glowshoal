#!/usr/bin/env python3
"""Generate Glowshoal's original transparent illustrated sprites."""
import argparse, io, math
from pathlib import Path
import cairo, gi
gi.require_version('Rsvg','2.0')
from gi.repository import Rsvg
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'assets'
DEFS='''<defs><linearGradient id="gold" x2=".3" y2="1"><stop stop-color="#fff6a7"/><stop offset=".43" stop-color="#ffbc50"/><stop offset="1" stop-color="#ed6550"/></linearGradient><linearGradient id="fin" x2="0" y2="1"><stop stop-color="#fff8ab"/><stop offset=".5" stop-color="#ffa94d"/><stop offset="1" stop-color="#d74759"/></linearGradient><linearGradient id="aqua" x2="0" y2="1"><stop stop-color="#eaffdc"/><stop offset=".4" stop-color="#6deedb"/><stop offset="1" stop-color="#128cae"/></linearGradient><linearGradient id="jelly" x2="0" y2="1"><stop stop-color="#ffd8dc"/><stop offset=".48" stop-color="#ff7993"/><stop offset="1" stop-color="#d63c69"/></linearGradient><linearGradient id="pearl" x2="1" y2="1"><stop stop-color="#ffffff"/><stop offset=".5" stop-color="#aaf8ed"/><stop offset="1" stop-color="#45b8d5"/></linearGradient></defs>'''
def render(name,w,h,body):
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{DEFS}{body}</svg>'
    surface=cairo.ImageSurface(cairo.FORMAT_ARGB32,w*2,h*2); ctx=cairo.Context(surface);ctx.scale(2,2)
    Rsvg.Handle.new_from_data(svg.encode()).render_cairo(ctx)
    buf=io.BytesIO();surface.write_to_png(buf);buf.seek(0)
    Image.open(buf).convert('RGBA').resize((w,h),Image.Resampling.LANCZOS).save(OUT/name)
def hero(i):
    t=[-22,-12,2,17,23,8][i]
    return f'''<g stroke="#572a47" stroke-width="7" stroke-linejoin="round" stroke-linecap="round">
    <path d="M238 180 Q165 115 {46} {55+t} Q105 150 44 {205+t} Q115 211 46 {354+t} Q174 304 243 237Z" fill="url(#fin)"/>
    <path d="M245 157 Q245 57 352 37 Q321 92 385 108 Q330 130 330 165Z" fill="url(#fin)"/>
    <path d="M255 251 Q234 339 185 381 Q301 354 359 278Z" fill="url(#fin)"/>
    <path d="M182 208 Q252 91 402 111 Q525 116 590 187 Q609 204 590 221 Q541 247 512 270 Q425 313 320 287 Q228 276 182 208Z" fill="url(#gold)"/>
    <path d="M284 133 Q315 153 315 211 Q316 261 286 274" fill="none" stroke="#fff0a8" stroke-width="18"/>
    <path d="M382 120 Q408 157 405 188" fill="none" stroke="#fff0a8" stroke-width="11"/>
    <path d="M330 218 Q362 205 404 225 Q389 268 319 278 Q347 249 330 218Z" fill="url(#fin)"/>
    <ellipse cx="512" cy="180" rx="30" ry="36" fill="#252343"/><ellipse cx="522" cy="168" rx="9" ry="11" fill="#fffbe3" stroke="none"/>
    <path d="M574 219 Q559 229 545 221" fill="none" stroke="#7b3c4d" stroke-width="5"/>
    </g><g fill="#fff2bc"><circle cx="459" cy="226" r="5"/><circle cx="472" cy="235" r="4"/><circle cx="485" cy="229" r="3"/><circle cx="230" cy="192" r="4"/></g>
    <g fill="none" stroke="#ffe9a2" stroke-width="4" opacity=".8"><path d="M77 {80+t} Q144 138 204 183"/><path d="M73 {320+t} Q142 275 203 232"/><path d="M279 150 Q285 104 322 67"/><path d="M250 324 Q293 301 317 279"/></g>'''
def swimmer(i, fry=False):
    t=[-13,-5,9,16][i%4]; col='url(#gold)' if fry else 'url(#aqua)'; edge='#764447' if fry else '#23677e'
    return f'''<g stroke="{edge}" stroke-width="4" stroke-linejoin="round"><path d="M66 60 Q35 44 14 {19+t} Q25 55 13 {65+t} Q25 75 14 {111+t} Q43 85 66 72Z" fill="{col}"/><path d="M84 48 Q94 17 125 23 L116 46 M88 78 Q99 105 129 100 L119 80" fill="{col}"/><path d="M52 65 Q92 19 155 42 Q189 48 213 64 Q188 81 155 89 Q92 109 52 65Z" fill="{col}"/><circle cx="175" cy="58" r="11" fill="#142d48"/><circle cx="179" cy="54" r="3" fill="white" stroke="none"/><path d="M198 72 Q191 77 184 73" fill="none"/><path d="M111 55 Q121 70 108 82" fill="none" stroke="#e8fff1" stroke-width="5"/><path d="M86 55 Q93 67 84 76" fill="none" stroke="#e8fff1" stroke-width="4"/></g>'''
def jelly(i):
    z=[0,7,12,5][i]; return f'''<g fill="none" stroke-linecap="round"><path d="M72 140 Q40 180 65 206 T62 263 M106 145 Q120 190 94 218 T105 264 M142 145 Q126 177 151 211 T154 260 M176 137 Q205 181 178 210 T188 256" stroke="#ff8ca8" stroke-width="8"/><path d="M81 147 Q62 195 81 225 M154 148 Q175 185 161 225" stroke="#ffd5db" stroke-width="4"/></g><path d="M24 138 Q23 {37-z} 120 {29-z} Q217 {37-z} 216 138 Q203 157 187 142 Q171 161 154 144 Q137 161 120 145 Q103 161 86 144 Q69 161 52 142 Q37 157 24 138Z" fill="url(#jelly)" stroke="#9d315d" stroke-width="6"/><path d="M56 92 Q68 51 102 49" fill="none" stroke="#ffe1df" stroke-width="8" stroke-linecap="round"/><circle cx="101" cy="117" r="5" fill="#55294d"/><circle cx="142" cy="117" r="5" fill="#55294d"/><path d="M113 131 Q121 138 129 131" fill="none" stroke="#8e3258" stroke-width="3"/>'''
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--sheet',type=Path);args=ap.parse_args();OUT.mkdir(exist_ok=True)
    for i in range(6):render(f'hero{i}.png',640,420,hero(i))
    for i in range(4):render(f'swimmer{i}.png',228,128,swimmer(i));render(f'jelly{i}.png',240,280,jelly(i))
    render('fry.png',240,168,f'<g transform="translate(0 16) scale(1.05)">{swimmer(1,True)}</g>')
    render('pearl.png',136,136,'''<circle cx="68" cy="68" r="49" fill="#43c6d7" opacity=".22"/><path d="M68 15 L104 34 119 68 98 105 68 120 34 104 17 68 32 35Z" fill="url(#pearl)" stroke="#8df9f0" stroke-width="5"/><path d="M32 35 L68 50 104 34 M17 68 L68 50 119 68 M34 104 L68 50 98 105 M68 50 L68 120" fill="none" stroke="#e9ffff" stroke-width="3" opacity=".75"/><path d="M45 39 L49 26 M40 32 L54 32" stroke="white" stroke-width="4" stroke-linecap="round"/>''')
    render('nest.png',320,260,'''<path d="M42 155 Q27 50 160 30 Q293 50 278 155 Q229 126 160 152 Q89 126 42 155Z" fill="#9d5d95" stroke="#613b70" stroke-width="7"/><path d="M59 141 Q56 75 160 47 Q264 75 261 141 M160 47 L160 143 M98 65 L128 143 M222 65 L192 143" fill="none" stroke="#e9aebc" stroke-width="5"/><ellipse cx="160" cy="153" rx="96" ry="38" fill="#6c447c"/><circle cx="160" cy="143" r="40" fill="url(#pearl)" stroke="#c5fff3" stroke-width="5"/><circle cx="148" cy="130" r="8" fill="white"/><path d="M26 155 Q46 229 160 231 Q274 229 294 155 Q263 139 241 164 Q210 142 188 167 Q159 143 132 167 Q103 142 79 164 Q51 140 26 155Z" fill="#f0959d" stroke="#743e70" stroke-width="7"/><path d="M52 174 Q94 208 160 211 Q226 208 269 174" fill="none" stroke="#ffd1b8" stroke-width="6"/>''')
    title=Image.new('RGBA',(1400,410));font=ImageFont.truetype(str(ROOT/'src/LilitaOne-Regular.ttf'),230); d=ImageDraw.Draw(title); text='Glowshoal'; box=d.textbbox((0,0),text,font=font,stroke_width=0);x=(1400-(box[2]-box[0]))//2;y=58-box[1]
    d.text((x+4,y+20),text,font=font,fill='#0c294e',stroke_width=17,stroke_fill='#0c294e');d.text((x,y+8),text,font=font,fill='#24b8d1',stroke_width=12,stroke_fill='#137ba4');d.text((x,y),text,font=font,fill='#dcfff0',stroke_width=6,stroke_fill='#c8fff0')
    for cx,cy,r in [(105,85,19),(1310,94,24),(1275,140,9),(135,128,8)]:d.ellipse((cx-r,cy-r,cx+r,cy+r),outline='#94eae8',width=5);d.arc((cx-r+5,cy-r+5,cx+r-5,cy+r-5),190,270,fill='white',width=3)
    title.save(OUT/'title.png')
    if args.sheet:
        sheet=Image.new('RGB',(720,520),'#102b46');
        for n,name in enumerate(['hero0.png','hero2.png','hero4.png','swimmer0.png','swimmer2.png','fry.png','jelly0.png','jelly2.png','pearl.png','nest.png']):
            im=Image.open(OUT/name);im.thumbnail((160,125),Image.Resampling.LANCZOS);x=(n%4)*180+(180-im.width)//2;y=(n//4)*165+10;sheet.paste(im,(x,y),im)
        args.sheet.parent.mkdir(parents=True,exist_ok=True);sheet.save(args.sheet)
if __name__=='__main__':main()
