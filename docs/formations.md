# One school, twelve seats

Imagine moving twelve chairs while the people sitting in them stay put. Each person keeps a seat number. Give the chairs new destinations and the group can become a circle or a line without anyone needing to find a new seat.

That is the small trick behind Glowshoal. Each fish owns a list index from 0 to 11. Each of the three formations has a destination for every index. Destinations are offsets from the orange leader. In the game's coordinate system, a positive y offset is deeper in the water.

![Ring and bubble in Sunbeam Bay](sunbeam.png)

## Build the three sets of offsets

This is the slot builder from [course.ms](../src/course.ms). Paste it into a MiniScript session to inspect the numbers.

```miniscript
slots=[[],[],[]]
for j in range(0,11)
    a=j*2*pi/12
    side=j%2*2-1
    rank=floor(j/2)+1
    slots[0].push [cos(a)*105,sin(a)*70]
    slots[1].push [side*(46+rank*33),side*4]
    slots[2].push [-rank*38-17,side*(14+rank*12)]
end for
print slots[0][0]
print slots[1][0]
print slots[2][0]
```

Fish zero swims 105 pixels to the right of the leader in Ring. In Ribbon it sits 79 pixels to the left and four pixels higher. In V it swims 55 pixels behind the leader and 26 pixels above. The same three calculations work for each of the other eleven fish.

* **Ring** uses twelve angles, equally spaced around a full turn. The horizontal radius is larger so the silhouette stays clear around the wide leader sprite.
* **Ribbon** alternates sides. The first pair leaves space for the leader, and every later pair moves a little farther out.
* **V** also alternates, this time above and below the leader. Each pair falls back and spreads outward.

![Ribbon lined up with a coral gate](gate.png)

## Give a change of shape some weight

Teleporting to the next slot makes a formation switch hard to follow. A small fraction of the remaining distance each frame gives a much gentler turn. A constant fraction would look faster on a device that draws more frames, so we calculate the fraction from the elapsed seconds.

```miniscript
x=105
target=-79
dt=1/60
for frame in range(1,30)
    blend=1-2.718281828^(-8.6*dt)
    x=x+(target-x)*blend
    if frame%5==0 then print [frame,x]
end for
```

The gap shrinks by roughly half every 81 milliseconds. Try changing the rate from 8.6 to 4.3. The group needs twice as long to settle. Now double the frame interval and halve the frame count. The final position barely changes. This works because the remaining fractions multiply, and multiplying exponentials adds their exponents.

In the game, [settle](../src/course.ms) varies the rate a little with the fish index. Each fish also tilts in the direction of its remaining vertical travel. The painted school breathes and undulates, even though the goal positions are fixed.

![A V entering the current](current.png)

## Make the rule fair

The orange fish determines when the school passes a target. The chosen formation takes effect as soon as the input arrives. [takeCue](../src/swim.ms) checks the leader's height and the selected shape once as the target crosses the leader. The trailing swimmers are free to finish their turns. A badly timed turn can cost one heart at a pillar, but twelve overlapping tails never cost twelve hearts.

**Try a small change.** Make the Ring taller by replacing 70 with 93 in the first slot formula. Rebuild, switch from Ribbon to Ring near the first bubble and watch which fish travel the farthest. The rescue window will stay the same until you separately change the depth tolerance in the encounter code.
