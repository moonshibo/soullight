"""Soul Light: five compact worlds, menus, and the first playable journey."""

import json
import math
import os
import random
import sys
from pathlib import Path

import pygame

import audio

WIDTH, HEIGHT = 960, 540
GROUND = 410
INK = (0, 0, 0)
GOLD = (246, 216, 157)
PALE = (217, 225, 218)
MUTED = (145, 160, 162)
TRANSITION_MS = 1350

# Gaps must be revealed with a burst. Level 4 platforms fade after three seconds.
LEVELS = (
    dict(name="Forgotten Forest", subtitle="The first crossing", banks=((0, 380), (590, 719), (759, 960)),
         gaps=((380, 590),), fragments=(220,), lanterns=(672,), souls=(775,), exit=895,
         tint=(23, 49, 44)),
    dict(name="Crystal Cavern", subtitle="Paths beneath the stone", banks=((0, 300), (420, 580), (700, 960)),
         gaps=((300, 420), (580, 700)), fragments=(170, 510), lanterns=(475,), souls=(530, 785), exit=905,
         tint=(31, 43, 61)),
    dict(name="Lost Village", subtitle="The sleeping windows", banks=((0, 280), (380, 630), (730, 960)),
         gaps=((280, 380), (630, 730)), fragments=(175, 530), lanterns=(425, 565, 778),
         souls=(490, 820), exit=910, tint=(52, 43, 40)),
    dict(name="Floating Kingdom", subtitle="Above the quiet clouds", banks=((0, 240), (360, 500), (620, 760), (850, 960)),
         gaps=((240, 360), (500, 620), (760, 850)), fragments=(150, 445, 690),
         lanterns=(675,), souls=(430, 680, 885), exit=927, tint=(29, 45, 58), temporary=True),
    dict(name="Heart of Darkness", subtitle="The last ember", banks=((0, 270), (390, 610), (730, 960)),
         gaps=((270, 390), (610, 730)), fragments=(175, 520), lanterns=(440, 565, 790),
         souls=(485, 820, 865), exit=925, tint=(34, 32, 48)),
)


def save_path():
    base = Path(os.getenv("LOCALAPPDATA") or Path.home()) / "SoulLight"
    base.mkdir(parents=True, exist_ok=True)
    return base / "progress.json"


def load_progress():
    try:
        data = json.loads(save_path().read_text(encoding="utf-8"))
        return max(0, min(len(LEVELS), int(data.get("completed", 0))))
    except (OSError, ValueError, TypeError, AttributeError, OverflowError):
        return 0


def save_progress(completed):
    path = save_path()
    pending = path.with_suffix(".tmp")
    pending.write_text(json.dumps({"completed": completed}), encoding="utf-8")
    pending.replace(path)


def text(screen, font, message, center, color=PALE, alpha=255):
    surface = font.render(message, True, color)
    surface.set_alpha(alpha)
    screen.blit(surface, surface.get_rect(center=center))


def lumi(screen, center, frame, scale=1):
    """The small ghost is the only light in the menu darkness."""
    x, y = map(int, center)
    breath = math.sin(frame / 31) * 2
    glow = pygame.Surface((160, 160), pygame.SRCALPHA)
    for radius, opacity in ((70, 7), (52, 11), (34, 17)):
        pygame.draw.circle(glow, (245, 205, 129, opacity), (80, 80), int(radius + breath))
    screen.blit(glow, (x - 80, y - 80))
    w = int(15 * scale)
    h = int(23 * scale)
    pygame.draw.circle(screen, (247, 238, 216), (x, y - h // 3), w)
    pygame.draw.polygon(screen, (247, 238, 216), [(x-w, y-h//3), (x-w, y+h),
                        (x-w//2, y+h-3), (x, y+h), (x+w//2, y+h-3),
                        (x+w, y+h), (x+w, y-h//3)])
    pygame.draw.circle(screen, (41, 45, 49), (x-5, y-7), 2)
    pygame.draw.circle(screen, (41, 45, 49), (x+5, y-7), 2)
    pygame.draw.line(screen, (182, 112, 91), (x-w+2, y+5), (x+w-2, y+5), 3)


class Room:
    def __init__(self, number):
        self.number = number
        self.data = LEVELS[number]
        self.player = pygame.Rect(75, GROUND-30, 26, 30)
        self.vy = 0.0
        self.grounded = True
        self.energy = 0
        self.fragments = set(self.data["fragments"])
        self.lit = set()
        self.rescued = set()
        self.bridges = {}
        self.frame = 0
        self.events = []
        self.hint = ""
        self.hint_timer = 0
        self.mistakes = {}
        self.tutorial_seen = set()
        self.complete_frames = 0

    def prompt(self, key, message, near):
        if key not in self.tutorial_seen and near:
            self.hint = message
            self.hint_timer = 180
            self.tutorial_seen.add(key)

    def update(self, direction, pressed):
        self.frame += 1
        if self.complete_frames:
            self.complete_frames += 1
            return "done" if self.complete_frames > 170 else None
        if self.hint_timer:
            self.hint_timer -= 1
        else:
            self.hint = ""
        self.prompt("move", "A / D to move. Space to jump.", self.player.x < 170 and self.frame > 25)
        self.prompt("fragment", "Collect fragments to restore your light energy.",
                    bool(self.fragments) and abs(self.player.centerx-min(self.fragments)) < 110)
        self.prompt("burst", "Press E to burst light near a hidden path.",
                    any(abs(self.player.centerx-a) < 100 for a, _ in self.data["gaps"]))
        if pygame.K_SPACE in pressed and self.grounded:
            self.vy = -13
            self.grounded = False
            self.events.append("jump")
            self.tutorial_seen.add("move")
        if pygame.K_e in pressed:
            def distance(gap):
                return min(abs(self.player.centerx-edge) for edge in gap)

            near = [gap for gap in self.data["gaps"] if distance(gap) < 96]
            gap = min(near, key=distance, default=None)
            if gap is not None and (self.energy or gap in self.bridges) and not self.bridges.get(gap):
                if gap not in self.bridges:
                    self.energy -= 1
                self.bridges[gap] = 190 if self.data.get("temporary") else -1
                self.events.append("burst")
                self.hint = ""
                self.tutorial_seen.add("burst")
            elif gap is None or gap not in self.bridges:
                spot = min((a for a, _ in self.data["gaps"]), key=lambda a: abs(a-self.player.centerx))
                count = self.mistakes.get(spot, 0) + 1
                self.mistakes[spot] = count
                if count >= 2:
                    self.hint = "Find a fragment, then burst light at the gap."
                    self.hint_timer = 180
        if pygame.K_f in pressed:
            self.interact()
        self.player.x = max(0, min(WIDTH-self.player.width, self.player.x+direction*4))
        if direction and self.grounded and self.frame % 15 == 0:
            self.events.append("footstep")
        last_bottom = self.player.bottom
        self.vy = min(18, self.vy+.7)
        self.player.y += round(self.vy)
        self.grounded = False
        platforms = [pygame.Rect(a, GROUND, b-a, HEIGHT-GROUND) for a, b in self.data["banks"]]
        platforms += [pygame.Rect(a, GROUND, b-a, 14) for (a, b), life in self.bridges.items() if life]
        for platform in platforms:
            if last_bottom <= platform.top and self.player.colliderect(platform):
                self.player.bottom = platform.top
                self.vy = 0
                self.grounded = True
                break
        if self.player.top > HEIGHT:
            spot = max(self.lit) if self.lit else 95
            gap = min(self.data["gaps"], key=lambda g: abs(g[0]-self.player.centerx))[0]
            self.mistakes[gap] = self.mistakes.get(gap, 0)+1
            if self.mistakes[gap] >= 2:
                self.hint = "Try a light burst before crossing."
                self.hint_timer = 220
            self.player.midbottom = (spot, GROUND)
            self.vy = 0
            self.grounded = True
            self.events.append("return")
        for x in tuple(self.fragments):
            if self.player.colliderect(pygame.Rect(x-10, GROUND-34, 20, 24)):
                self.fragments.remove(x)
                self.energy += 1
                self.events.append("fragment")
                self.hint = ""
        for gap, life in tuple(self.bridges.items()):
            if life > 0:
                self.bridges[gap] = life-1

    def interact(self):
        x = self.player.centerx
        for lantern in self.data["lanterns"]:
            if abs(x-lantern) < 35 and self.grounded and lantern not in self.lit:
                prior = self.data["lanterns"].index(lantern)
                if prior and self.data["lanterns"][prior-1] not in self.lit:
                    self.hint = "Light the lanterns in order."
                    self.hint_timer = 180
                    self.mistakes[lantern] = self.mistakes.get(lantern, 0)+1
                else:
                    self.lit.add(lantern)
                    self.events.append("lantern")
                    self.hint = ""
                return
        for soul in self.data["souls"]:
            if abs(x-soul) < 35 and self.grounded and soul not in self.rescued:
                self.rescued.add(soul)
                self.events.append("soul")
                return
        if abs(x-self.data["exit"]) < 36 and self.grounded:
            if len(self.lit) == len(self.data["lanterns"]) and len(self.rescued) == len(self.data["souls"]):
                self.complete_frames = 1
                self.events.append("success")
            else:
                self.hint = "Light every lantern and guide every soul home."
                self.hint_timer = 180

    def draw(self, screen, fonts):
        regular, large, small = fonts
        restored = len(self.rescued) == len(self.data["souls"]) and bool(self.lit)
        tint = self.data["tint"]
        screen.fill(tuple(min(255, c+15) for c in tint) if restored else tint)
        rng = random.Random(79+self.number)
        for i in range(30):
            x = rng.randrange(WIDTH)
            top = rng.randrange(120, 365)
            color = (34, 65, 60) if restored else tuple(max(4, c-10) for c in tint)
            pygame.draw.polygon(screen, color, [(x-35, GROUND), (x, top), (x+35, GROUND)])
        for i in range(46):
            x = (i*137+self.frame*(.3+i%3*.17)) % WIDTH
            y = (i*71+self.frame*(.4+i%4*.12)) % GROUND
            pygame.draw.circle(screen, (108, 129, 139), (int(x), int(y)), 1)
        for a, b in self.data["banks"]:
            pygame.draw.rect(screen, (11, 23, 25) if restored else (10, 15, 24), (a, GROUND, b-a, HEIGHT-GROUND))
            pygame.draw.line(screen, (108, 133, 107) if restored else (63, 77, 83), (a, GROUND), (b, GROUND), 3)
        for (a, b), life in self.bridges.items():
            if life:
                pygame.draw.line(screen, (214, 180, 113), (a, GROUND), (b, GROUND), 6)
        for x in self.fragments:
            pygame.draw.circle(screen, (224, 188, 111), (x, GROUND-27), 7)
        for x in self.data["lanterns"]:
            lit = x in self.lit
            if lit:
                pygame.draw.circle(screen, (190, 131, 66), (x, GROUND-27), 23, 1)
            pygame.draw.rect(screen, GOLD if lit else MUTED, (x-8, GROUND-37, 16, 31), 2, border_radius=4)
        for x in self.data["souls"]:
            if x not in self.rescued:
                pygame.draw.circle(screen, (143, 213, 210), (x, GROUND-22), 9)
        x = self.data["exit"]
        pygame.draw.rect(screen, GOLD if restored else MUTED, (x-16, GROUND-66, 32, 66), 2, border_radius=14)
        lumi(screen, self.player.center, self.frame, .7)
        text(screen, regular, self.data["name"], (140, 28))
        text(screen, small, f"Light {self.energy}   Lanterns {len(self.lit)}/{len(self.data['lanterns'])}   Souls {len(self.rescued)}/{len(self.data['souls'])}", (245, 58), MUTED)
        if self.hint and self.hint_timer:
            alpha = min(255, self.hint_timer*6, (180-self.hint_timer)*12 if self.hint_timer <= 180 else 255)
            text(screen, regular, self.hint, (WIDTH//2, 468), PALE, max(0, alpha))
        text(screen, small, "A/D move    Space jump    E burst    F interact    Esc pause", (WIDTH//2, 515), MUTED)
        if self.complete_frames:
            p = min(1, self.complete_frames/48)
            warm = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            warm.fill((183, 138, 74, int(75*p)))
            screen.blit(warm, (0, 0))
            for i in range(18):
                angle = i*math.tau/18
                radius = 20+85*p
                point = (int(self.player.centerx+math.cos(angle)*radius),
                         int(self.player.centery+math.sin(angle)*radius))
                pygame.draw.circle(screen, GOLD, point, 1+i%2)
            if self.number == 4:
                for i in range(0, WIDTH, 40):
                    height = 30+int(25*math.sin(i/67))
                    pygame.draw.line(screen, (174, 171, 120), (i, GROUND),
                                     (i, GROUND-height), 2)
                text(screen, regular, "The world remembers its light", (WIDTH//2, 335), GOLD, int(255*p))
            text(screen, large, "Level Complete!", (WIDTH//2, 190), GOLD, int(255*p))
            text(screen, regular, "You did great.", (WIDTH//2, 265), PALE, int(255*p))


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Soul Light: The Last Ember")
        self.fonts = (pygame.font.Font(None, 27), pygame.font.Font(None, 74), pygame.font.Font(None, 21))
        self.logo_font = pygame.font.SysFont("georgia", 68)
        self.clock = pygame.time.Clock()
        self.mode = "title"
        self.frame = 0
        self.selection = 0
        self.completed = load_progress()
        self.room = None
        self.loading_started = 0
        self.volume = .5
        self.beds = audio.load_beds() if pygame.mixer.get_init() else {}
        self.menu_cue = audio.cue("menu") if self.beds else None
        self.world_cues = [
            {kind: audio.cue(kind, world, TRANSITION_MS / 1000) for kind in audio.WORLD_CUES}
            for world in range(len(LEVELS))
        ] if self.beds else []
        if self.beds:
            pygame.mixer.set_num_channels(12)
            pygame.mixer.set_reserved(5)
        self.music = pygame.mixer.Channel(0) if self.beds else None
        self.other_music = pygame.mixer.Channel(2) if self.beds else None
        self.ambience = pygame.mixer.Channel(1) if self.beds else None
        self.bells = pygame.mixer.Channel(3) if self.beds else None
        self.transition = pygame.mixer.Channel(4) if self.beds else None
        self.active_music = None
        self.save_error = False

    def play_cue(self, name, world=None):
        if name == "menu":
            sound = self.menu_cue
        elif self.world_cues:
            sound = self.world_cues[self.room.number if world is None else world][name]
        else:
            return
        if sound:
            sound.set_volume(self.volume)
            if name in ("loading", "welcome"):
                self.transition.play(sound)
            else:
                sound.play()

    def start(self, number):
        self.room = Room(number)
        self.mode = "loading"
        self.loading_started = pygame.time.get_ticks()
        self.music_for_mode()
        self.play_cue("loading")

    def finish_loading(self):
        self.mode = "play"
        self.play_cue("welcome")

    def music_for_mode(self):
        if not self.beds:
            return
        desired = None
        mode = self.return_mode if self.mode == "settings" else self.mode
        if mode in ("title", "menu", "map"):
            desired = "title"
        elif mode in ("play", "pause", "complete") and self.room:
            desired = ("restoration" if self.room.number == 0 and self.room.lit else
                       ("exploration" if self.room.number == 0 else f"world_{self.room.number+1}"))
        if desired != self.active_music:
            self.bells.fadeout(650)
            if self.active_music:
                self.music.fadeout(900 if self.mode == "loading" else 450)
                self.music, self.other_music = self.other_music, self.music
            if desired:
                bell_name = "exploration" if desired == "restoration" else desired
                self.bells.play(self.beds[bell_name + "_bells"], loops=-1, fade_ms=550)
                self.bells.set_volume(self.volume * .8)
                self.music.play(self.beds[desired], loops=-1, fade_ms=550)
                self.music.set_volume(self.volume * (.9 if desired == "title" else .7))
            self.active_music = desired
        in_forest = mode in ("play", "pause", "complete") and self.room.number == 0
        if in_forest and not self.ambience.get_busy():
            self.ambience.play(self.beds["forest_night"], loops=-1, fade_ms=900)
            self.ambience.set_volume(self.volume*.5)
        elif not in_forest and self.ambience.get_busy():
            self.ambience.fadeout(450)

    def handle(self, key):
        if self.mode == "title":
            if key == pygame.K_RETURN:
                self.mode = "menu"
                self.selection = 0
                self.play_cue("menu")
        elif self.mode in ("menu", "pause"):
            options = ("Continue", "New Game", "Level Select", "Settings", "Quit") if self.mode == "menu" else ("Resume", "Settings", "Exit to Main Menu")
            if key in (pygame.K_UP, pygame.K_w):
                self.selection = (self.selection-1) % len(options)
                self.play_cue("menu")
            elif key in (pygame.K_DOWN, pygame.K_s):
                self.selection = (self.selection+1) % len(options)
                self.play_cue("menu")
            elif key == pygame.K_RETURN:
                choice = options[self.selection]
                self.play_cue("menu")
                if choice == "Continue":
                    self.start(min(self.completed, 4))
                elif choice == "New Game":
                    self.start(0)
                elif choice == "Level Select":
                    self.mode = "map"
                    self.selection = min(self.completed, 4)
                    self.play_cue("node", self.selection)
                elif choice == "Settings":
                    self.return_mode = self.mode
                    self.mode = "settings"
                elif choice == "Resume":
                    self.mode = "play"
                elif choice == "Exit to Main Menu":
                    self.mode = "menu"
                    self.selection = 0
                elif choice == "Quit":
                    return False
            elif key == pygame.K_ESCAPE and self.mode == "pause":
                self.mode = "play"
        elif self.mode == "map":
            previous = self.selection
            if key in (pygame.K_LEFT, pygame.K_a):
                self.selection = max(0, self.selection-1)
            elif key in (pygame.K_RIGHT, pygame.K_d):
                self.selection = min(4, self.selection+1)
            elif key == pygame.K_RETURN and self.selection <= self.completed:
                self.start(self.selection)
            elif key == pygame.K_ESCAPE:
                self.mode = "menu"
                self.selection = 0
            if self.mode == "map" and self.selection != previous:
                self.play_cue("node", self.selection)
        elif self.mode == "settings":
            if key in (pygame.K_LEFT, pygame.K_a):
                self.volume = max(0, round(self.volume-.1, 1))
            elif key in (pygame.K_RIGHT, pygame.K_d):
                self.volume = min(1, round(self.volume+.1, 1))
            if self.music:
                multiplier = .9 if self.active_music == "title" else .7
                self.music.set_volume(self.volume*multiplier)
                self.bells.set_volume(self.volume * .8)
                self.ambience.set_volume(self.volume*.5)
            if key in (pygame.K_ESCAPE, pygame.K_RETURN):
                self.mode = self.return_mode
                self.selection = 0
        elif self.mode == "play" and key == pygame.K_ESCAPE:
            self.mode = "pause"
            self.selection = 0
        elif self.mode == "complete" and key == pygame.K_RETURN:
            self.mode = "map"
            self.selection = min(self.completed, 4)
            self.play_cue("node", self.selection)
        return True

    def draw_dark(self):
        regular, large, small = self.fonts
        self.screen.fill(INK)
        rng = random.Random(42)
        for i in range(38):
            x = (rng.randrange(WIDTH)+math.sin(self.frame/90+i)*8) % WIDTH
            y = (rng.randrange(HEIGHT)+self.frame*(.12+i%3*.06)) % HEIGHT
            pygame.draw.circle(self.screen, (50, 48, 40), (int(x), int(y)), 1)
        if self.mode == "title":
            drift = 0 if self.frame % 300 < 230 else 15*math.sin((self.frame%300-230)/70*math.pi)
            x = int(WIDTH/2+drift)
            ground = pygame.Surface((170, 36), pygame.SRCALPHA)
            ground_alpha = 7+int(18*abs(drift)/15)
            pygame.draw.ellipse(ground, (126, 105, 71, ground_alpha), (0, 13, 170, 22))
            self.screen.blit(ground, (x-85, 357))
            lumi(self.screen, (x, 342), self.frame)
            self.draw_logo(155)
            alpha = int(min(255, max(0, self.frame-60)*6) * (.85+.15*math.sin(self.frame/65)))
            text(self.screen, regular, "The Last Ember", (WIDTH//2, 215), PALE, alpha)
            text(self.screen, small, "Enter to begin", (WIDTH//2, 465), MUTED, alpha)
        elif self.mode == "menu":
            lumi(self.screen, (300, 285), self.frame)
            self.draw_logo(105)
            options = ("Continue", "New Game", "Level Select", "Settings", "Quit")
            for i, option in enumerate(options):
                y = 195+i*52
                color = GOLD if i == self.selection else MUTED
                if i == self.selection:
                    beam = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                    pygame.draw.line(beam, (204, 159, 91, 22), (320, 285), (540, y), 3)
                    pygame.draw.circle(beam, (204, 159, 91, 27), (540, y), 35)
                    self.screen.blit(beam, (0, 0))
                text(self.screen, regular, option, (610, y), color)
        elif self.mode == "map":
            text(self.screen, large, "A path through the dark", (WIDTH//2, 95), GOLD)
            positions = [(125+i*176, 300-int(34*math.sin(i*1.3))) for i in range(5)]
            for a, b in zip(positions, positions[1:]):
                for step in range(1, 12):
                    p = step/12
                    pygame.draw.circle(self.screen, (77, 78, 69), (int(a[0]+(b[0]-a[0])*p), int(a[1]+(b[1]-a[1])*p)), 2)
            for i, (x, y) in enumerate(positions):
                lit = i <= self.completed
                color = GOLD if lit else (75, 80, 84)
                if i == self.selection:
                    pygame.draw.circle(self.screen, color, (x, y), 31, 1)
                pygame.draw.rect(self.screen, color, (x-10, y-14, 20, 28), 2, border_radius=5)
                pygame.draw.circle(self.screen, color, (x, y), 4 if lit else 2)
                text(self.screen, small, str(i+1), (x, y+42), color)
            text(self.screen, regular, LEVELS[self.selection]["name"], (WIDTH//2, 407), PALE)
            text(self.screen, small, "Enter to travel   /   Left and Right to choose   /   Esc to return" if self.selection <= self.completed else "Locked   /   Complete the previous world to continue", (WIDTH//2, 465), MUTED)
        elif self.mode == "settings":
            text(self.screen, large, "Settings", (WIDTH//2, 125), GOLD)
            text(self.screen, regular, f"Volume   {round(self.volume*100)}%", (WIDTH//2, 230))
            text(self.screen, small, "Left / Right to adjust", (WIDTH//2, 269), MUTED)
            text(self.screen, regular, "A/D Move    Space Jump    E Burst    F Interact", (WIDTH//2, 345))
            text(self.screen, small, "Enter or Esc to return", (WIDTH//2, 445), MUTED)

    def draw_logo(self, y):
        """Serif letters illuminated individually like small embers."""
        name = "Soul Light"
        widths = [self.logo_font.size(letter)[0] for letter in name]
        x = (WIDTH-sum(widths))//2
        for i, letter in enumerate(name):
            shimmer = .92+.08*math.sin(self.frame/39+i*1.7)
            color = (int(247*shimmer), int(219*shimmer), int(164*shimmer))
            glyph = self.logo_font.render(letter, True, color)
            glow = self.logo_font.render(letter, True, (181, 119, 55))
            glow.set_alpha(24)
            for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
                self.screen.blit(glow, (x+dx, y-glyph.get_height()//2+dy))
            self.screen.blit(glyph, (x, y-glyph.get_height()//2))
            x += widths[i]

    def draw_loading(self, elapsed):
        regular, large, small = self.fonts
        progress = min(1, max(0, elapsed / TRANSITION_MS))
        tint = self.room.data["tint"]
        for y in range(0, HEIGHT, 4):
            shade = .3 + .55 * math.sin(math.pi * y / HEIGHT) ** 2
            pygame.draw.rect(self.screen, tuple(round(c*shade) for c in tint), (0, y, WIDTH, 4))
        for i in range(34):
            x = (i*137 + elapsed*.035) % WIDTH
            y = (i*73 - elapsed*.022) % HEIGHT
            pygame.draw.circle(self.screen, (77, 74, 61), (int(x), int(y)), 1+i%2)
        center = (WIDTH//2, 166)
        for radius in (46, 53):
            pygame.draw.circle(self.screen, (106, 94, 71), center, radius, 1)
        lumi(self.screen, (center[0], center[1]+4*math.sin(progress*math.tau)), self.frame)
        text(self.screen, small, f"WORLD {self.room.number+1} / {len(LEVELS)}", (480, 242), GOLD)
        text(self.screen, large, self.room.data["name"], (480, 300), PALE)
        text(self.screen, regular, self.room.data["subtitle"], (480, 354), MUTED)
        pygame.draw.line(self.screen, (81, 80, 71), (352, 418), (608, 418), 2)
        tip = 352 + round(256*progress)
        pygame.draw.line(self.screen, GOLD, (352, 418), (tip, 418), 2)
        pygame.draw.circle(self.screen, GOLD, (tip, 418), 4)
        text(self.screen, small, "Soul Light : made by Group 4: Pabalan, Bue, Delos Reyes, and De Marquez",
             (WIDTH//2, 490), MUTED)

    def draw(self):
        if self.mode in ("title", "menu", "map", "settings"):
            self.draw_dark()
        elif self.mode == "loading":
            self.draw_loading(pygame.time.get_ticks() - self.loading_started)
        else:
            self.room.draw(self.screen, self.fonts)
            if self.mode == "pause":
                shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                shade.fill((3, 5, 9, 210))
                self.screen.blit(shade, (0, 0))
                text(self.screen, self.fonts[1], "Paused", (WIDTH//2, 135), GOLD)
                for i, option in enumerate(("Resume", "Settings", "Exit to Main Menu")):
                    text(self.screen, self.fonts[0], option, (WIDTH//2, 230+i*62), GOLD if i == self.selection else MUTED)
            elif self.mode == "complete":
                message = ("Progress could not be saved. Enter to return to the map."
                           if self.save_error else "Enter to return to the world map")
                text(self.screen, self.fonts[2], message, (WIDTH//2, 470), PALE)

    def run(self):
        while True:
            pressed = set()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    return
                if event.type == pygame.KEYDOWN:
                    pressed.add(event.key)
                    if not self.handle(event.key):
                        pygame.quit()
                        return
                if event.type == pygame.MOUSEMOTION and self.mode in ("menu", "pause"):
                    choices = 5 if self.mode == "menu" else 3
                    first = 195 if self.mode == "menu" else 230
                    spacing = 52 if self.mode == "menu" else 62
                    for i in range(choices):
                        if abs(event.pos[1]-(first+i*spacing)) < 20:
                            self.selection = i
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if self.mode in ("menu", "pause", "map"):
                        if self.mode == "map":
                            self.selection = max(0, min(4, round((event.pos[0]-125)/176)))
                            self.play_cue("node", self.selection)
                        if not self.handle(pygame.K_RETURN):
                            pygame.quit()
                            return
            self.frame += 1
            if self.mode == "loading":
                if pygame.time.get_ticks() - self.loading_started >= TRANSITION_MS:
                    self.finish_loading()
            elif self.mode == "play":
                keys = pygame.key.get_pressed()
                direction = int(keys[pygame.K_d] or keys[pygame.K_RIGHT])-int(keys[pygame.K_a] or keys[pygame.K_LEFT])
                if self.room.update(direction, pressed) == "done":
                    self.completed = max(self.completed, self.room.number+1)
                    try:
                        save_progress(self.completed)
                        self.save_error = False
                    except OSError:
                        self.save_error = True
                    self.mode = "complete"
                for event in self.room.events:
                    self.play_cue(event)
                self.room.events.clear()
            self.music_for_mode()
            self.draw()
            pygame.display.flip()
            self.clock.tick(60)


if __name__ == "__main__":
    game = Game()
    if "--smoke-test" in sys.argv:
        for world in range(len(LEVELS)):
            game.start(world)
            game.music_for_mode()
            game.draw()
            game.finish_loading()
            game.music_for_mode()
            game.draw()
        pygame.quit()
    else:
        game.run()
