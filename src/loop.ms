// Input is buffered at the browser boundary, then consumed once per frame.
// A release can arrive in the same slice as a press on a slower machine.
openReefs=function
    g.screen="reefs"
    g.focus=g.recent
    g.zone=low(2,g.focus)
    print "!scene,"+g.zone
    cue "pick"
end function
openGuide=function
    if g.screen=="swim" then pauseGame
    g.back=g.screen
    g.screen="guide"
    cue "pick"
end function
selectable=function
    return g.medals[0]*g.medals[1]*g.medals[2]>0
end function
navigate=function(delta,n)
    g.focus=(g.focus+delta+n)%n
    cue "pick"
end function
respond=function(k,x,y)
    tap=k==20
    accept=k==1 or k==14
    if k<0 then
        pauseGame
        return
    end if
    if k==17 then g.up=0
    if k==18 then g.down=0
    if k==21 then g.drag=0
    if k==22 and g.drag and g.screen=="swim" then g.aim=limit(y,151,513)
    if k==17 or k==18 or k>=21 then return
    if k==4 or (tap and near(x,y,1222,50,94,92)) then
        muteToggle
        return
    end if
    if k==5 then
        driftToggle
        return
    end if
    if k==16 then
        goHome
        return
    end if
    if g.screen=="guide" then
        if k==2 or accept or k==6 or tap then
            g.screen=g.back
            cue "pick"
        end if
        return
    end if
    if k==6 then
        openGuide
        return
    end if
    if k==15 then
        openReefs
        return
    end if
    if k==3 and (g.screen=="swim" or g.screen=="pause" or g.screen=="result") then
        start g.i
        return
    end if
    d=0
    if k==7 or k==9 then d=-1
    if k==8 or k==10 then d=1
    if g.screen=="home" then
        if d then navigate d,4
        if (accept and g.focus==0) or (tap and near(x,y,640,496,411,98)) then
            start g.recent
        else if (accept and g.focus==1) or (tap and near(x,y,511,605,245,83)) then
            openReefs
        else if (accept and g.focus==2) or (tap and near(x,y,769,605,245,83)) then
            openGuide
        else if (accept and g.focus==3) or (tap and near(x,y,128,54,237,93)) then
            driftToggle
        end if
        return
    end if
    if g.screen=="reefs" then
        if k==2 or (tap and near(x,y,86,52,160,94)) then
            goHome
            return
        end if
        if d then
            navigate d,3+selectable
            g.zone=low(2,g.focus)
            print "!scene,"+g.zone
        end if
        if accept then
            start g.focus
        else if tap then
            for j in range(0,2)
                if near(x,y,255+j*385,337,365,333) then
                    start j
                    return
                end if
            end for
            if selectable and near(x,y,640,588,720,99) then start 3
        end if
        return
    end if
    if g.screen=="result" then
        if now<g.lock then return
        if d then navigate d,3
        if k==2 or (tap and near(x,y,783,593,276,84)) or (accept and g.focus==2) then
            openReefs
        else if (tap and near(x,y,496,593,276,84)) or (accept and g.focus==1) then
            start g.i
        else if accept or (tap and near(x,y,640,480,521,97)) then
            if not g.passed then
                start g.i
            else if g.i==2 then
                if selectable then start 3 else openReefs
            else
                start g.i+1
            end if
        end if
        return
    end if
    if g.screen=="pause" then
        if d then navigate d,5
        if k==2 or (accept and g.focus==0) or (tap and near(x,y,640,232,490,87)) then
            resumeGame
        else if (accept and g.focus==1) or (tap and near(x,y,640,325,461,80)) then
            start g.i
        else if (accept and g.focus==2) or (tap and near(x,y,640,410,461,80)) then
            openGuide
        else if (accept and g.focus==3) or (tap and near(x,y,640,496,461,80)) then
            driftToggle
        else if (accept and g.focus==4) or (tap and near(x,y,640,585,461,80)) then
            goHome
        end if
        return
    end if
    if k==2 or (tap and near(x,y,1130,50,89,92)) then
        pauseGame
        return
    end if
    if k>=11 and k<=13 then
        changeShape k-11
    else if k==14 or k==10 then
        changeShape (g.shape+1)%3
    else if k==9 then
        changeShape (g.shape+2)%3
    else if k==7 then
        g.up=1
        g.held=now
        g.aim=limit(g.aim-26,151,513)
    else if k==8 then
        g.down=1
        g.held=now
        g.aim=limit(g.aim+26,151,513)
    else if tap and y>=591 then
        if near(x,y,89,650,160,118) then
            openGuide
        else if near(x,y,1185,650,174,118) then
            driftToggle
        else
            for i in range(0,2)
                if near(x,y,353+i*287,650,281,118) then changeShape i
            end for
        end if
    else if tap and y>=94 then
        g.drag=1
        g.aim=limit(y,151,513)
    end if
end function

// Screen readers get stable menu actions and one announcement per encounter.
announce=function
    fresh=g.readState!=g.screen
    if not fresh and g.screen!="swim" and g.readFocus==g.focus then return
    if not fresh and g.screen=="swim" and g.readToken==g.checks then return
    g.readState=g.screen
    g.readFocus=g.focus
    namesMenu={"home":["Dive in","Reefs","How to play","Drift"],"pause":["Resume","Restart","How to play","Drift","Title"],"reefs":zones,"result":["Continue","Replay","Reefs"]}
    msg="Tap or drag up and down or use W and S. Ring rescues babies. Ribbon slips through pillars. V rides currents. Avoid jellyfish. Save two babies and reach the shell."
    if g.screen=="swim" then
        g.readToken=g.checks
        e=g.cues[g.next]
        msg=zones[g.i]+". "+names[e[2]]+" at depth "+e[1]+". Current depth "+round(g.y)+". "+g.saved+" saved. "+g.hearts+" lives."
    else if namesMenu.hasIndex(g.screen) then
        msg=g.screen+". "+namesMenu[g.screen][g.focus]+"."
        if g.screen=="result" then msg=msg+" Score "+g.score+". "+g.saved+" rescued. "+g.medal+" gems."
    end if
    print "!read|"+g.screen+"|"+selectable+"|"+msg
end function

layer=new Display
layer.mode=10
layer.render=@paint
layer.install 0
frames=0
while true
    print "!poll"
    rows=file.readLines("assets/tide.txt")
    header=rows[0].split(",")
    previous=now
    now=header[0].val
    dt=limit((now-previous)/1000,0,0.1)
    if frames==0 then
        g.muted=header[1].val
        g.drift=header[2].val
        g.calm=header[3].val
        g.recent=header[4].val
        for n in g.best.indexes
            g.best[n]=header[5+n].val
        end for
        for n in g.medals.indexes
            g.medals[n]=header[9+n].val
        end for
        print "!scene,0"
    end if
    if now-previous>1700 and previous>0 then pauseGame
    for row in rows[1:]
        if not row then continue
        parts=row.split(",")
        respond parts[0].val,parts[1].val,parts[2].val
    end for
    advance dt
    announce
    // TEST FRAME
    frames=frames+1
    if frames==2 then print "FRAME_READY"
    yield
end while
