// Kelp-framed menu, swim guide and report card.
home=function
    t=tide
    seabed 0,t*51
    for side in [-1,1]
        x=640+side*520
        for j in range(0,3)
            draw "bubble",x+sin(j+side*2.4+t*0.4)*65,585-(j*135+side*55+t*24)%511,0.06+j*0.048,0,[255,255,255,135]
        end for
    end for
    draw "jelly"+(floor(t*5)%4),1092,459+sin(t*1.45)*18,0.635,-12
    draw "jelly"+(floor(t*5+2)%4),1195,534+cos(t*2)*12,0.38,9
    draw "nest",134,567,0.58
    draw "title",640,162+sin(1.3*t)*4,0.645
    // The school sweeps in a single rising brushstroke across the title.
    for j in range(0,10)
        x=130+42*j
        y=339+49*sin(j*0.46+t*0.76)-27*(j%2)
        draw "swimmer"+((j+floor(t*10))%4),x,y,0.265+j*0.01,10*cos(j*0.46+t*0.76)
    end for
    for j in [0,1,2]
        x=883+71*j
        y=310-j*28+sin(t*2.2+j)*6
        draw "pearl",x,y,0.3+j*0.04,10*sin(t*1.7)
        shimmer x-15,y-17,4,white
    end for
    draw "hero"+(floor(t*10)%6),691,320+sin(t*1.9)*12,0.485,-9+sin(t)*4
    draw "bubble",1117,213+sin(t*1.65)*8,0.604
    draw "fry",1117,213+sin(t*1.65)*8,0.36
    txt="Dive in"
    if g.recent!=0 then txt="Continue"
    button txt,640,496,389,87,0,48,1
    button "Reefs",511,605,234,72,1,32
    button "How to play",769,605,234,72,2,30
    driftButton 114,54,3
    label "OMAR MOTION",640,689,18,aqua,0,3
end function
guide=function
    seabed 0,0
    rect 0,0,1280,720,[4,15,48,197]
    label "Lead the shoal",640,74,66,foam,1
    label "Tap or drag to steer up and down. Use W / S or Up / Down on a keyboard.",640,142,29,foam
    for j in [0,1,2]
        x=253+j*387
        c=colors[j]
        if j==0 then
            draw "bubble",x,259,0.617
            draw "fry",x,259,0.353
        else if j==1 then
            draw "swimmer0",x-65,259,0.25
            draw "hero0",x,259,0.145
            draw "swimmer2",x+65,259,0.25
            pill x,220,170,8,iris
            pill x,298,170,8,iris
        else
            draw "current",x,259,0.61
        end if
        pill x,373,259,66,c
        formation j,x-78,373,ink,0.9
        label (j+1)+"  "+names[j],x+23,370,34,ink,1
        label ["Rescue baby fish","Slip between pillars","Pull in pearls"][j],x,446,32,c,1
    end for
    draw "jelly1",239,524,0.285
    label "Save two babies and reach the shell. Avoid the jellyfish!",683,522,29,foam
    label "Space cycles shapes. P pauses. M mutes. Drift slows the water.",640,570,25,aqua
    button "Got it",640,649,298,69,-1,34,1
end function
reefs=function
    seabed g.zone,tide*42
    rect 0,0,1280,720,[4,15,48,108]
    label "Pick a reef",640,87,67,foam,1
    button "Back",91,54,141,60,-1,28
    for j in [0,1,2]
        x=255+j*385
        c=colors[j]
        edge=ink
        if g.focus==j then edge=c
        pill x,348,354,321,abyss
        pill x,339,354,321,edge
        pill x,339,345,312,dark
        label "0"+(j+1),x,232,28,c,1
        if j==0 then draw "hero1",x,308,0.293,-8
        if j==1 then draw "jelly1",x,307,0.422,10
        if j==2 then draw "nest",x,306,0.467
        label zones[j],x,387,34,foam,1
        if g.best[j] then
            label "Best  "+g.best[j],x,423,25,c
        else
            label ["Learn the shapes","Thread the arches","Race the tide"][j],x,423,23,c
        end if
        for k in [0,1,2]
            if k<g.medals[j] then
                draw "pearl",x+(k-1)*36,463,0.204
            else
                disc x+(k-1)*36,463,9,pool
            end if
        end for
    end for
    if selectable then
        button "Midnight Run    /    One life",640,589,647,79,3,36,1
        label "Endless    Best "+g.best[3],640,665,26,foam
    else
        pill 640,589,737,75,dark
        label "Finish all three reefs to unlock Midnight Run",640,587,31,aqua,1
    end if
end function
pausePage=function
    rect 0,0,1280,720,[4,13,37,211]
    label "Floating",640,124,76,foam,1
    button "Resume",640,232,456,81,0,39,1
    button "Restart reef",640,325,420,68,1,33
    button "How to play",640,410,420,68,2,33
    if g.drift then
        button "Drift on   /   slow",640,496,420,68,3,31
    else
        button "Drift off   /   normal",640,496,420,68,3,31
    end if
    button "Title",640,585,420,68,4,33
end function
result=function
    rect 0,0,1280,720,[4,13,37,210]
    t=now/1000
    txt="Try another tide"
    sub="Match the pillars and avoid the jellies."
    action="Try again"
    if g.hearts>0 then sub="Bring two baby fish to the shell."
    if g.i==3 then
        txt="Midnight Run"
        sub="Wave "+g.wave+"    /    "+g.checks+" encounters"
    else if g.passed then
        txt="Safe in the shell"
        action="Next reef"
        sub="Save every baby for a second gem."
        if g.medal==2 then sub="Clear every encounter for three gems."
        if g.medal==3 then sub="Every baby, every gate. Flawless!"
        if g.i==2 then
            action="Choose a reef"
            if selectable then action="Play Midnight Run"
        end if
    end if
    label zones[g.i],640,58,29,aqua,1,1
    label txt,640,132,70,foam,1
    label sub,640,196,29,foam
    for j in [0,1,2]
        x=640+(j-1)*97
        if j<g.medal then
            draw "pearl",x,274,0.57
            shimmer x-27,250,6,white
        else if g.i<3 then
            disc x,274,29,pool
        else
            draw "swimmer"+j,x,274,0.37
        end if
    end for
    if g.record then
        label "New best   "+g.score,640,351,47,sun,1
    else
        label "Score   "+g.score,640,351,47,sun,1
    end if
    label g.saved+" rescued      "+g.pearls+" pearls      "+g.top+" in a row",640,407,27,foam
    button action,640,480,510,83,0,36,1
    button "Replay",496,593,266,72,1,31
    button "Reefs",783,593,266,72,2,31
end function
paint=function
    if g.screen=="home" then
        home
    else if g.screen=="guide" then
        guide
    else if g.screen=="reefs" then
        reefs
    else
        world
        if g.screen=="swim" then
            hud
        else if g.screen=="pause" then
            pausePage
        else
            result
        end if
    end if
    soundIcon
end function
