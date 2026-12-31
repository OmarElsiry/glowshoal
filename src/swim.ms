// Resolve each encounter once, the instant the orange leader crosses its
// center. The blue school animates freely. Trailing fins can never hit twice.
burst=function(x,y,color,count=8)
    if g.calm then return
    for i in range(0,count-1)
        a=2*pi*i/count
        g.effects.push [x,y,cos(a)*95,sin(a)*78,0,color]
    end for
end function
grant=function(base,dist,text,color)
    precise=dist<=15
    g.precise=g.precise+precise
    g.streak=g.streak+1
    g.neat=g.neat+1
    g.top=high(g.top,g.streak)
    points=base+precise*40+low(5,g.streak-1)*10
    g.score=g.score+points
    if precise and base!=200 and base!=160 then text="Perfect!"
    say text+"  +"+points,color
    burst center,g.y,color,10
end function
miss=function(msg,damage)
    g.streak=0
    g.chain=0
    g.glow=0
    if damage then
        g.hearts=g.hearts-1
        g.hits=g.hits+1
        g.flash=0.26
        burst center,g.y,coral
        cue "hit"
    end if
    say msg,coral
    if g.hearts==0 then finish
end function
takeCue=function(evt)
    dz=abs(g.y-evt[1])
    k=evt[2]
    evt[4]=1
    g.checks=g.checks+1
    if k==0 then
        if g.shape==0 and dz<=65 then
            g.saved=g.saved+1
            grant 200,dz,"Rescued!",sun
            cue "rescue"
        else
            evt[4]=-1
            miss "Missed a fry",0
        end if
    else if k==1 then
        if g.shape==1 and dz<=50 then
            grant 140,dz,"Slipped through!",iris
            cue "clear"
        else
            evt[4]=-1
            miss "Watch the gap",1
        end if
    else if k==2 then
        if g.shape==2 and dz<=69 then
            g.glow=2.6
            grant 160,dz,"Pearl magnet!",mint
            cue "clear"
        else
            evt[4]=-1
            miss "Missed current",0
        end if
    else if k==3 then
        for depth in evt[3]
            if abs(depth-g.y)<61 then
                evt[4]=-1
                miss "Stung!",1
                return
            end if
        end for
        grant 100,dz,"Dodged!",aqua
        cue "clear"
    else
        finish
    end if
end function
pearls=function
    reach=51
    if g.glow>0 then reach=360
    while g.cursor<g.beads.len
        bead=g.beads[g.cursor]
        if bead[0]>g.distance+17 then break
        if abs(g.y-bead[1])<reach then
            bead[2]=1
            g.chain=g.chain+1
            g.pearls=g.pearls+1
            g.score=g.score+10+low(5,g.chain-1)*2
            cue "pearl",1+(g.chain-1)%6
            burst center+17,g.y,mint,4
        else
            g.chain=0
        end if
        g.cursor=g.cursor+1
    end while
end function
particles=function(delta)
    nextFx=[]
    for fx in g.effects
        fx[4]=fx[4]+delta
        if fx[4]>0.54 then continue
        fx[0]=fx[0]+(fx[2]-56)*delta
        fx[1]=fx[1]+(fx[3]-28)*delta
        nextFx.push fx
    end for
    g.effects=nextFx
end function
advance=function(delta)
    if g.screen!="swim" then return
    g.t=g.t+delta
    g.flash=high(0,g.flash-delta)
    g.glow=high(0,g.glow-delta)
    if (g.up or g.down) and now-g.held>=112 then
        g.aim=limit(g.aim+delta*(g.down-g.up)*440,151,513)
    end if
    dy=limit((g.aim-g.y)*(1-2.718281828^(-13*delta)),-delta*546,delta*546)
    g.y=g.y+dy
    g.vy=g.vy+(dy/high(0.001,delta)-g.vy)*(1-2.718281828^(-11*delta))
    settle delta
    particles delta
    speed=g.speed
    if g.drift then speed=speed*0.70
    evt=g.cues[g.next]
    remain=evt[0]-g.distance
    // In the first bay, wait just before each of the three new gestures.
    // No separate modal or timer. Steering and formation still work here.
    g.coach=0
    if g.i==0 and g.next<3 and remain<=243 then
        if evt[2]!=g.shape or abs(g.y-evt[1])>36 then
            speed=0
            g.coach=1
        end if
    end if
    g.distance=g.distance+delta*speed
    pearls
    if g.distance>=evt[0] then
        takeCue evt
        g.next=g.next+1
        if g.screen=="swim" and g.next==g.cues.len then
            g.wave=g.wave+1
            g.speed=low(344,g.speed+8)
            g.zone=(g.zone+1)%3
            print "!scene,"+g.zone
            layCourse phrase,evt[1]
        end if
    end if
end function
