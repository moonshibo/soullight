"""Scrolling worlds, encounters and campaign artwork for Soul Light."""
from functools import cache
from pathlib import Path
import math
import random

import pygame as pg



GOLD = "#ffdb92"
PALE = "#eff1ff"
MINT = "#80f9df"
RED = "#ff8196"
DIM = "#afb8d4"
DARK = "#0c0c21"
GROUND = 412
WIDTH = 960
EYE_RADIUS = 43
# Every section has a safe approach, a challenge, and a landing.
# A lantern banks progress. A soul must be freed before the next lantern.
LEVELS = (
    ("Forgotten Forest", "A spark in the moss", "#75d6ad",
     "orb lamp stairs soul trick lamp thorns stairs lamp"),
    ("Crystal Cavern", "The eyes beneath", "#78ccff",
     "stairs eye lamp orb trick soul eye thorns lamp steps eye lamp"),
    ("Lost Village", "Borrowed footsteps", "#ffa789",
     "body lamp eye steps soul body spikes lamp orb stairs eye soul body lamp"),
    ("Floating Kingdom", "Where the sky gives way", "#9ee2ff",
     "fade steps lamp wind eye soul spikes body lamp trick wind fade soul steps eye lamp"),
    ("Heart of Darkness", "The bell that never rang", "#f788aa",
     "eye fade steps lamp spikes body wind soul trick eye lamp steps spikes fade soul body eye wind lamp"),
)
# Extend the old routes without shifting a saved lantern or soul.
FINALES = (
    "dart ferry tower",
    "ferry dart tower",
    "dart ferry tower dart",
    "dart ferry spikes tower",
    "dart spikes ferry dart tower",
)
STRIDE = 695
STEP_WIDTH = 108

def label(s, font, message, center, color=PALE):
    image = font.render(message, True, color)
    s.blit(image, image.get_rect(center=center))


def panel(s, rect, edge="#554865", fill=DARK):
    pg.draw.rect(s, fill, rect, border_radius=9)
    pg.draw.rect(s, edge, rect, 2, border_radius=9)


@cache
def atlas():
    return pg.image.load(Path(__file__).with_name("assets") / "worlds.png").convert()


@cache
def scene(index, width=960, height=540):
    image = atlas()
    w, h = image.get_width()//2, image.get_height()//3
    tile = image.subsurface((index%2*w+2, index//2*h+2, w-4, h-4))
    return pg.transform.scale(tile, (width, height))


@cache
def shade(alpha):
    veil = pg.Surface((960, 540))
    veil.fill((4, 3, 18))
    veil.set_alpha(alpha)
    return veil


@cache
def aura(radius, color):
    light = pg.Surface((radius*2, radius*2))
    rgb = pg.Color(color)
    for r in range(radius, 0, -2):
        k = (1-r/radius)**2*.85
        pg.draw.circle(light, tuple(int(k*c) for c in rgb[:3]), (radius, radius), r)
    return light


def glow(s, x, y, r, color):
    s.blit(aura(r, color), (x-r, y-r), special_flags=pg.BLEND_RGB_ADD)


def heart(s, x, y, alive):
    for j, row in enumerate(("0110110", "1111111", "1111111", "0111110", "0011100", "0001000")):
        for i, bit in enumerate(row):
            if bit == "1":
                c = ("#ffcad7" if i == 1 and j == 1 else "#ff6185") if alive else "#4e3a55"
                pg.draw.rect(s, c, (x+i*4, y+j*4, 4, 4))


@cache
def spirits():
    return pg.image.load(Path(__file__).with_name("assets") / "spirits.png").convert_alpha()


@cache
def poses():
    return pg.image.load(Path(__file__).with_name("assets") / "poses.png").convert_alpha()


@cache
def sprite(kind, height, facing=1):
    if kind in ("duck", "seated"):
        rect = (4, 289, 868, 525) if kind=="duck" else (889, 73, 884, 760)
        art = poses().subsurface(rect)
    else:
        rect = ((4,190,385,683),(400,211,602,578))[kind]
        art = spirits().subsurface(rect)
    size = (round(height*rect[2]/rect[3]), height)
    pixels = pg.transform.smoothscale(art,(size[0]//2,size[1]//2))
    return pg.transform.flip(pg.transform.scale(pixels,size), facing<0,False)


def draw_lumi(s, center, frame, size=60, facing=1, hidden=False, moving=False, duck=False):
    height = max(8, int(size*1.15))
    if duck:
        height = 36
    art = sprite('duck' if duck else int(moving), height, facing)
    x,y = center
    if moving and not duck:
        x -= int(height*.16)*facing
    if hidden:
        art = art.copy()
        art.set_alpha(92)
    else:
        glow(s, x, y, 46 if duck else 64, "#ffe5b6")
    if not duck:
        for i in range(4):
            t=(frame+11*i)%38
            px=x-facing*(t if moving else 0)+int(6*math.sin(i+t*.1))
            pg.draw.circle(s,MINT if hidden else GOLD,(px,y+height//3+t//3),1+(t<12))
    s.blit(art,art.get_rect(center=(x,y)))




def human(s, x, y, taken, frame, duck=False, facing=1):
    x,y = round(x),round(y)
    if duck:
        for side in (-1,1):
            pg.draw.rect(s,"#231b32",(x+side*9-6,y-10,15,10),border_radius=4)
        pg.draw.ellipse(s,"#28616b",(x-17,y-23,34,19))
        x+=7*facing
        pg.draw.rect(s,"#372839",(x-12,y-34,24,19),border_radius=5)
        pg.draw.rect(s,"#fab992",(x-8,y-26,17,10))
        pg.draw.rect(s,"#32263b",(x+4*facing,y-25,3,4))
        pg.draw.line(s,MINT,(x-11,y-14),(x+7,y-14),4)
        return
    if taken:
        glow(s, x, y-32, 60, MINT)
    for side in (-1, 1):
        pg.draw.rect(s, "#251f37", (x+side*6-4, y-17, 8, 17))
    pg.draw.polygon(s, "#28616b" if taken else "#713c51",
                    [(x-10,y-42),(x+10,y-42),(x+16,y-12),(x-16,y-12)])
    pg.draw.rect(s, "#372839", (x-13, y-63, 26, 25), border_radius=7)
    pg.draw.rect(s, "#fab992", (x-9, y-54, 20, 14))
    pg.draw.rect(s, "#32263b", (x+4, y-52, 3, 5))
    pg.draw.rect(s, MINT if taken else GOLD, (x-11, y-41, 24, 5))
    if taken:
        draw_lumi(s, (x, y-81+int(2*math.sin(frame/9))), frame, 23)


def lantern(s, x, y, on):
    c = GOLD if on else "#b0a8bd"
    pg.draw.rect(s, "#21192d", (x-5, y-70, 10, 70))
    pg.draw.rect(s, c, (x-2, y-45, 3, 44))
    pg.draw.rect(s, DARK, (x-15, y-83, 30, 42))
    pg.draw.rect(s, c, (x-15, y-83, 30, 42), 3)
    pg.draw.polygon(s, c, [(x-21,y-80),(x,y-98),(x+21,y-80)])
    if on:
        glow(s, x, y-62, 112, "#ffab45")
        pg.draw.ellipse(s, "#fffac7", (x-7, y-74, 14, 24))


class Room:
    def __init__(self, number, hearts=3, state=None):
        self.number = number
        self.name, self.subtitle, self.color, route = LEVELS[number]
        self.route = (route+" "+FINALES[number]).split()
        self.sections = [(340+i*STRIDE, kind) for i, kind in enumerate(self.route)]
        self.exit = self.sections[-1][0]+330
        self.towers = {x for x,k in self.sections if k=="tower"}
        self.lamps = [x for x, k in self.sections if k in ("lamp","tower")]
        self.souls = [x for x, k in self.sections if k == "soul"]
        self.hearts = hearts
        self.checkpoint = 80
        self.lit, self.rescued, self.orbs, self.opened, self.tricked = (set() for _ in range(5))
        self.frame = 0
        self.events = []
        self.timer = {}
        self.message = ""
        self.message_until = 0
        self.facing = 1
        self.flash = self.stun = 0
        self.watchers = tuple(x for x, kind in self.sections if kind == "eye")
        # Keys identify keepers independently of their current position.
        self.keepers = {a:(a-95,GROUND) for a,k in self.sections if k=="body"}
        self.camera = 0
        if state:
            for key in ("lit", "rescued", "orbs", "opened", "tricked"):
                setattr(self, key, set(state[key]))
            self.checkpoint = state["checkpoint"]
            for key,(x,y) in state.get("keepers",{}).items():
                if int(key) in self.keepers and 0<=x<=self.exit+45 and 0<=y<=540:
                    self.keepers[int(key)] = (x,y)
        self.spawn()
        self.camera = self.scroll()

    def snapshot(self):
        data = {key: sorted(getattr(self, key)) for key in ("lit", "rescued", "orbs", "opened", "tricked")}
        data["checkpoint"] = self.checkpoint
        data["keepers"] = {str(a):xy for a,xy in self.keepers.items()}
        return data

    def spawn(self):
        self.x, self.y = self.checkpoint, GROUND-(186 if self.checkpoint in self.towers else 0)
        self.vy = 0
        self.grounded = True
        self.hidden = False
        self.host = None
        self.capture = 0
        self.riding = None
        self.duck = self.moving = False
        self.buffer = self.grace = 0

    def scroll(self):
        return max(0, min(int(self.x)-320, self.exit+130-WIDTH))

    def watcher_visible(self, world_x):
        # Only the eye itself counts, not the surrounding glow.
        return -EYE_RADIUS < world_x-self.camera < WIDTH+EYE_RADIUS

    @property
    def awake(self):
        return any(self.watcher_visible(x) for x in self.watchers)

    def hint(self, msg, frames=125):
        self.message = msg
        self.message_until = self.frame+frames

    def hurt(self, reason):
        self.hearts -= 1
        self.events.append("return")
        self.spawn()
        self.camera = self.scroll()
        self.stun = 42
        self.hint(reason+"   /   One heart lost.", 140)
        return "dead" if self.hearts == 0 else "save"

    def gap(self, k):
        return {"ferry": 390, "orb": 240, "fade": 260, "trick": 82, "stairs": 66,
                "steps": 93, "wind": 94}.get(k, 0)

    def floors(self):
        start = 0
        for a, k in self.sections:
            if k=="tower":
                for i in range(3):
                    x=a-270+i*135
                    yield x-56,x+56,GROUND-62*(i+1),"step"
            gap = self.gap(k)
            if not gap:
                continue
            yield start, a, GROUND, "bank"
            start = a+gap
            if k in ("orb", "fade"):
                if a in self.opened and (k == "orb" or self.timer.get(a, 0)>self.frame):
                    yield a, start, GROUND, "light"
            elif k == "ferry":
                x=self.ferry(a,self.frame)
                yield x-66,x+66,GROUND,"ferry"
            elif k == "trick":
                start += 135
                if self.timer.get(a, 0) <= self.frame:
                    yield a+gap, start, GROUND, "trap" if a not in self.tricked else "bank"
            else:
                # Two floating steps and a final leap down.
                for i in range(2):
                    y = GROUND-44*(i+1)
                    if k == "wind":
                        y += int(18*math.sin(self.frame/35+i))
                    yield start, start+STEP_WIDTH, y, "step"
                    start += STEP_WIDTH+gap
        yield start, self.exit+140, GROUND, "bank"

    @staticmethod
    def ferry(a, frame):
        # A one-second boarding stop on each bank and a smooth two-second glide.
        t = min(1,max(0,(180-abs(frame%360-180)-30)/120))
        return a-18+426*t*t*(3-2*t)

    def dart(self,a):
        return a+255-((self.frame*(5+self.number)+a)%540)

    @property
    def limit(self):
        return 265-20*self.number

    def spikes(self, a, k):
        if k == "thorns":
            return True
        return (self.frame+a)%150 < 85

    def possession(self):
        if self.host is not None:
            # Release on the current side of a seal, outside its collision strip.
            for gate in self.keepers:
                if abs(self.x-gate)<18:
                    self.x=gate+(18 if self.x>=gate else -18)
            self.keepers[self.host]=(self.x,self.y)
            self.host=None
        else:
            candidates=[]
            for key,(x,y) in self.keepers.items():
                if any(min(x,self.x)<gate<max(x,self.x) for gate in self.keepers):
                    continue
                distance=math.hypot(x-self.x,y-self.y)
                if distance<=63:
                    candidates.append((distance,key))
            if not candidates:
                return
            self.host=min(candidates)[1]
            self.x,self.y=self.keepers[self.host]
            self.vy=0
            self.hidden=False
            self.riding=None
        self.events.append("soul")

    def settle_keepers(self):
        # An abandoned body drops to the ledge below it, never to its home marker.
        for key,(x,y) in self.keepers.items():
            if key==self.host:
                continue
            floor=min((top for l,r,top,_ in self.floors()
                       if l-7<=x<=r+7 and top>=y-1),default=600)
            if floor<600:
                self.keepers[key]=(x,min(floor,y+7))

    def instructions(self):
        if self.frame < self.message_until:
            return self.message
        controls = "A / D   Move     SPACE   Jump     S   Duck     E   Burst     F   Interact"
        if self.number>=1:
            controls+="     H   Hide"
        if self.keepers:
            controls+="     P   Release" if self.host else "     P   Possess"
        return controls+"     ESC   Pause"

    def update(self, direction, pressed):
        self.frame += 1
        if self.stun:
            self.stun -= 1
            return
        result = None
        self.settle_keepers()
        if pg.K_p in pressed:
            self.possession()
        self.moving = bool(direction)
        self.duck = bool({pg.K_DOWN,pg.K_s} & pressed) and self.grounded and pg.K_SPACE not in pressed
        if direction:
            self.facing = direction
        if pg.K_h in pressed and self.number >= 1 and self.grounded and not self.host:
            self.hidden = not self.hidden
        if direction or pg.K_SPACE in pressed:
            self.hidden = False
        if pg.K_SPACE in pressed:
            self.buffer = 7
        if self.grounded:
            self.grace = 5
        if self.buffer and self.grace:
            self.vy = -7.6 if self.host else -(11.8+.55*self.hearts)
            self.grounded = False
            self.grace = self.buffer = 0
            self.events.append("jump")
            for a, k in self.sections:
                if k=="trick" and -16 <= a-self.x <= 105 and a not in self.tricked:
                    self.timer[a] = self.frame+180
                    self.tricked.add(a)
        self.grace = max(0, self.grace-1)
        self.buffer = max(0, self.buffer-1)
        prev = self.x
        if self.riding is not None:
            a=self.riding
            self.x += self.ferry(a,self.frame)-self.ferry(a,self.frame-1)
            if self.grounded and self.ferry(a,self.frame)>=a+408:
                # Set even a rider on the trailing edge down on solid ground.
                self.x=max(self.x,a+398)
                self.riding=None
            elif self.x>=a+395 or not self.grounded:
                self.riding=None
        speed=(3.2 if self.host else 3.6+.4*self.hearts)*(.70 if self.duck else 1)
        self.x = max(18, min(self.exit+45, self.x+direction*speed))
        if self.host is None:
            for gate in self.keepers:
                if prev<gate and self.x>gate-18:
                    self.x=gate-18
                elif prev>=gate and self.x<gate+18:
                    self.x=gate+18
        if direction and self.grounded and not self.hidden and self.frame%18 == 0:
            self.events.append("footstep")
        for a, k in self.sections:
            d = a-self.x
            if k in ("lamp","tower","soul") and a not in self.lit and a not in self.rescued and d < -58:
                self.x = a+58

            if abs(d)>420:
                continue
            if k=="ferry" and self.grounded and -390<d<=34:
                if abs(self.ferry(a,self.frame)-self.x)<=72 and (d<0 or self.ferry(a,self.frame)<=a):
                    self.riding=a
            if k=="dart" and abs(self.x-self.dart(a))<23 and not self.duck and GROUND-57<=self.y<=GROUND+12:
                return self.hurt("A fireball struck you")
            if k in ("orb","fade"):
                if a not in self.orbs and abs(d-132)<32 and self.y>GROUND-70:
                    self.orbs.add(a)
                    self.events.append("fragment")
                if not self.host and pg.K_e in pressed and a in self.orbs and -285<d<220:
                    self.opened.add(a)
                    self.timer[a] = self.frame+180
                    self.flash = self.frame+30
                    self.events.append("burst")
            if k in ("spikes","thorns") and abs(d)<38 and self.y>GROUND-25 and self.spikes(a,k):
                return self.hurt("Caught in the thorns")
            if pg.K_f in pressed and self.grounded and abs(d)<=62:
                if k in ("lamp","tower") and a not in self.lit and (k=="lamp" or self.y==GROUND-186):
                    self.lit.add(a)
                    self.checkpoint = a
                    self.events.append("lantern")
                    self.hint("Lantern restored    /    Checkpoint saved")
                    result = "save"
                if k=="soul" and a not in self.rescued:
                    self.rescued.add(a)
                    self.events.append("soul")
                    self.hint("A lost soul found its way home.")
        # Resolve visibility after movement so a departing eye cannot deal a last hit.
        self.camera = self.scroll()
        if not self.awake:
            self.capture = 0
        elif self.hidden:
            self.capture = max(0, self.capture-7)
        else:
            self.capture += 1
            if self.capture >= self.limit:
                return self.hurt("The watcher caught you")
        if pg.K_f in pressed and self.grounded and abs(self.exit-self.x)<=70:
            if len(self.lit)==len(self.lamps) and len(self.rescued)==len(self.souls):
                self.events.append("success")
                return "done"
        last = self.y
        self.vy = min(18, self.vy+.68)
        self.y += self.vy
        self.grounded = False
        for left, right, y, kind in self.floors():
            if left-7<=self.x<=right+7 and last<=y+1 and self.y>=y-.5 and self.vy>=0:
                self.y, self.vy, self.grounded = y, 0, True
                break
        if self.riding is not None and abs(self.x-self.ferry(self.riding,self.frame))>73:
            self.riding=None
        if self.y>595:
            return self.hurt("You fell into the mist")
        return result

    def draw(self, s, fonts, portal=None, *, hud=True):
        regular, large, small = fonts
        cam, f = self.camera, self.frame
        s.blit(scene(self.number, 1152, 648), (-int(192*cam/(self.exit+130-WIDTH)), -45))
        s.blit(shade(128-round(85*len(self.lit)/len(self.lamps))), (0,0))
        for i in range(62):
            x = (i*157-cam//3+int(9*math.sin(i+f/60)))%960
            y = (i*89-f//3)%500
            pg.draw.circle(s, GOLD if i%4==0 else self.color, (x,y), i%2+1)
        for left, right, y, kind in self.floors():
            a,b = max(-10,round(left)-cam),min(970,round(right)-cam)
            if b<=a:
                continue
            if kind=="light":
                pg.draw.rect(s,"#398894",(a,y,b-a,9))
                for j in range(a,b,10):
                    pg.draw.line(s,MINT,(j,y),(j+6,y),3)
                    pg.draw.circle(s,PALE,(j,y+(j+cam+f)%28),1)
                continue
            if kind=="ferry":
                pg.draw.rect(s,"#603948",(a,y,b-a,19),border_radius=5)
                pg.draw.rect(s,GOLD,(a,y,b-a,19),3,border_radius=5)
                for u in range(a+8,b-5,14):
                    pg.draw.line(s,GOLD,(u,y),(u,y+15),2)
                continue
            h = 30 if kind=="step" else 560-y
            pg.draw.rect(s,"#100f21",(a,y,b-a,h))
            pg.draw.rect(s,"#332840",(a,y+4,b-a,10))
            rim = RED if kind=="trap" else self.color
            pg.draw.line(s,rim,(a,y),(b,y),4)
            for j in range(a-(cam+a)%18,b,18):
                if j<a: continue
                length = 5+((j+cam)*13)%min(h-6,49)
                pg.draw.line(s,"#221c35",(j,y+8),(j,y+length),6)
                pg.draw.line(s,rim,(j,y+2),(j,y+length//4),2)
            if kind=="trap":
                for j in range(a+12,b-14,26):
                    pg.draw.lines(s,RED,False,[(j,y),(j+9,y+10),(j+4,y+14),(j+13,y+24)],2)
        y = GROUND
        for a,k in self.sections:
            x = a-cam
            if x < -450 or x>1220: continue
            bob = int(5*math.sin(f/21+a))
            if k in ("lamp","tower"):
                lantern(s,x,y-(186 if k=="tower" else 0),a in self.lit)
            elif k=="dart":
                u=self.dart(a)-cam
                for j in range(8,0,-1):
                    pg.draw.circle(s,"#ad385a",(u+j*5,y-48+int(3*math.sin(j+f/4))),10-j)
                glow(s,u,y-48,49,"#ff542b")
                pg.draw.circle(s,"#ff673f",(u,y-48),12)
                pg.draw.circle(s,"#fff4b2",(u-3,y-48),7)
            elif k=="ferry":
                pg.draw.line(s,GOLD,(x-35,y-3),(x,y-3),5)
                pg.draw.line(s,GOLD,(x+390,y-3),(x+425,y-3),5)
            elif k=="soul" and a not in self.rescued:
                glow(s,x,y-47,64,MINT)
                pg.draw.ellipse(s,MINT,(x-15,y-66+bob,30,34))
                for j in (-6,6):
                    pg.draw.ellipse(s,DARK,(x+j-2,y-55+bob,4,9))
            elif k in ("orb","fade"):
                if a not in self.orbs:
                    glow(s,x-132,y-38,72,"#60cfff")
                    pg.draw.circle(s,"#68caff",(x-132,y-38+bob),13)
                    pg.draw.circle(s,"#ebffff",(x-132,y-38+bob),11,3)
                    pg.draw.circle(s,"white",(x-135,y-42+bob),3)
                for j in range(10):
                    pg.draw.circle(s,MINT,(x+12+j*23,y-3+int(3*math.sin(j+f/18))),2)
            elif k in ("thorns","spikes"):
                active=self.spikes(a,k)
                for j in range(-30,31,12):
                    high = 29 if active else 6
                    pg.draw.polygon(s, RED if active else GOLD,
                                    [(x+j-7,y),(x+j,y-high),(x+j+6,y)])
            elif k=="body":
                c=MINT if self.host else "#ed9aff"
                for j in (-7,0,7):
                    pg.draw.line(s,c,(x+j,y-185),(x+j,y),2)
                glow(s,x,y-91,47,c)
                pg.draw.circle(s,DARK,(x,y-91),19)
                label(s,regular,"P",(x,y-91),c)
            elif k=="eye" and self.watcher_visible(a):
                asleep = self.hidden and not self.capture
                cy = y-156+bob
                glow(s,x,cy,95,MINT if asleep else RED)
                pg.draw.ellipse(s,DARK,(x-EYE_RADIUS,cy-28,2*EYE_RADIUS,56))
                if asleep:
                    pg.draw.line(s,MINT,(x-28,cy),(x+28,cy),4)
                else:
                    pg.draw.ellipse(s,RED,(x-30,cy-14,60,28))
                    pg.draw.ellipse(s,DARK,(x-7,cy-14,14,28))
                    pg.draw.circle(s,PALE,(x+5,cy-5),4)
                    if self.capture and not self.hidden:
                        pg.draw.line(s, RED,(x,cy+24),(self.x-cam,self.y-55),1)
        for key,(x,y) in self.keepers.items():
            if self.host!=key and -40<x-cam<1000:
                human(s,x-cam,y,False,f)
        gate = self.exit-cam
        if gate<1020:
            c = GOLD if len(self.lit)==len(self.lamps) else DIM
            glow(s,gate,y-55,90,c)
            pg.draw.rect(s,DARK,(gate-35,y-120,70,121),border_top_left_radius=35,border_top_right_radius=35)
            pg.draw.rect(s,c,(gate-35,y-120,70,121),4,border_top_left_radius=35,border_top_right_radius=35)
            label(s,regular,"F",(gate,y-55),c)
        px,py = int(self.x)-cam,int(self.y)
        if self.flash>f:
            pg.draw.circle(s,MINT,(px,py-25),int(6*(30-self.flash+f)),2)
        if portal is not None:
            u=portal*portal*(3-2*portal)
            glow(s,gate,y-60,112,MINT)
            for j in range(34):
                angle=j*2.4+u*11
                r=(j*7+100*(1-u))%44
                pg.draw.circle(s,GOLD if j%2 else MINT,(gate+int(r*math.sin(angle)),y-60+int(r*1.5*math.cos(angle))),2)
            if u<.94:
                draw_lumi(s,(int(px+(gate-px)*u),int(py-32-28*u-23*math.sin(math.pi*u))),f,round(60*(1-u)))
        elif self.host:
            human(s,px,py,True,f,self.duck,self.facing)
        elif not self.stun or f%8<5:
            cy=py-18 if self.duck else py-37+int(3*math.sin(f/10))
            draw_lumi(s,(px,cy),f,60,self.facing,self.hidden,self.moving,self.duck)
        if not hud:
            return
        panel(s,(18,16,924,54))
        for i in range(3):
            heart(s,37+36*i,31,i<self.hearts)
        label(s, regular, f"0{self.number+1}    {self.name}",(304,43),GOLD)
        label(s,small,f"LANTERNS   {len(self.lit)} / {len(self.lamps)}",(561,43))
        label(s,small,f"SOULS   {len(self.rescued)} / {len(self.souls)}",(725,43),MINT)
        label(s,small,"ORB   "+str(len(self.orbs-self.opened)),(866,43),"#93cdff")
        pg.draw.line(s,self.color,(27,68),(27+906*self.x/self.exit,68),3)
        if self.awake:
            c=MINT if self.hidden else RED
            panel(s,(313,80,334,37),c)
            label(s,small,"H   /   HIDDEN" if self.hidden else "H   /   HIDE",(378,98),c)
            pg.draw.rect(s,"#3e2941",(446,94,180,9))
            pg.draw.rect(s,c,(446,94,180*self.capture//self.limit,9))
        if portal is not None:
            if portal>.66:
                s.blit(shade(round(255*(portal-.66)/.34)),(0,0))
            return
        msg=self.instructions()
        w=min(932, regular.size(msg)[0]+46)
        panel(s,((960-w)//2,466,w,48),self.color)
        label(s,regular if regular.size(msg)[0]<900 else small,msg,(480,490))


def card(i):
    return pg.Rect(40+178*i,167,168,219)


def draw_map(s, fonts, selection, completed, current, hearts, frame):
    regular, large, small = fonts
    s.blit(scene(5),(0,0))
    s.blit(shade(125),(0,0))
    label(s,small,"THE   LANTERN   ROAD",(480,42),GOLD)
    label(s,large,"Choose a crossing",(480,94))
    for i,(name, _, color, _) in enumerate(LEVELS):
        rect=card(i)
        active = i==selection
        unlocked = i<=completed
        if active:
            glow(s,*rect.center,221,color)
            rect.y -= 8
            pg.draw.rect(s,GOLD,rect.inflate(8,8),2,border_radius=13)
        panel(s,rect,GOLD if active else "#5a5369")
        x,y=rect.centerx,rect.y
        art=scene(i,154,98)
        s.blit(art,(rect.x+7,y+7))
        if not unlocked:
            s.blit(shade(125),(rect.x+7,y+7),(0,0,154,98))
        if active:
            glow(s,x,y+98,74+int(5*math.sin(frame/12)),color)
        label(s,small,f"0{i+1}",(x,y+123),GOLD)
        label(s,small,name,(x,y+151),PALE if unlocked else DIM)
        status = "LOCKED" if not unlocked else "RESUME" if i==current else "REPLAY" if i<completed else "TRAVEL"
        label(s,small,status,(x,y+189),MINT if unlocked else DIM)
    label(s,regular,LEVELS[selection][1] if selection<=completed else "Finish the previous crossing to unlock this world.",(480,425),GOLD)
    label(s,small,f"{hearts} / 3 hearts remaining     /     Left and Right to choose     /     Enter to travel     /     Esc to return",(480,486))


# New panels wipe into a fixed page. Earlier panels remain visible.
PANELS = ((23,23,476,430), (513,23,424,208), (513,245,424,208))


@cache
def book():
    return pg.image.load(Path(__file__).with_name("assets") / "tales.png").convert()


@cache
def comic(page):
    col,row = page%2,page//2
    w,h = book().get_width()//2,book().get_height()//3
    art=book().subsurface((w*col+4,h*row+4,w-8,h-8))
    _,_,width,height=PANELS[page%3]
    # Frame the establishing panel around Lumi and the bell.
    crop_width=round(art.get_height()*width/height)
    if crop_width<art.get_width():
        art=art.subsurface((round((art.get_width()-crop_width)*.49),0,crop_width,art.get_height()))
    low=pg.transform.smoothscale(art,(width//2,height//2))
    return pg.transform.scale(low,(width,height))


def story(s, fonts, ending, page, elapsed):
    regular,_,small=fonts
    s.fill("#100e1d")
    for i,box in enumerate(PANELS):
        rect=pg.Rect(box)
        pg.draw.rect(s,"#41374a",rect.inflate(6,6),2)
        if i>page:
            continue
        t=min(1,elapsed/410) if i==page else 1
        clip=rect.inflate(8,8)
        clip.width=round(clip.width*(1-(1-t)**3))
        s.set_clip(clip)
        pg.draw.rect(s,"#f6e1c1",rect.inflate(6,6))
        s.blit(comic(i+3*ending),rect)
        s.set_clip(None)
    if page==2 and ending:
        label(s,regular,"To be continued",(480,483),GOLD)
        label(s,small,"Click anywhere to return to the main menu",(480,514),DIM)
    else:
        for i in range(3):
            pg.draw.rect(s,GOLD if i<=page else "#675769",(24+i*48,492,39,5))
        label(s,small,"Click or Enter to continue    /    Esc to skip",(772,496),PALE)


DEATH_MS = 5100


def death(s, fonts, elapsed):
    regular,large,small=fonts
    s.fill("black")
    if elapsed<3900:
        # Curved, toothed shadows close in from the edges, feet first.
        t=max(0,(elapsed-700)/3200)
        glow(s,480,262,265,"#7a2246")
        body=sprite("seated",342)
        s.blit(body,body.get_rect(midbottom=(480,452)))
        for side in (-1,1):
            edge=480+side*480
            for j in range(32):
                y=j*18
                progress=min(1,t*(1.18+y/1150))
                tip=480+side*((215+65*math.sin(3.61*j))*(1-progress)-48*progress)
                curl=24*math.sin(j+elapsed/280)
                pts=[(edge,y-42),(tip+side*80,y-24),(tip,y+curl),
                     (tip+side*62,y+curl+10),(edge,y+46)]
                pg.draw.polygon(s,"#17091c",pts)
                pg.draw.polygon(s,"black",[(x+side*4,v) for x,v in pts])
        for j in range(80):
            x=j*12
            y=560-int(t*t*610+18*math.sin(j+elapsed/120))
            pg.draw.rect(s,"black",(x,y,12,620))
        if t>.74:
            veil=pg.Surface((960,540))
            veil.set_alpha(min(255,int((t-.74)*990)))
            s.blit(veil,(0,0))
    if elapsed>=3900:
        opacity=min(255,(elapsed-3900)*255//1200)
        title=large.render("GAME OVER",True,RED)
        title.set_alpha(opacity)
        s.blit(title,title.get_rect(center=(480,217)))
    if elapsed>=DEATH_MS:
        label(s,regular,"The last ember has gone out. Your journey has been reset.",(480,295))
        label(s,small,"Press any key or click anywhere to return to the main menu",(480,421),DIM)
