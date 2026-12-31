// Art and HUD. The central orange leader is the only contact point. The
// audience can see the safe depth before a gate, even on narrow displays.
tide=function
    if g.calm then return 0
    if g.screen=="swim" or g.screen=="pause" or g.screen=="result" then return g.t
    return now/1000
end function
button=function(txt,x,y,w,h,index=-1,sz=35,chosen=0)
    selected=g.focus==index
    bg=pool
    fg=foam
    if chosen then
        bg=mint
        fg=ink
    end if
    pill x,y+6,w,h,abyss
    edge=ink
    if selected then edge=sun
    pill x,y,w,h,edge
    pill x,y,w-8,h-8,bg
    if not chosen and selected then fg=sun
    label txt,x,y-2,sz,fg,1
end function
soundIcon=function
    x=1222
    y=50
    disc x,y,34,faint
    rect x-18,y-6,10,13,foam
    for j in range(0,9)
        rect x-11+j,y-6-j,2,12+2*j,foam
    end for
    if g.muted then
        line x+4,y-7,x+17,y+7,4,coral
        line x+4,y+7,x+17,y-7,4,coral
    else
        for size in [6,12]
            line x+size-3,y-size,x+size+2,y,3,foam
            line x+size+2,y,x+size-3,y+size,3,foam
        end for
    end if
end function
formation=function(k,x,y,c,scale=1)
    if k==0 then
        for j in range(0,7)
            a=j*pi/4
            disc x+cos(a)*19*scale,y+sin(a)*19*scale,4.4*scale,c
        end for
    else if k==1 then
        for j in range(-2,2)
            disc x+j*11*scale,y,4.4*scale,c
        end for
    else if k==2 then
        disc x+20*scale,y,4.4*scale,c
        for j in [1,2,3]
            for side in [-1,1]
                disc x+(20-j*12)*scale,y+side*j*7*scale,4.4*scale,c
            end for
        end for
    else if k==3 then
        line x-15*scale,y-11*scale,x+15*scale,y+11*scale,6*scale,c
        line x-15*scale,y+11*scale,x+15*scale,y-11*scale,6*scale,c
    else
        draw "nest",x,y,0.19*scale
    end if
end function
shimmer=function(x,y,size,c)
    line x-size,y,x+size,y,2,c
    line x,y-1.5*size,x,y+1.5*size,2,c
    disc x,y,0.39*size,c
end function
seabed=function(z,d)
    back=(d*0.12)%1280
    front=(d*0.66)%1280
    draw "blue"+z,640-back,360
    if back>0 then draw "blue"+z,1920-back,360
    t=tide
    for j in range(0,16)
        x=1270-((d*0.3+j*167+sin(t+j*4)*10)%1290)
        y=666-(j*121+t*(11+j%4*6))%666
        s=1.2+j%3
        disc x,y,s,[181,255,249,94]
        if j%4==0 then disc x+3,y-9,1.5,[210,255,255,100]
    end for
    draw "reef"+z,640-front,625
    if front>0 then draw "reef"+z,1920-front,625
end function
swimmers=function
    t=tide
    if g.glow>0 then
        draw "bubble",center,g.y,0.62+sin(t*7)*0.025,0,fade(white,0.8)
        for j in range(0,8)
            a=t*2+j*2.12
            disc center+cos(a)*113,g.y+sin(a)*69,2.5,mint
        end for
    end if
    if abs(g.y-g.aim)>20 then
        for j in [0.3,0.55,0.8]
            disc center,g.y+(g.aim-g.y)*j,2.5,white
        end for
        pill center,g.aim,42,6,foam
    end if
    angle=angleFor(g.vy)
    for j in g.fish.indexes
        p=g.fish[j]
        x=center+p[0]+sin(j*1.75+t*3)*3
        y=g.y+p[1]+cos(j*1.42+t*4.8)*3
        draw "swimmer"+((floor(t*11)+j)%4),x,y,0.162,p[2]+angle
    end for
    draw "hero"+(floor(t*12)%6),center,g.y+sin(t*5)*2,0.181,angle
    for fx in g.effects
        life=1-fx[4]/0.54
        disc fx[0],fx[1],5*life,fade(fx[5],life)
    end for
end function
tag=function(k,x,y,active)
    if active then
        disc x,y,25,colors[k]
        formation k,x,y,ink,0.74
    else
        disc x,y,26,colors[k]
        disc x,y,22,ink
        formation k,x,y,colors[k],0.70
    end if
end function
eventArt=function(e,x)
    y=e[1]
    k=e[2]
    t=tide
    active=(k==g.shape and abs(g.y-y)<48)
    if k==1 then
        draw "spire"+g.zone,x,y-301,0.78,180
        draw "spire"+g.zone,x,y+301,0.78
        if e[4]==0 then
            for i in [-1,1]
                pill x,y+i*63,82,5,iris
            end for
            tag k,x,y,active
        end if
    else if k==0 then
        if e[4]==1 then return
        draw "bubble",x,y,0.74+0.025*sin(t*3)
        draw "fry",x,y+sin(t*4)*6,0.4,cos(t*3)*7
        if e[4]==0 then tag k,x,y+64,active
    else if k==2 then
        draw "current",x+12,y,0.76
        if e[4]==0 then tag k,x,y,active
    else if k==3 then
        for yy in e[3]
            draw "jelly"+(floor(t*6)%4),x,yy+sin(t*2.7+yy)*3,0.475,sin(t*2+yy)*6
        end for
    else
        draw "nest",x,y,0.68
        for j in range(0,6)
            a=j*1.8+t
            shimmer x+cos(a)*110,y+sin(a)*91,3+j%4,sun
        end for
    end if
end function
world=function
    seabed g.zone,g.distance
    i=high(0,g.cursor-3)
    while i<g.beads.len
        b=g.beads[i]
        x=b[0]+center-g.distance
        if x>1310 then break
        if not b[2] and x>-25 then
            y=b[1]
            if g.glow>0 and x<center+189 then y=y+(g.y-y)*limit(1-(x-center)/189)
            if x>center then
                disc x,y,21,[77,255,233,40]
                draw "pearl",x,y,0.245,11*sin(i+tide*3)
            else
                draw "pearl",x,y,0.22,0,fade(white,0.27)
            end if
        end if
        i=i+1
    end while
    i=high(0,g.next-1)
    while i<g.cues.len
        e=g.cues[i]
        x=e[0]+center-g.distance
        if x>1470 then break
        if x>-172 then eventArt e,x
        i=i+1
    end while
    swimmers
    if g.flash>0 then rect 0,0,1280,720,fade(coral,g.flash)
end function
lifeIcon=function(x,y,c)
    disc x-7,y-5,8.3,c
    disc x+7,y-5,8.3,c
    for i in range(0,13,2)
        rect x-14+i,y-2+i,28-i*2,3,c
    end for
end function
hud=function
    t=tide
    e=g.cues[g.next]
    k=e[2]
    pill 140,50,233,60,dark
    for j in range(0,2)
        c=pool
        if j<g.hearts then c=coral
        if g.i!=3 or j==0 then lifeIcon 58+j*36,51,c
    end for
    draw "fry",174,51,0.164
    if g.i==3 then
        label "1 LIFE",111,49,21,foam,1
        label ""+g.saved,216,50,27,sun,1
    else
        if g.saved>=g.need then
            label ""+g.saved,210,50,29,mint,1
            line 225,50,230,56,3,mint
            line 230,56,239,43,3,mint
        else
            label g.saved+"/"+g.need,216,50,27,sun,1
        end if
    end if
    pill 393,50,248,60,dark
    draw "pearl",302,49,0.26
    label ""+g.score,331,49,33,white,1,0,1
    if g.streak>1 then label "x"+g.streak,491,49,24,mint,1,0,-1
    pill 802,50,538,60,dark
    formation k,571,50,colors[k],0.77
    label names[k],606,48,28,colors[k],1,0,1
    pill 880,50,323,11,pool
    u=limit(g.distance/g.length)
    if u>0.03 then pill 719+u*161,50,322*u,11,aqua
    disc 719+322*u,50,9,foam
    if g.i==3 then
        pill 889,101,176,37,ink
        label "Wave "+g.wave,889,99,23,mint,1
    end if
    disc 1130,50,34,faint
    for j in [-1,1]
        rect 1126+j*7,36,8,28,foam
    end for
    // Keep the next action explicit, well above the usable swim corridor.
    if g.i==0 and g.next<4 then
        prompt=["Ring around the baby fish","Ribbon through the gap","Ride the current in a V","Stay clear of pink jellyfish"][g.next]
        if g.coach then
            if k!=g.shape then
                prompt="Choose "+names[k]+"  ("+(k+1)+")"
            else
                prompt="Line up by tapping or using Up / Down"
            end if
        end if
        pill 640,117,540,50,dark
        label prompt,640,115,28,colors[k],1
    end if
    if g.t-g.show<1.34 then
        u=g.t-g.show
        x=307
        y=g.y-99
        if g.y<263 then y=g.y+105
        pill x,y,274,48,dark
        label g.words,x,y-2,27,g.hue,1
    end if
    for j in [0,1,2]
        x=353+j*287
        c=colors[j]
        bg=dark
        if j==g.shape then
            bg=c
            c=ink
        end if
        pill x,655,266,89,abyss
        stroke=pool
        if j==k then stroke=colors[j]
        pill x,649,266,89,stroke
        pill x,649,258,81,bg
        formation j,x-79,649,c
        label names[j],x+5,647,35,c,1
        disc x+95,650,18,c
        label ""+(j+1),x+95,649,24,bg,1
        if j==k then
            for dx in [-1,1]
                line x+dx*12,582,x,591,5,colors[j]
            end for
        end if
    end for
    pill 90,649,110,69,dark
    label "Help",90,648,28,foam,1
    driftButton 1180,649,-1
end function
driftButton=function(x,y,idx)
    c=foam
    txt="Drift off"
    if g.drift then
        txt="Drift on"
        c=mint
    end if
    pill x,y,162,62,dark
    if g.focus==idx then c=sun
    label txt,x,y-2,27,c,1
end function
