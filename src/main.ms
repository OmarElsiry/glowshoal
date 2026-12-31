// Glowshoal • The school is your controller.
// Screen coordinates in this game count down from the surface. The draw
// helper converts those into Soda world coordinates just before rendering.
r=raylib
r.SetTraceLogLevel r.LOG_WARNING
if not r.IsWindowReady then r.InitWindow 1280,720
if r.GetScreenWidth!=1280 then r.SetWindowSize 1280,720
r.SetExitKey 0
import "soda"
for n in range(0,6)
    display(n).mode=displayMode.off
end for
display(7).color="#061936"
heading=r.LoadFontEx("assets/Lilita.ttf",90)
body=r.LoadFontEx("assets/Nunito.ttf",56)
if r.hasIndex("SetTextureFilter") then
    r.SetTextureFilter heading.texture,1
    r.SetTextureFilter body.texture,1
end if
white=[255,255,255,255]
foam=[219,255,246,255]
mint=[112,255,215,255]
sun=[255,215,93,255]
coral=[255,125,146,255]
iris=[205,174,255,255]
ink=[9,30,67,255]
abyss=[4,14,41,255]
pool=[18,55,93,255]
aqua=[94,209,226,255]
faint=[9,30,67,212]
dark=[6,23,50,255]
colors=[sun,iris,mint,coral,foam]
names=["Ring","Ribbon","V","Dodge","Home"]
zones=["Sunbeam Bay","Amethyst Arch","The Lost Atrium","Midnight Run"]
art={}
for id in ["blue0","blue1","blue2","reef0","reef1","reef2","spire0","spire1","spire2","hero0","hero1","hero2","hero3","hero4","hero5","jelly0","jelly1","jelly2","jelly3","swimmer0","swimmer1","swimmer2","swimmer3","title","current","pearl","fry","bubble","nest"]
    sp=new Sprite
    sp.image=file.loadImage("assets/"+id+".png")
    if r.hasIndex("SetTextureFilter") then r.SetTextureFilter sp.image.texture,1
    art[id]=sp
end for
low=function(a,b)
    if a<b then return a
    return b
end function
high=function(a,b)
    if a>b then return a
    return b
end function
limit=function(z,l=0,u=1)
    return low(u,high(l,z))
end function
fade=function(c,t)
    return [c[0],c[1],c[2],round(limit(t)*255)]
end function
draw=function(id,x,y,s=1,angle=0,tint=null)
    sp=art[id]
    sp.x=x
    sp.y=720-y
    sp.scale=s
    sp.rotation=-angle
    if tint==null then sp.tint=white else sp.tint=tint
    sp.draw
end function
label=function(txt,x,y,sz,c=null,bold=0,space=0,align=0)
    if c==null then c=foam
    ft=body
    if bold then ft=heading
    szTxt=r.MeasureTextEx(ft,txt,sz,space)
    r.DrawTextEx ft,txt,[round(x-(1-align)*szTxt.x/2),round(y-sz/2)],sz,space,c
end function
rect=function(x,y,w,h,c)
    r.DrawRectangle round(x),round(y),round(w),round(h),c
end function
disc=function(x,y,rad,c)
    r.DrawCircle round(x),round(y),rad,c
end function
line=function(x,y,xx,yy,th,c)
    r.DrawLineEx [x,y],[xx,yy],th,c
end function
pill=function(x,y,w,h,c)
    rad=h/2
    rect x-w/2+rad,y-rad,w-h,h,c
    disc x-w/2+rad,y,rad,c
    disc x+w/2-rad,y,rad,c
end function
pad=function(n)
    if n<10 then return "0"+n
    return ""+n
end function
sq=function(v)
    return v*v
end function
near=function(x,y,u,v,w,h)
    return abs(x-u)<=w/2 and abs(y-v)<=h/2
end function
g={"screen":"home","muted":0,"calm":0,"drift":0,"i":0,"zone":0,"t":0,"distance":0,"y":333,"shape":1,"aim":333}
g.best=[0]*4
g.medals=[0]*3
g.menu=0
g.back="home"
g.recent=0
g.score=0
g.saved=0
g.hearts=3
g.neat=0
g.wave=1
g.next=0
g.need=2
g.fish=[]
g.coach=0
g.hold=0
g.streak=0
g.glow=0
g.hits=0
g.precise=0
g.pearls=0
g.focus=0
g.passed=0
g.lock=0
g.vy=0
g.held=0
g.up=0
g.down=0
g.drag=0
g.readState=""
g.readToken=-1
g.readFocus=-1
center=319
now=0
dt=0
cue=function(name,n=0)
    if not g.muted then print "!cue,"+name+","+n
end function
muteToggle=function
    g.muted=1-g.muted
    print "!mute,"+g.muted
    cue "pick"
end function
driftToggle=function
    g.drift=1-g.drift
    print "!drift,"+g.drift
    cue "pick"
end function
