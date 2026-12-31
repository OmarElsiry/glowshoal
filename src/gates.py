#!/usr/bin/env python3
"""Generate original reef gates, water current and rescue bubble sprites."""
import io, math, random
from pathlib import Path
import cairo, gi
gi.require_version('Rsvg', '2.0')
from gi.repository import Rsvg
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets'

def render(name, w, h, defs, body):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><defs>{defs}</defs>{body}</svg>'
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, w * 3, h * 3)
    ctx = cairo.Context(surface); ctx.scale(3, 3)
    Rsvg.Handle.new_from_data(svg.encode()).render_cairo(ctx)
    buf = io.BytesIO(); surface.write_to_png(buf); buf.seek(0)
    Image.open(buf).convert('RGBA').resize((w, h), Image.Resampling.LANCZOS).save(OUT / name)

def pillar(i):
    # The shaft runs off the bottom edge, so either orientation can meet the screen edge.
    palettes = [('#153f56','#3b918d','#8cd5b5','#173f59','#e3c77c'),
                ('#382f5d','#84699a','#e1a9c6','#46365e','#a4eee0'),
                ('#172b55','#34588b','#8ca8c7','#202d58','#f0c97d')]
    dark, mid, light, edge, accent = palettes[i]
    defs = f'''<linearGradient id="stone" x1="0" x2="1" y1="0" y2=".2"><stop stop-color="{dark}"/><stop offset=".35" stop-color="{mid}"/><stop offset=".72" stop-color="{light}"/><stop offset="1" stop-color="{dark}"/></linearGradient><linearGradient id="cap" x2="0" y2="1"><stop stop-color="{light}"/><stop offset="1" stop-color="{dark}"/></linearGradient>'''
    body = f'''<path d="M36 25 L132 25 137 88 129 125 137 184 130 246 136 304 128 365 136 426 130 486 138 600 29 600 37 523 31 467 39 397 32 341 39 280 31 224 39 163 32 100Z" fill="url(#stone)" stroke="{edge}" stroke-width="6" stroke-linejoin="round"/>
    <path d="M44 0 H124 Q138 0 139 11 L142 31 Q140 42 128 45 H40 Q28 42 26 31 L29 11 Q30 0 44 0Z" fill="url(#cap)" stroke="{edge}" stroke-width="6"/>
    <path d="M34 10 H135 M36 34 Q84 42 132 34" fill="none" stroke="{accent}" stroke-width="4" opacity=".85"/>
    <path d="M48 55 Q84 64 120 55 L123 77 Q84 86 45 77Z" fill="{dark}" stroke="{edge}" stroke-width="4"/><path d="M50 62 Q84 68 118 62 M50 75 Q84 80 118 75" fill="none" stroke="{accent}" stroke-width="3"/>
    <path d="M84 85 L100 101 84 117 68 101Z" fill="{accent}" stroke="{edge}" stroke-width="4"/><path d="M84 91 L84 110 M75 101 H93" stroke="#fff5c5" stroke-width="2"/>
    <path d="M53 126 Q47 205 53 264 T52 401 T50 588 M112 128 Q119 205 112 284 T113 437 T114 590" fill="none" stroke="{light}" stroke-width="5" opacity=".45"/>
    <path d="M70 132 L66 171 79 183 69 196 M104 222 L94 240 103 255 96 273 M60 309 L75 322 65 338 M109 399 L97 415 107 428 M67 482 L77 495 69 509" fill="none" stroke="{dark}" stroke-width="4" stroke-linecap="round"/>
    <path d="M47 203 Q84 212 124 203 M43 354 Q84 363 127 354 M42 516 Q84 525 127 516" fill="none" stroke="{dark}" stroke-width="5" opacity=".7"/><path d="M47 208 Q84 217 124 208 M43 359 Q84 368 127 359 M42 521 Q84 530 127 521" fill="none" stroke="{light}" stroke-width="2" opacity=".5"/>'''
    rng = random.Random(72+i)
    # Branching coral climbs along the edges without cutting through the stone.
    for side, y in [(-1,151),(1,194),(-1,298),(1,365),(-1,450),(1,548)]:
        x = 39 if side < 0 else 129
        coral = ['#ff9b94','#e7a7d1','#72dcd0'][i]
        tip = ['#ffe0a9','#ffe0e7','#c9fff0'][i]
        body += f'<path d="M{x} {y+48} Q{x+side*18} {y+32} {x+side*17} {y+8} M{x+side*12} {y+31} Q{x+side*30} {y+26} {x+side*30} {y+15} M{x+side*13} {y+24} Q{x+side*5} {y+17} {x+side*8} {y+4}" fill="none" stroke="{edge}" stroke-width="12" stroke-linecap="round"/><path d="M{x} {y+48} Q{x+side*18} {y+32} {x+side*17} {y+8} M{x+side*12} {y+31} Q{x+side*30} {y+26} {x+side*30} {y+15} M{x+side*13} {y+24} Q{x+side*5} {y+17} {x+side*8} {y+4}" fill="none" stroke="{coral}" stroke-width="7" stroke-linecap="round"/><circle cx="{x+side*17}" cy="{y+8}" r="3" fill="{tip}"/><circle cx="{x+side*30}" cy="{y+15}" r="3" fill="{tip}"/>'
    for _ in range(34):
        x=rng.randrange(46,122); y=rng.randrange(120,595); r=rng.choice([1,2,2,3])
        body += f'<circle cx="{x}" cy="{y}" r="{r}" fill="{light}" opacity=".55"/>'
    render(f'spire{i}.png',168,600,defs,body)

def current():
    defs='''<linearGradient id="flow" x2="1" y2="0"><stop stop-color="#57f9e8" stop-opacity="0"/><stop offset=".6" stop-color="#56f7e8" stop-opacity=".85"/><stop offset="1" stop-color="#d6fff2"/></linearGradient>'''
    body=''
    for y, x in [(52,15),(115,0),(178,20)]:
        body += f'''<path d="M{x} {y} C95 {y-33} 180 {y+29} 299 {y}" fill="none" stroke="#2de5dd" stroke-opacity=".15" stroke-width="23" stroke-linecap="round"/><path d="M{x} {y} C95 {y-33} 180 {y+29} 299 {y}" fill="none" stroke="url(#flow)" stroke-width="7" stroke-linecap="round"/><path d="M270 {y-19} Q290 {y-8} 309 {y} Q290 {y+8} 270 {y+19} M315 {y-19} Q335 {y-8} 354 {y} Q335 {y+8} 315 {y+19}" fill="none" stroke="#81fff0" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>'''
    render('current.png',390,230,defs,body)

def bubble():
    defs='''<radialGradient id="glass" cx=".35" cy=".25" r=".8"><stop stop-color="#e9ffff" stop-opacity=".18"/><stop offset=".65" stop-color="#7be9f2" stop-opacity=".08"/><stop offset=".9" stop-color="#caa6ff" stop-opacity=".35"/><stop offset="1" stop-color="#a8fff2" stop-opacity=".65"/></radialGradient><linearGradient id="rim" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#e7ffff"/><stop offset=".28" stop-color="#8fffea"/><stop offset=".53" stop-color="#dbb4ff"/><stop offset=".75" stop-color="#ffcfad"/><stop offset="1" stop-color="#92f9f1"/></linearGradient>'''
    body='''<circle cx="112" cy="112" r="100" fill="url(#glass)" stroke="url(#rim)" stroke-width="6"/><circle cx="112" cy="112" r="91" fill="none" stroke="#e6ffff" stroke-opacity=".3" stroke-width="2"/><path d="M43 92 Q46 54 79 38" fill="none" stroke="white" stroke-opacity=".9" stroke-width="9" stroke-linecap="round"/><path d="M51 74 Q59 55 72 49" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round"/><ellipse cx="89" cy="32" rx="9" ry="4" transform="rotate(-19 89 32)" fill="white"/><path d="M158 183 Q180 170 187 149" fill="none" stroke="#baffec" stroke-width="5" stroke-linecap="round" opacity=".8"/><path d="M36 121 L36 134 M30 127.5 H42" stroke="white" stroke-width="2" stroke-linecap="round"/>'''
    render('bubble.png',224,224,defs,body)

def sheet(path):
    bg0=Image.open(OUT/'blue0.png').convert('RGBA'); bg1=Image.open(OUT/'blue1.png').convert('RGBA')
    canvas=Image.new('RGBA',(1000,750))
    for j,bg in enumerate((bg0,bg1)):
        bg=bg.resize((500,750));canvas.alpha_composite(bg,(j*500,0))
        for i in range(3):
            p=Image.open(OUT/f'spire{i}.png');p.thumbnail((125,450));canvas.alpha_composite(p,(j*500+20+i*155,0))
        cur=Image.open(OUT/'current.png');cur.thumbnail((300,180));canvas.alpha_composite(cur,(j*500+30,465))
        b=Image.open(OUT/'bubble.png');b.thumbnail((160,160));canvas.alpha_composite(b,(j*500+315,475))
        fry=Image.open(OUT/'fry.png');fry.thumbnail((100,70));canvas.alpha_composite(fry,(j*500+345,520))
    path.parent.mkdir(parents=True,exist_ok=True);canvas.convert('RGB').save(path)

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser();parser.add_argument('--sheet',type=Path);args=parser.parse_args()
    OUT.mkdir(exist_ok=True)
    for i in range(3): pillar(i)
    current();bubble()
    if args.sheet: sheet(args.sheet)
