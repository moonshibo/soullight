"""Lumi's portrait atlas and menu choreography, timed in milliseconds."""
import math
from functools import cache
from pathlib import Path
import random

import pygame

V = pygame.Vector2
EXPRESSIONS = ("tease", "wink", "shock", "shy")
POSES = ("idle", *EXPRESSIONS, "cry", "sad", "boo", "sheet")
FAREWELL_MS = 2650
MENU_SIZE = 96


def ease(t):
    t = min(1, max(0, t))
    return t*t*(3-2*t)


@cache
def atlas():
    return pygame.image.load(Path(__file__).with_name("assets") / "lumi.png").convert_alpha()


@cache
def pose(name, size=80):
    row, col = divmod(POSES.index(name), 3)
    cell = atlas().subsurface(((30, 430, 830)[col], (10, 425, 841)[row], 400, 400))
    return pygame.transform.smoothscale(cell, (size, size))


# Iris centre X, top Y and inclusive row spans between the lashes on the 96px grid.
EYES = {
    "idle": (
        (38, 41, ((36, 42), (34, 42), (34, 42), (35, 41))),
        (59, 40, ((57, 62), (56, 63), (55, 63), (56, 62))),
    ),
    "tease": (
        (38, 42, ((37, 41), (34, 42), (34, 41), (35, 37))),
        (59, 40, ((58, 62), (56, 63), (56, 63))),
    ),
    "wink": ((38, 42, ((39, 41), (35, 42), (34, 42), (35, 41))),),
    "shock": (
        (38, 38, ((37, 40), (35, 42), (34, 42), (34, 42), (34, 42), (34, 41))),
        (59, 37, ((57, 61), (56, 63), (55, 64), (55, 64), (55, 64), (56, 63))),
    ),
    "shy": (
        (40, 48, ((36, 44), (35, 43), (37, 41))),
        (60, 43, ((60, 64), (57, 64), (60, 63))),
    ),
}


@cache
def watching(mood, dx, dy):
    face = pose(mood, MENU_SIZE).copy()
    for cx, top, spans in EYES[mood]:
        for row, (left, right) in enumerate(spans):
            for x in range(left, right+1):
                u, v = x-cx-dx, row-dy-(1 if mood == "shock" else 0)
                color = "#dfbdc8" if row == 0 else "#fff0eb"
                if u*u + (v-1.5)**2 < 8:
                    color = ("#55334e", "#81597c", "#ab80a4", "#deb6d2")[max(0, min(3, v))]
                    if abs(u) == 2 or (u == 0 and 0 <= v <= 2):
                        color = "#47223e"
                    if (u, v) == (1, 1):
                        color = "#fffaff"
                face.set_at((x, top+row), color)
    return face


class Shoo:
    """One interruptible second of surprise, a two-handed shoo, then a wink."""
    duration = 1000

    def __init__(self, now, pos, anchor, angle):
        self.start = now
        self.hit = V(pos)
        self.last = V(pos)
        # Always launch inward, into the empty sky to the left of the buttons.
        inward = V(0, -1).rotate(-angle)
        end = V(anchor)*2 + inward*275
        self.end = V(max(100, min(430, end.x)), max(90, min(450, end.y)))

    def push(self, layer, ms):
        # Release control immediately if the player moves the mouse or leaves the window.
        if self.last is not None and (not pygame.mouse.get_focused() or
                                      not pygame.key.get_focused() or
                                      self.last.distance_to(pygame.mouse.get_pos()) > 6):
            self.last = None
        if ms < 300 or ms >= 560:
            return
        t = min(1, (ms-300)/220)
        arrow = self.hit.lerp(self.end, 1-(1-t)**3)
        arrow.y -= 22*math.sin(t*math.pi)
        if self.last is not None:
            self.last = V(round(arrow.x), round(arrow.y))
            pygame.mouse.set_pos((int(self.last.x), int(self.last.y)))
            if t == 1:
                self.last = None
        if ms < 540:
            fade = (ms-300)/240
            for a in range(0, 360, 45):
                ray = V(1, 0).rotate(a+15)
                pygame.draw.line(layer, "#ffe3a2", self.hit/2+ray*(5+17*fade),
                                 self.hit/2+ray*(14+8*fade), 2 if fade < .5 else 1)
            if self.last is not None:
                for i in range(1, 5):
                    dot = arrow.lerp(self.hit, i*.13)/2
                    pygame.draw.circle(layer, "#fff3d6", dot, 2 if i < 3 else 1)


def sheet():
    return pose("sheet", 120)


@cache
def blanket():
    # Follow the scalloped hem so only the fabric lifts off her shoulders.
    cloth = sheet().copy()
    pygame.draw.polygon(cloth, (0, 0, 0, 0), [
        (0, 86), (9, 84), (23, 88), (29, 95), (39, 93), (48, 102),
        (56, 101), (59, 97), (66, 102), (76, 100), (83, 94), (88, 98),
        (96, 90), (103, 88), (111, 94), (119, 86), (119, 119), (0, 119)])
    return cloth


@cache
def grip(side):
    # Knuckles above the rail, four curled fingertips over its front.
    art = pygame.Surface((19, 16), pygame.SRCALPHA)
    ink, shade, skin = "#472840", "#ce8490", "#ffdad1"
    pygame.draw.rect(art, ink, (1, 0, 17, 11), border_radius=5)
    pygame.draw.rect(art, skin, (2, 1, 15, 9), border_radius=4)
    for x, y, h in [(1, 5, 7), (5, 3, 11), (9, 2, 13), (13, 3, 10)]:
        pygame.draw.rect(art, ink, (x, y, 5, h), border_radius=2)
        pygame.draw.rect(art, shade, (x+1, y, 3, h-1), border_radius=1)
        pygame.draw.rect(art, skin, (x+1, y, 3, h-3), border_radius=1)
        art.set_at((x, y+h-1), (0, 0, 0, 0))
        art.set_at((x+4, y+h-1), (0, 0, 0, 0))
        art.set_at((x+2, y+h-5), "#fff6ed")
    return pygame.transform.flip(art, side == 1, False)


# Anchor, rotation, and handholds (her right first) in half-resolution pixels.
PEEKS = (
    ((112, 256), 0, ((84, 256, 0), (140, 256, 0))),
    ((14, 135), -90, ((14, 107, -90), (14, 163, -90))),
    ((113, 14), 180, ((141, 14, 180), (85, 14, 180))),
    ((163, 14), 180, ((191, 14, 180), (135, 14, 180))),
    ((14, 14), -135, ((53, 14, 180), (14, 53, -90))),
    ((14, 256), -45, ((14, 217, -90), (53, 256, 0))),
)


def shuffled(choices):
    pool = list(choices)
    previous = None
    while True:
        random.shuffle(pool)
        if pool[0] == previous:
            pool[0], pool[-1] = pool[-1], pool[0]
        yield from pool
        previous = pool[-1]


def mist(layer, progress):
    """Stagger the release of tiny tiles, carrying them on a slow upward draft."""
    result = pygame.Surface(layer.get_size(), pygame.SRCALPHA)
    bounds = layer.get_bounding_rect()
    rng = random.Random(81)
    for y in range(bounds.top, bounds.bottom, 2):
        for x in range(bounds.left, bounds.right, 2):
            delay = .32*rng.random() + .3*(y-bounds.top)/bounds.height
            t = ease((progress-delay)/.38)
            wind = rng.uniform(-7, 12)
            lift = rng.uniform(9, 31)
            if t >= 1:
                continue
            tile = layer.subsurface((x, y, 2, 2)).copy()
            tile.set_alpha(round(255*(1-t)))
            result.blit(tile, (round(x+t*(wind+4*math.sin(y/9+t*4))), round(y-t*lift)))
    return result


class PeekingLumi:
    def __init__(self):
        self.spots = shuffled(PEEKS)
        self.expressions = shuffled(EXPRESSIONS)

    def enter(self, now):
        self.spot = next(self.spots)
        self.expression = next(self.expressions)
        self.gaze = V()
        self.last_draw = now
        self.started = now
        self.reacting = False
        self.visible = None
        self.shoo = None

    def click(self, pos, now):
        point = (pos[0]//2, pos[1]//2)
        if self.visible is None or not self.visible.get_rect().collidepoint(point):
            return False
        if self.visible.get_at(point).a < 64:
            return False
        anchor, angle, _ = self.spot
        self.shoo = Shoo(now, pos, anchor, angle)
        return True

    def draw(self, screen, now, exit_selected, exit_started):
        self.visible = None
        leaving = exit_started is not None
        if self.shoo:
            ms = now-self.shoo.start
            # Pause the normal visit, even if she was already ducking away.
            self.started += min(now, self.shoo.start+Shoo.duration)-max(self.last_draw, self.shoo.start)
            if leaving or (exit_selected and not self.reacting) or ms >= Shoo.duration:
                self.shoo = None
        elapsed = now-self.started
        dt = now-self.last_draw
        self.last_draw = now
        if exit_selected or leaving:
            self.reacting = True
        elif self.reacting:
            self.started = now-5500
            self.reacting = False
            elapsed = 5500
        elif elapsed >= 8000:
            self.enter(now)
            elapsed = 0

        # Hold at eye level for two seconds, then retreat without a second long pause.
        phase = min(elapsed, 950) + max(0, elapsed-2950)
        phase = 1600 if self.reacting else min(phase, (6800-elapsed)*1.25)
        if self.shoo:
            # Step the character motion at 20 fps, independent of the cursor.
            frame = ms//50
            pop = ease(frame/3)*(1-ease((frame-16)/4))
            phase += (1600-phase)*pop
        if phase <= 0:
            return
        mood = "idle"
        if self.reacting:
            mood = "sad" if leaving else "cry"
        elif 3850 <= elapsed < 5350:
            mood = self.expression
        if self.shoo:
            mood = "shock" if frame < 5 else "boo" if frame < 13 else "wink"
        self.mood = mood

        origin, angle, grips = self.spot
        corner = angle in (-45, -135)
        peek = 14 if corner else 2
        reveal = ease((phase-950)/600)
        full = 59 if corner else 46
        depth = -50+(50+peek)*ease((phase-390)/560)+(full-peek)*reveal
        depth -= reveal*(1+math.sin(now/260))
        if mood in ("sad", "shy"):
            depth -= 4
        if mood == "cry":
            depth += math.sin(now/41)
        center = V(origin)+V(0, -depth).rotate(-angle)
        layer = pygame.Surface((480, 270), pygame.SRCALPHA)
        layer.set_clip((15, 15, 450, 240))
        if phase > 390:
            if corner and depth > 45:
                # Fill the little triangle behind the neckline in diagonal poses.
                dy = 27 if angle == -135 else -27
                pygame.draw.polygon(layer, "#d8c1cf", [origin, (14, origin[1]+dy), (41, origin[1])])
            tilt = {"tease": 5, "wink": -6, "shy": 4}.get(mood, 0)
            if mood in EYES:
                # Transform the pointer into Lumi's local coordinates before rotating her.
                eye = V(1, -6) if mood != "shy" else V(2, -1)
                offset = (V(pygame.mouse.get_pos())/2-center).rotate(angle+tilt)-eye
                self.gaze = self.gaze.lerp(offset/max(24, offset.length()), 1-math.exp(-dt/85))
                art = watching(mood, round(self.gaze.x*2), round(self.gaze.y))
            else:
                art = pose(mood, MENU_SIZE)
            if mood == "boo":
                # Her raised palms thrust forward at contact and settle back.
                thrust = (0, 6, 8, 7, 5, 3, 2, 1)[frame-5]
                size = MENU_SIZE+2*thrust
                art = pygame.transform.scale(art, (size, size))
                center += V(0, -thrust).rotate(-angle)
            face = pygame.transform.rotate(art, angle+tilt)
            layer.blit(face, face.get_rect(center=center))
        layer.set_clip(None)
        for i, (x, y, rotation) in enumerate(grips):
            if mood == "boo":
                continue
            if (i == 0 and mood == "shock") or mood == "shy":
                continue
            reach = ease((phase-115*i)/265)
            if reach:
                palm = V(x, y)+V(0, 23*(1-reach)).rotate(-rotation)
                fingers = pygame.transform.rotate(grip(i), rotation)
                layer.blit(fingers, fingers.get_rect(center=palm))
        if not leaving:
            self.visible = layer
        if self.shoo:
            layer = layer.copy()
            self.shoo.push(layer, ms)
        if leaving:
            progress = (now-exit_started-720)/(FAREWELL_MS-850)
            if progress > 0:
                layer = mist(layer, progress)
        screen.blit(pygame.transform.scale_by(layer, 2), (0, 0))


class Opening:
    FADE_AT = 1240
    END = 1660

    def __init__(self, now, sign, boo):
        self.started = now
        self.accepted = None
        self.sign = sign
        self.boo = boo
        self.glow = pygame.Surface((320, 180))
        for radius in range(110, 0, -2):
            intensity = (1-radius/110)**2
            color = tuple(round(intensity*c) for c in (104, 62, 101))
            pygame.draw.circle(self.glow, color, (160, 88), radius)

    def draw(self, canvas, now):
        time = now-self.started
        action = now-self.accepted if self.accepted is not None else 0
        # Early input still gets a short approach before the sheet comes off.
        approach = max(ease((time-180)/2900), ease(action/210))
        scale = .1+.9*approach
        bob = round(3*math.sin(time/380))
        center = V(160+round((1-approach)*8*math.sin(time/420)), 89+bob)
        scene = self.glow.copy()
        for i in range(28):
            x = 55+(i*71)%209
            y = 158-round((i*37+time*.009)%141)
            light = .3+.28*math.sin(time/400+i)
            scene.set_at((x, y), tuple(round(c*light) for c in (249, 207, 212)))
        t = max(0, action-210)
        pull = ease(t/370)
        jump = ease((t-105)/235)
        settle = ease((t-340)/230)
        if t:
            if t < 130:
                covered = sheet().copy()
                covered.set_alpha(round(255*(1-ease(t/130))))
                scene.blit(covered, covered.get_rect(center=center+V(0, -15)))
            size = round(164+70*jump-45*settle)
            face = pygame.transform.scale(pose("boo" if t < 765 else "wink", 160), (size, size))
            face.set_alpha(round(255*ease((t-55)/90)))
            scene.blit(face, face.get_rect(center=center+V(0, 12-6*jump)))
        if pull < 1:
            veil = pygame.transform.scale_by(blanket() if t else sheet(), scale)
            veil = pygame.transform.rotate(veil, 42*pull)
            hem = center+V(-250*pull, -15*scale-63*math.sin(math.pi*pull))
            scene.blit(veil, veil.get_rect(center=hem))
            board = pygame.transform.scale_by(self.sign, scale)
            rail = center+V(0, 43*scale+82*ease(t/260))
            scene.blit(board, board.get_rect(midtop=rail))
            for i, side in enumerate((-1, 1)):
                palm = rail+V(side*40*scale, 0)
                if i == 0:
                    palm = hem+V(-40*scale, (58-27*ease(t/65))*scale).rotate(-42*pull)
                fingers = pygame.transform.scale_by(grip(i), scale)
                fingers.set_alpha(round(255*(1-ease((t-40)/45))))
                scene.blit(fingers, fingers.get_rect(center=palm))
        if t > 300:
            scene.blit(self.boo, (11, 30))
            for x, y in ((31, 64), (267, 28), (289, 47), (276, 57)):
                pygame.draw.line(scene, "#fff6dc", (x-3,y), (x+3,y))
                pygame.draw.line(scene, "#fff6dc", (x,y-3), (x,y+3))
        fade = ease((action-self.FADE_AT)/(self.END-self.FADE_AT))
        scene.set_alpha(round(255*(1-fade)))
        canvas.blit(scene, (0, 0))
