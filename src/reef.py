#!/usr/bin/env python3
"""Procedural, horizontally seamless storybook reef scenery for Glowshoal."""
from pathlib import Path
import argparse
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 1280, 720
ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"

THEMES = [
    dict(top=(25, 183, 190), mid=(8, 74, 130), deep=(3, 17, 55), glow=(120, 255, 224),
         rock=(5, 27, 66), rock2=(9, 47, 85), shelf=(7, 59, 88), accent=(70, 219, 197),
         plant=(10, 104, 104), bright=(69, 239, 204), coral=(237, 146, 129), crystal=(68, 245, 211)),
    dict(top=(89, 67, 174), mid=(51, 30, 119), deep=(14, 12, 56), glow=(224, 139, 255),
         rock=(27, 17, 69), rock2=(55, 27, 101), shelf=(59, 26, 87), accent=(211, 100, 239),
         plant=(99, 47, 139), bright=(237, 143, 250), coral=(255, 112, 185), crystal=(255, 100, 232)),
    dict(top=(18, 74, 153), mid=(15, 35, 100), deep=(5, 9, 39), glow=(69, 224, 255),
         rock=(9, 15, 59), rock2=(17, 27, 83), shelf=(14, 28, 78), accent=(55, 173, 237),
         plant=(23, 73, 138), bright=(78, 226, 255), coral=(114, 136, 255), crystal=(104, 244, 255)),
]

def rgba(color, a): return (*color, int(a))

def gradient(theme):
    top, mid, deep = (np.array(theme[k], float) for k in ("top", "mid", "deep"))
    yy = np.arange(H, dtype=float)[:, None, None] / H
    t = np.minimum(yy * 1.72, 1.0)
    a = top[None, None, :] * (1-t) + mid[None, None, :] * t
    t2 = np.clip((yy-.48)/.52, 0, 1)
    a = a * (1-t2) + deep[None, None, :] * t2
    x = np.arange(W)[None, :, None]
    y = np.arange(H)[:, None, None]
    ripple = (np.sin(x*math.tau*7/W + y/156) + .55*np.sin(x*math.tau*13/W-y/83)) * 2.3
    a = a + ripple * np.array(theme["glow"])[None,None,:]/255
    return Image.fromarray(np.uint8(np.clip(a, 0, 255)), "RGB").convert("RGBA")

def glow_layer(): return Image.new("RGBA", (W,H), (0,0,0,0))

def polygon_periodic(draw, points, fill, shifts=(-W,0,W)):
    for dx in shifts: draw.polygon([(x+dx,y) for x,y in points], fill=fill)

def bezier(p0,p1,p2,p3,n=48):
    out=[]
    for i in range(n+1):
        t=i/n; u=1-t
        out.append((u**3*p0[0]+3*u*u*t*p1[0]+3*u*t*t*p2[0]+t**3*p3[0],
                    u**3*p0[1]+3*u*u*p1[1]+3*u*t*t*p2[1]+t**3*p3[1]))
    return out

def ribbon(draw, curve, width, color, taper=True):
    # Organic blade with a soft, finely tapered tip.
    left=[]; right=[]
    for i,(x,y) in enumerate(curve):
        t=i/(len(curve)-1); j=min(i+1,len(curve)-1); k=max(0,i-1)
        dx=curve[j][0]-curve[k][0]; dy=curve[j][1]-curve[k][1]
        mag=max(1,math.hypot(dx,dy)); nx,ny=-dy/mag,dx/mag
        w=width*((1-t)**.66 if taper else 1)*(.82+.18*math.sin(math.pi*t))
        left.append((x+nx*w/2,y+ny*w/2)); right.append((x-nx*w/2,y-ny*w/2))
    draw.polygon(left+right[::-1], fill=color)

def wrap_ribbon(draw, curve, width, color):
    for dx in (-W,0,W): ribbon(draw,[(x+dx,y) for x,y in curve],width,color)

def linewrap(d, points, fill, width=1):
    for dx in (-W, 0, W):
        d.line([(int(x+dx), int(y)) for x,y in points], fill=fill, width=width, joint="curve")

def ellipsewrap(d, box, fill, outline=None, width=1):
    for dx in (-W,0,W):
        d.ellipse((box[0]+dx,box[1],box[2]+dx,box[3]),fill=fill,outline=outline,width=width)

def fan(d, x, y, h, color, light, seed):
    rng=random.Random(seed)
    # A lacework of tapered, curved branches with forked ends.
    for j in range(-5,6):
        ex=x+j*h*.095; ey=y-h*(.78+.22*math.cos(j*.22))
        c=bezier((x,y),(x+j*2,y-h*.35),(ex-j*2,ey+h*.25),(ex,ey),24)
        wrap_ribbon(d,c,5 if abs(j)<3 else 3,rgba(color,210))
        for k in (10,15,19):
            px,py=c[k]; sign=1 if j>=0 else -1
            end=(px+sign*rng.uniform(9,23),py-rng.uniform(8,19))
            twig=bezier((px,py),(px+sign*5,py-3),(end[0]-sign*4,end[1]+4),end,12)
            linewrap(d,twig,rgba(light,165),1)
            ellipsewrap(d,(end[0]-1,end[1]-1,end[0]+1,end[1]+1),rgba(light,180))
    linewrap(d,bezier((x,y),(x-3,y-h*.35),(x+3,y-h*.7),(x,y-h),24),rgba(light,140),2)

def background(index, theme):
    im=gradient(theme); rng=random.Random(310+index)
    # Soft shafts are individually shaped and wrapped across the join.
    veil=glow_layer(); d=ImageDraw.Draw(veil)
    for i in range(9):
        x=i*155-40+rng.randrange(-25,26); drift=rng.randrange(-110,111); length=rng.randrange(350,620)
        polygon_periodic(d,[(x-8,0),(x+23,0),(x+drift+100,length),(x+drift+42,length)],rgba(theme['glow'],rng.randrange(16,35)))
    im=Image.alpha_composite(im,veil.filter(ImageFilter.GaussianBlur(24)))
    distant=glow_layer(); d=ImageDraw.Draw(distant)
    # Continuous rolling forms make the bottom feel like terrain, not columns.
    for layer in range(3):
        points=[(x, 535+layer*33 + 20*math.sin(x*math.tau/W*(2+layer)+layer)+12*math.sin(x*math.tau/W*5+.4*layer)) for x in range(0,W+1,4)]
        d.polygon(points+[(W,H),(0,H)],fill=rgba(theme['rock2'] if layer==0 else theme['rock'],70+layer*35))
    if index==1:
        # A massive natural arch, open to the water, with an irregular scalloped rim.
        for dx in (-W,0,W):
            x=830+dx
            d.polygon([(x-270,600),(x-250,462),(x-216,354),(x-163,273),(x-85,225),(x+7,218),(x+97,245),(x+173,309),(x+223,407),(x+255,600),(x+155,600),(x+136,429),(x+101,351),(x+52,305),(x-10,286),(x-77,295),(x-127,334),(x-166,404),(x-182,600)],fill=rgba(theme['rock'],175))
            d.line([(x-216,354),(x-163,273),(x-85,225),(x+7,218),(x+97,245)],fill=rgba(theme['accent'],48),width=4)
    if index==2:
        # Ruined temple pillars recede through the haze.
        for x,h,w in [(110,110,27),(176,145,35),(260,85,23),(1000,120,27),(1070,165,34),(1148,95,23)]:
            for dx in (-W,0,W):
                xx=x+dx; y=558
                d.polygon([(xx-w,y),(xx-w*.7,y-h),(xx+w*.7,y-h),(xx+w,y)],fill=rgba(theme['rock'],130))
                d.polygon([(xx-w-5,y-h),(xx-w-2,y-h-10),(xx+w+2,y-h-10),(xx+w+6,y-h)],fill=rgba(theme['rock'],145))
                d.line([(xx-w*.4,y-h+8),(xx-w*.5,y-5)],fill=rgba(theme['accent'],37),width=2)
    im=Image.alpha_composite(im,distant)
    detail=glow_layer(); d=ImageDraw.Draw(detail)
    # Loose caustic rings, surface curls and bubbles.
    for j in range(46):
        x=rng.randrange(W); y=rng.randrange(35,390); rx=rng.randrange(10,36); ry=rng.randrange(3,8)
        for dx in (-W,0,W):
            d.arc((x+dx-rx,y-ry,x+dx+rx,y+ry),190,340,fill=rgba(theme['glow'],rng.randrange(20,50)),width=1)
    for j in range(35):
        x=rng.randrange(W); y=rng.randrange(65,580); r=rng.randrange(2,7)
        ellipsewrap(d,(x-r,y-r,x+r,y+r),None,rgba(theme['glow'],rng.randrange(35,90)),1)
        ellipsewrap(d,(x-r*.5,y-r*.6,x-r*.15,y-r*.25),rgba((255,255,255),80))
    # Distinct little fish in flowing shoals.
    for group in range(5):
        cx=rng.randrange(W); cy=rng.randrange(170,420)
        for j in range(24):
            x=(cx+rng.gauss(0,70))%W; y=cy+math.sin((x-cx)/45)*12+rng.gauss(0,11); z=rng.uniform(2.5,5.5)
            for dx in (-W,0,W):
                xx=x+dx; col=rgba(theme['glow'],rng.randrange(45,100))
                d.ellipse((xx-z,y-z*.35,xx+z,y+z*.35),fill=col)
                d.polygon([(xx-z,y),(xx-z*1.7,y-z*.55),(xx-z*1.7,y+z*.55)],fill=col)
    for j in range(280):
        x=rng.randrange(W); y=rng.randrange(H); r=rng.choice([.6,.8,1.2,1.8]); a=rng.randrange(25,110)
        ellipsewrap(d,(x-r,y-r,x+r,y+r),rgba(theme['glow'],a))
    return Image.alpha_composite(im,detail).convert('RGB')

def foreground(index, theme):
    im=Image.new('RGBA',(W,220)); d=ImageDraw.Draw(im); rng=random.Random(1280+index)
    floor=[(x,195+8*math.sin(x*math.tau/W*3)+5*math.sin(x*math.tau/W*7)) for x in range(0,W+1,4)]
    d.polygon(floor+[(W,220),(0,220)],fill=rgba(theme['rock'],255))
    # Layered blades curve and taper, leaving generous space above the seabed.
    for j in range(35):
        x=(j*41+rng.randrange(-15,16))%W; h=rng.randrange(45,155); sway=rng.randrange(-65,66)
        c=bezier((x,220),(x+rng.randrange(-12,13),180),(x+sway*.4,220-h*.8),(x+sway,220-h))
        wrap_ribbon(d,c,rng.randrange(8,17),rgba(theme['plant'],225))
        linewrap(d,c,rgba(theme['bright'],55),1)
    if index==0:
        for j,x in enumerate([24,180,340,540,710,900,1090,1245]):
            fan(d,x,220,rng.randrange(65,125),theme['coral'],theme['bright'],j+8)
        # Clustered tube sponges with dark oval openings.
        for x in (110,470,815,1170):
            for k in range(3):
                xx=x+k*13; h=rng.randrange(24,53)
                for dx in (-W,0,W):
                    d.rounded_rectangle((xx+dx-6,218-h,xx+dx+7,222),radius=6,fill=rgba(theme['coral'],205))
                    d.ellipse((xx+dx-5,217-h,xx+dx+6,223-h),fill=rgba(theme['rock'],190))
    elif index==1:
        for j,x in enumerate([60,245,430,625,850,1035,1210]):
            fan(d,x,220,rng.randrange(50,90),theme['plant'],theme['bright'],j+55)
        for x in (120,350,580,780,1000,1200):
            for k in range(4):
                xx=x+k*11; h=rng.randrange(20,65); w=rng.randrange(5,10)
                polygon_periodic(d,[(xx-w,220),(xx-w*.8,220-h*.65),(xx,220-h),(xx+w,220-h*.65),(xx+w,220)],rgba(theme['crystal'],155))
                linewrap(d,[(xx,220-h),(xx,218)],rgba((255,220,255),95),1)
    else:
        for x in (30,190,355,525,715,890,1060,1230):
            h=rng.randrange(45,90)
            for j in range(-6,7):
                end=(x+j*5,220-h*(.7+.3*math.cos(j*.2)))
                c=bezier((x,220),(x+j*2,200),(end[0]+j*2,end[1]+15),end,20)
                wrap_ribbon(d,c,4,rgba(theme['bright'],160))
                ellipsewrap(d,(end[0]-2,end[1]-2,end[0]+2,end[1]+2),rgba(theme['glow'],240))
    for j in range(110):
        x=rng.randrange(W); y=rng.randrange(177,220); r=rng.choice([1,1,2]);
        ellipsewrap(d,(x-r,y-r,x+r,y+r),rgba(theme['bright'],rng.randrange(55,160)))
    return im

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--sheet',metavar='FILE',help='write a QA preview sheet to FILE')
    args=ap.parse_args(); ASSETS.mkdir(parents=True,exist_ok=True)
    previews=[]
    for i,theme in enumerate(THEMES):
        bg=background(i,theme); fg=foreground(i,theme)
        bg.save(ASSETS/f'blue{i}.png',optimize=True)
        fg.save(ASSETS/f'reef{i}.png',optimize=True)
        comp=bg.convert('RGBA'); comp.alpha_composite(fg,(0,515)); previews.append(comp.convert('RGB'))
    if args.sheet:
        dest=Path(args.sheet); dest.parent.mkdir(parents=True,exist_ok=True)
        preview=Image.new('RGB',(960,3*540))
        for i,img in enumerate(previews): preview.paste(img.resize((960,540),Image.Resampling.LANCZOS),(0,i*540))
        preview.save(dest,optimize=True)

if __name__=='__main__': main()
