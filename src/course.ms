// A passage is a list of [formation, depth]. The first three formations
// are Ring, Ribbon and V. For 3, the depth is a safe line and the rest are
// jellyfish. Distance along the scrolling reef is measured in screen pixels.
courses=[]
courses.push [[0,281],[1,404],[2,225],[3,449,256],[0,411],[1,232],[0,333],[3,195,384],[2,352],[1,495],[0,238],[2,317],[0,426],[4,329]]
courses.push [[2,411],[0,220],[1,364],[3,481,348,178],[0,322],[2,194],[1,459],[3,305,170,448],[0,196],[1,398],[2,259],[0,480],[3,313,190,457],[2,333],[1,185],[0,395],[4,347]]
courses.push [[1,263],[0,413],[3,197,353,497],[2,326],[1,469],[0,207],[2,401],[3,313,184,445],[1,214],[2,420],[0,300],[1,166],[3,443,175,304],[2,205],[0,472],[1,357],[0,173],[3,331,190,481],[2,437],[0,300],[4,348]]
// One-life bonus voyage. Its phrases concatenate forever, without repeating
// a phrase back to back or storing an endless array of objects.
phrases=[]
phrases.push [[1,204],[2,407],[0,329],[3,165,297,462],[0,435],[1,351]]
phrases.push [[0,420],[1,224],[3,339,201,475],[2,198],[1,413],[0,275]]
phrases.push [[3,197,329,463],[0,375],[2,208],[1,384],[2,305],[0,470]]
phrases.push [[2,410],[3,281,166,411],[1,197],[0,407],[1,248],[0,377]]
phrases.push [[0,203],[2,440],[1,325],[3,453,190,326],[2,218],[0,344]]
phrase=function
    // Park-Miller in a 31-bit range, separately seeded for each run.
    g.seed=(g.seed*16807)%2147483647
    g.phrase=(g.phrase+1+g.seed%4)%phrases.len
    return phrases[g.phrase]
end function
angleFor=function(dy)
    return limit(dy*0.045,-18,18)
end function
// A smooth path through each safe center provides both a clue to the next
// move and an optional line of pearls to collect. No hand-placed collectibles.
layCourse=function(rows,startY)
    g.cues=[]
    g.beads=[]
    g.cursor=0
    g.next=0
    g.distance=0
    previousY=startY
    travel=0
    for j in rows.indexes
        row=rows[j]
        y=row[1]
        gap=[681,592,529,538][g.i]
        if j==0 and g.i<3 then gap=757
        if g.i==0 and j<4 then gap=784
        if row[0]==4 then gap=657
        for k in [0.23,0.41,0.59,0.77]
            blend=k*k*(3-2*k)
            g.beads.push [travel+k*gap,previousY+(y-previousY)*blend,0]
        end for
        travel=travel+gap
        g.cues.push [travel,y,row[0],row[2:],0]
        if row[0]==0 then g.total=g.total+1
        previousY=y
    end for
    g.length=travel
end function
// A fish keeps its own slot for the entire run. Precompute three resting
// schools once and use continuous interpolation when a player switches.
slots=[[],[],[]]
for j in range(0,11)
    a=j*2*pi/12
    side=j%2*2-1
    rank=floor(j/2)+1
    slots[0].push [cos(a)*105,sin(a)*70]
    slots[1].push [side*(46+rank*33),side*4]
    slots[2].push [-rank*38-17,side*(14+rank*12)]
end for
settle=function(delta,snap=0)
    aim=slots[g.shape]
    if snap then g.fish=[]
    for j in aim.indexes
        dest=aim[j]
        if snap then g.fish.push [dest[0],dest[1],0]
        p=g.fish[j]
        // Exponential smoothing gives an 80 ms half-life even on slow phones.
        t=1-2.718281828^(-(8.6-j%3*0.56)*delta)
        p[0]=p[0]+(dest[0]-p[0])*t
        p[1]=p[1]+(dest[1]-p[1])*t
        p[2]=limit(0.43*(dest[1]-p[1]),-31,31)
    end for
end function
goHome=function
    g.screen="home"
    g.zone=0
    g.focus=0
    g.y=331
    g.drag=0
    print "!scene,0"
end function
start=function(idx)
    g.i=idx
    g.screen="swim"
    g.readToken=-1
    g.zone=low(2,idx)
    g.aim=333
    g.y=g.aim
    g.vy=0
    g.up=0
    g.down=0
    g.drag=0
    g.shape=1
    g.t=0
    g.score=0
    g.saved=0
    g.total=0
    g.hearts=3
    g.streak=0
    g.top=0
    g.hits=0
    g.neat=0
    g.precise=0
    g.pearls=0
    g.chain=0
    g.glow=0
    g.flash=0
    g.checks=0
    g.words=""
    g.show=-9
    g.coach=0
    g.lock=0
    g.passed=0
    g.wave=1
    g.speed=[188,216,242,245][idx]
    g.effects=[]
    if idx<3 then
        g.recent=idx
        print "!recent,"+idx
        layCourse courses[idx],g.y
    else
        g.seed=(now%2123456789)+1
        g.phrase=0
        g.hearts=1
        layCourse phrase,g.y
    end if
    settle 0,1
    print "!scene,"+g.zone
    cue "start"
end function
pauseGame=function
    if g.screen!="swim" then return
    g.screen="pause"
    g.drag=0
    g.up=0
    g.down=0
    g.aim=g.y
    g.focus=0
    print "!scene,-1"
end function
resumeGame=function
    g.screen="swim"
    print "!scene,"+g.zone
    cue "pick"
end function
changeShape=function(shape)
    if g.shape==shape then return
    g.shape=shape
    cue "shape",shape
end function
say=function(msg,hue)
    g.words=msg
    g.hue=hue
    g.show=g.t
end function
finish=function
    g.passed=g.hearts>0 and g.saved>=g.need
    g.medal=0
    g.record=0
    if g.passed then
        g.medal=1
        if g.saved==g.total then
            g.medal=2
            if g.hits==0 and g.neat==g.cues.len-1 then g.medal=3
        end if
        g.score=g.score+g.hearts*100
        g.medals[g.i]=high(g.medals[g.i],g.medal)
        g.recent=low(2,g.i+1)
        if g.i==2 then g.recent=0
        print "!recent,"+g.recent
    end if
    if g.passed or g.i==3 then
        g.record=g.score>g.best[g.i]
        g.best[g.i]=high(g.best[g.i],g.score)
        print "!save,"+g.i+","+g.score+","+g.medal
    end if
    g.screen="result"
    g.lock=now+350
    g.focus=0
    print "!scene,-1"
    if g.passed then
        if g.medal==3 then cue "perfect" else cue "finish"
    else
        if g.i==3 then cue "finish" else cue "lost"
    end if
end function
