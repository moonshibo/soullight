"""Soul Light: the five crossings."""

import json
import math
import os
import random
import sys
from pathlib import Path

import pygame

import audio
from lumi import FAREWELL_MS, Opening, PeekingLumi, shuffled

from journey import (DEATH_MS, LEVELS, Room, card, death, draw_lumi, draw_map, panel, scene,
                     shade, story)

WIDTH, HEIGHT = 960, 540
INK = (0, 0, 0)
GOLD = (246, 216, 157)
PALE = (217, 225, 218)
MUTED = (145, 160, 162)
TRANSITION_MS = 1350
PORTAL_MS = 1450


def save_path():
    base = Path(os.getenv("LOCALAPPDATA") or Path.home()) / "SoulLight"
    base.mkdir(parents=True, exist_ok=True)
    return base / "progress.json"


def campaign(completed):
    return dict(completed=completed, hearts=3, current=min(4,completed), rooms={})


def load_progress():
    try:
        data=json.loads(save_path().read_text(encoding="utf-8"))
        completed=max(0,min(5,int(data["completed"])))
        if "rooms" not in data:
            return campaign(completed)
        if type(data["current"]) is not int or type(data["hearts"]) is not int:
            return None
        data["completed"] = completed
        if data["hearts"] not in (1,2,3) or data["current"] not in range(min(5,completed+1)):
            return None
        for key,state in data["rooms"].items():
            if key not in ("0","1","2","3","4"):
                return None
            room=Room(int(key),data["hearts"],state)
            if not room.lit.issubset(room.lamps) or not room.rescued.issubset(room.souls):
                return None
            if room.checkpoint not in [80,*room.lit]:
                return None
        return data
    except (OSError,ValueError,TypeError,AttributeError,KeyError,IndexError,OverflowError):
        return None


def text(screen, font, message, center, color=PALE, alpha=255):
    surface = font.render(message, False, color)
    surface.set_alpha(alpha)
    screen.blit(surface, surface.get_rect(center=center))


MENU = ("Continue", "New Game", "Settings", "Exit")
PAUSE = ("Resume", "Save Game", "Restart Level", "Settings", "Exit to Main Menu")


PIXEL_SIZE = (320, 180)
MENU_X = 212


def choice_box(index, paused=False):
    if paused:
        return pygame.Rect(348, 195 + index*54, 264, 44)
    return pygame.Rect((MENU_X-46)*3, (70+index*22)*3, 276, 48)


def sparkle(surface, x, y, size, color):
    pygame.draw.line(surface, color, (x-size, y), (x+size, y))
    pygame.draw.line(surface, color, (x, y-size), (x, y+size))


# Each hexadecimal digit pair represents a row of five pixels.
LETTERS = {
    "!": "04040404040004",
    "S": "0f10100e01011e", "O": "0e11111111110e", "U": "1111111111110e",
    "L": "1010101010101f", "I": "0e04040404040e", "G": "0f10101711110f",
    "H": "1111111f111111", "T": "1f040404040404", "A": "0e11111f111111",
    "E": "1f10101e10101f", "M": "111b1515111111", "B": "1e11111e11111e",
    "R": "1e11111e141211", "C": "0f10101010100f", "N": "11191515131111",
    "W": "11111115151b11", "V": "11111111110a04", "X": "11110a040a1111",
    "D": "1e11111111111e", "K": "11121418141211", "F": "1f10101e101010",
    "P": "1e11111e101010", "Y": "11110a04040404",
}


def pixel_text(canvas, label, y, color, scale=1, center=MENU_X):
    x = center - (len(label)*6-1)*scale//2
    for letter in label.upper():
        if letter != " ":
            for row, bits in enumerate(bytes.fromhex(LETTERS[letter])):
                for col in range(5):
                    if bits & (16 >> col):
                        pygame.draw.rect(canvas, color, (x+col*scale, y+row*scale, scale, scale))
        x += 6*scale


def night_sky():
    sky = pygame.Surface(PIXEL_SIZE)
    rng = random.Random(68)
    for y in range(180):
        for x in range(320):
            light = max(0, 1-math.hypot((x-82)/140, (y-94)/107))
            band = int(light*16)
            sky.set_at((x, y), (12+band, 13+band*3, 34+band*4))
    for _ in range(155):
        x, y = rng.randrange(320), rng.randrange(135)
        sky.set_at((x, y), rng.choice(("#44476b", "#8b96b3", "#686894")))
    for radius in range(27, 13, -1):
        pygame.draw.circle(sky, (56-radius, 95-radius, 137-radius), (124, 57), radius)
    pygame.draw.circle(sky, "#ffe1a4", (124, 57), 14)
    pygame.draw.circle(sky, "#fff2ca", (124, 56), 13)
    pygame.draw.circle(sky, "#24466c", (130, 52), 13)
    for layer, color in enumerate(("#223659", "#192545", "#101731", "#090d20")):
        for x in range(0, 325, 3):
            base = round(112+layer*17+12*math.sin(x/29+layer))
            pygame.draw.rect(sky, color, (x, base, 3, 85))
            height = rng.randrange(9, 27+layer*6)
            if x % 9 == 0:
                for tier in range(4):
                    tip = base-height+tier*height//5
                    width = 2+tier*2
                    pygame.draw.polygon(sky, color, [(x, tip), (x-width, tip+height//2),
                                                      (x+width, tip+height//2)])
    for margin, color in ((0, "#08091a"), (5, "#695475"), (6, "#241b38"),
                          (8, "#c59865"), (9, "#392a46")):
        pygame.draw.rect(sky, color, (margin, margin, 320-2*margin, 180-2*margin),
                         5 if margin == 0 else 1)
    for x in (8, 311):
        for y in (8, 171):
            pygame.draw.polygon(sky, "#e3b773", [(x-5,y), (x,y-5), (x+5,y), (x,y+5)])
            sparkle(sky, x, y, 2, "#fff4c8")
    return sky


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Soul Light: The Last Ember")
        self.fonts = (pygame.font.Font(None, 27), pygame.font.Font(None, 74), pygame.font.Font(None, 21))
        self.sky = night_sky()
        self.clock = pygame.time.Clock()
        self.mode = "title"
        self.frame = 0
        self.selection = 0
        self.progress = load_progress()
        self.since = 0
        self.saved_at = -3000
        self.room = None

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
        self.keyboard_selection = 0
        self.mouse_selecting = False
        self.exit_started = None
        self.peek = PeekingLumi()
        sign = pygame.Surface((146, 26), pygame.SRCALPHA)
        for inset, color in enumerate(("#785363", GOLD, "#261b32")):
            pygame.draw.rect(sign, color, (inset, inset, 146-2*inset, 26-2*inset), border_radius=4)
        pixel_text(sign, "Click ENTER to begin", 10, "#fff0cf", center=73)
        for x in (7, 138):
            sparkle(sign, x, 13, 2, GOLD)
        boo = pygame.Surface((48, 15), pygame.SRCALPHA)
        pixel_text(boo, "BOO!", 0, "#ffc8d3", 2, center=24)
        self.opening = Opening(pygame.time.get_ticks(), sign, boo)
        self.active_music = None
        self.forest_ambience_active = False
        self.save_error = False
        self.hurt_clips = shuffled(("hurt1", "hurt2", "hurt3"))

    def play_cue(self, name, world=None):
        if name=="return" and self.beds:
            sound = self.beds[next(self.hurt_clips)]
        elif name=="success" and self.beds:
            sound=self.beds["triumph"]
        elif name == "menu":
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

    def save(self):
        try:
            path = save_path()
            if self.progress is None:
                path.unlink(missing_ok=True)
            else:
                pending = path.with_suffix(".tmp")
                pending.write_text(json.dumps(self.progress), encoding="utf-8")
                pending.replace(path)
            self.save_error = False
        except OSError:
            self.save_error = True

    def checkpoint(self):
        self.progress["rooms"][str(self.room.number)] = self.room.snapshot()
        self.progress["hearts"] = self.room.hearts
        self.progress["current"] = self.room.number
        self.save()

    def page(self, mode):
        self.mode = mode
        self.selection = 0
        self.mouse_selecting = False
        self.since = pygame.time.get_ticks()

    def begin(self):
        self.progress = campaign(0)
        self.save()
        self.page("intro")

    def start(self, number):
        self.room = Room(number, self.progress["hearts"], self.progress["rooms"].get(str(number)))
        self.page("loading")

        self.music_for_mode()
        self.play_cue("loading")

    def world_map(self):
        self.page("map")
        self.selection = self.progress["current"]
        self.play_cue("node", self.selection)

    def advance(self, skip=False):
        if self.mode=="death":
            if pygame.time.get_ticks()-self.since>=DEATH_MS:
                self.show_menu()
            return
        if self.mode=="complete":
            self.world_map()
            return
        if self.selection==2 or skip:
            if self.mode=="intro":
                self.start(0)
            else:
                self.show_menu()
            return
        self.selection += 1
        self.since = pygame.time.get_ticks()

    def options(self):
        if self.mode=="saves":
            return ("Load Game", "Delete Save", "Back") if self.progress else ("New Game", "Back")
        return {"menu": MENU, "pause": PAUSE, "restart": ("Cancel","Restart Level"), "delete": ("Cancel","Delete Save"),
                "overwrite": ("Cancel","Start Over")}[self.mode]

    def choose(self):
        choice = self.options()[self.selection]
        self.play_cue("menu")
        if choice=="Continue":
            self.page("saves")
        elif choice=="New Game":
            if self.progress:
                self.page("overwrite")
            else:
                self.begin()
        elif choice=="Start Over":
            self.begin()
        elif choice=="Cancel":
            if self.mode=="restart":
                self.page("pause")
            elif self.mode=="delete":
                self.page("saves")
            else:
                self.show_menu()
        elif choice=="Delete Save":
            if self.mode=="delete":
                old = self.progress
                self.progress = None
                self.save()
                if self.save_error:
                    self.progress = old
                self.page("saves")
            else:
                self.page("delete")
        elif choice=="Load Game":
            self.world_map()
        elif choice=="Resume":
            self.page("play")
        elif choice=="Restart Level":
            if self.mode=="restart":
                number=self.room.number
                self.progress["rooms"].pop(str(number),None)
                self.progress["hearts"]=self.room.hearts
                self.progress["current"]=number
                self.save()
                self.start(number)
            else:
                self.page("restart")
        elif choice=="Save Game":
            self.checkpoint()
            self.saved_at = pygame.time.get_ticks()
        elif choice=="Settings":
            self.return_mode = self.mode
            self.page("settings")
        elif choice in ("Back","Exit to Main Menu"):
            if self.mode=="pause":
                self.checkpoint()
            self.show_menu()
        elif choice=="Exit":
            self.exit_started = pygame.time.get_ticks()
            if pygame.mixer.get_init():
                pygame.mixer.fadeout(FAREWELL_MS - 150)


    def finish_loading(self):
        self.mode = "play"
        self.play_cue("welcome")

    def music_for_mode(self):
        if not self.beds or self.exit_started is not None:
            return
        desired = None
        mode = self.return_mode if self.mode == "settings" else self.mode
        if mode in ("title", "menu", "map", "intro", "ending", "saves", "delete", "overwrite"):
            desired = "title"
        elif mode == "death":
            desired = "nightmare"
        elif mode in ("play", "pause", "restart") and self.room:
            desired = ("restoration" if self.room.number == 0 and self.room.lit else
                       ("exploration" if self.room.number == 0 else f"world_{self.room.number+1}"))
        if desired != self.active_music:
            self.bells.fadeout(650)
            if self.active_music:
                self.music.fadeout(900 if self.mode == "loading" else 450)
                self.music, self.other_music = self.other_music, self.music
            if desired:
                if desired!="nightmare":
                    melody = "title_bells" if desired=="title" else f"theme{self.room.number}"
                    self.bells.play(self.beds[melody], loops=-1, fade_ms=550)
                    self.bells.set_volume(self.volume * .8)
                self.music.play(self.beds[desired], loops=-1, fade_ms=550)
                self.music.set_volume(self.volume * (.9 if desired == "title" else .7))
            self.active_music = desired
        in_forest = mode in ("play", "pause", "restart") and self.room is not None and self.room.number == 0
        if in_forest != self.forest_ambience_active:
            self.forest_ambience_active = in_forest
            if in_forest:
                self.ambience.play(self.beds["forest_night"], loops=-1, fade_ms=900)
                self.ambience.set_volume(self.volume * .5)
            else:
                self.ambience.fadeout(450)

    def handle(self, key):
        if self.exit_started is not None:
            return
        if key==pygame.K_KP_ENTER:
            key=pygame.K_RETURN
        self.mouse_selecting = False
        if self.mode=="title":
            if key==pygame.K_RETURN and self.opening.accepted is None:
                self.opening.accepted = pygame.time.get_ticks()
                self.play_cue("menu")
        elif self.mode in ("intro","ending","complete","death"):
            if self.mode=="death" or key in (pygame.K_ESCAPE,pygame.K_RETURN,pygame.K_SPACE):
                self.advance(key==pygame.K_ESCAPE)
        elif self.mode in ("menu","pause","restart","saves","overwrite","delete"):
            if key in (pygame.K_UP, pygame.K_w, pygame.K_DOWN, pygame.K_s):
                step = -1 if key in (pygame.K_UP,pygame.K_w) else 1
                self.selection = (self.selection+step)%len(self.options())
                self.play_cue("menu")
            elif key==pygame.K_RETURN:
                self.choose()
            elif key==pygame.K_ESCAPE:
                if self.mode=="pause":
                    self.page("play")
                elif self.mode=="restart":
                    self.page("pause")
                elif self.mode=="delete":
                    self.page("saves")
                elif self.mode!="menu":
                    self.show_menu()
        elif self.mode=="map":
            if key in (pygame.K_LEFT,pygame.K_a,pygame.K_RIGHT,pygame.K_d):
                step=-1 if key in (pygame.K_LEFT,pygame.K_a) else 1
                self.selection=(self.selection+step)%5
                self.play_cue("node",self.selection)
            elif key==pygame.K_RETURN and self.selection<=self.progress["completed"]:
                self.start(self.selection)
            elif key==pygame.K_ESCAPE:
                self.page("saves")
        elif self.mode=="settings":
            if key in (pygame.K_LEFT,pygame.K_a):
                self.volume=max(0,round(self.volume-.1,1))
            elif key in (pygame.K_RIGHT,pygame.K_d):
                self.volume=min(1,round(self.volume+.1,1))
            if self.music:
                self.music.set_volume(self.volume*.8)
                self.bells.set_volume(self.volume*.8)
                self.ambience.set_volume(self.volume*.5)
            if key in (pygame.K_ESCAPE,pygame.K_RETURN):
                if self.return_mode=="menu":
                    self.show_menu()
                else:
                    self.page("pause")
        elif self.mode=="play" and key==pygame.K_ESCAPE:
            self.page("pause")

    def pointer(self,pos,click):
        if self.mode in ("intro","ending","death","complete","title"):
            if click:
                self.handle(pygame.K_RETURN)
        elif self.mode=="map":
            for i in range(5):
                if card(i).inflate(0,16).collidepoint(pos):
                    if i!=self.selection:
                        self.play_cue("node",i)
                    self.selection=i
                    if click:
                        self.handle(pygame.K_RETURN)
                    break
        elif self.mode in ("menu","pause","restart","saves","delete","overwrite"):
            home = self.mode=="menu"
            if home and click and self.peek.click(pos,pygame.time.get_ticks()):
                return
            if not self.mouse_selecting:
                self.keyboard_selection=self.selection
                self.mouse_selecting=True
            for i in range(len(self.options())):
                if choice_box(i, not home).collidepoint(pos):
                    self.selection=i
                    if click:
                        self.handle(pygame.K_RETURN)
                    return
            self.selection=self.keyboard_selection

    def draw_panel(self):
        s=self.screen
        regular,large,small=self.fonts
        if self.mode in ("pause","restart"):
            self.room.draw(s,self.fonts,hud=False)
        else:
            s.blit(scene(5),(0,0))
        s.blit(shade(180),(0,0))
        if self.mode=="settings":
            text(s,large,"Settings",(480,106),GOLD)
            text(s,regular,f"Volume    {round(self.volume*100)}%    /    Left and Right to adjust",(480,203))
            text(s,regular,"A/D   Move       Space   Jump       E   Burst       F   Interact",(480,293))
            text(s,regular,"H   Hide        P   Possess / release        S / Down   Duck",(480,342))
            text(s,small,"Enter or Esc to return",(480,448),GOLD)
            return
        heading={"pause":"Paused","restart":"Restart this level?","saves":"Continue","delete":"Delete this journey?",
                 "overwrite":"Start over?"}[self.mode]
        text(s,large,heading,(480,90),GOLD)
        if self.mode=="saves":
            detail="No saved journey yet."
            if self.progress:
                p=self.progress
                detail=f"{LEVELS[p['current']][0]}    /    {p['hearts']} hearts    /    {p['completed']} of 5 worlds restored"
        elif self.mode=="restart":
            detail="Clear this level's progress and checkpoint. Keep your hearts and other worlds."
        elif self.mode=="pause":
            detail="Saves retain your discoveries. Resume at the last lit lantern or the level entrance."
            if pygame.time.get_ticks()-self.saved_at<2100:
                detail="Journey saved."
        else:
            detail="This will erase your current save, including hearts, checkpoints and level unlocks."
        text(s,regular,detail,(480,158))
        for i,option in enumerate(self.options()):
            box=choice_box(i,True)
            active=i==self.selection
            panel(s,box,GOLD if active else "#544969","#402944" if active else "#131126")
            text(s,regular,option,box.center,GOLD if active else PALE)
        text(s,small,"Up and Down to choose     /     Enter to select     /     Esc to go back",(480,490),PALE)


    def show_menu(self):
        self.keyboard_selection = 0
        self.mode = "menu"
        self.selection = 0
        self.mouse_selecting = False
        self.peek.enter(pygame.time.get_ticks())

    def draw_menu(self):
        now = pygame.time.get_ticks()
        if self.mode == "title":
            accepted = self.opening.accepted
            if accepted is None or now-accepted < self.opening.FADE_AT:
                canvas = pygame.Surface(PIXEL_SIZE)
                self.opening.draw(canvas, now)
                pygame.transform.scale(canvas, (WIDTH, HEIGHT), self.screen)
                return
            if now-accepted >= self.opening.END:
                self.show_menu()
        canvas = self.sky.copy()
        for i in range(16):
            x = 19+(79*i)%137
            y = 20+(i*37)%125
            radius = 1 if math.sin(self.frame/25+i) > .65 else 0
            sparkle(canvas, x, y, radius, "#fff0bd" if radius else "#7b8fbc")
        pixel_text(canvas, "SOUL LIGHT", 29, "#73465d", 2)
        pixel_text(canvas, "SOUL LIGHT", 27, "#ffe3a2", 2)
        pixel_text(canvas, "THE LAST EMBER", 48, "#b7cdee")
        for x in (MENU_X-49, MENU_X+49):
            sparkle(canvas, x, 51, 2, "#ffc676")
        for index, label in enumerate(MENU):
            rect = choice_box(index)
            box = pygame.Rect(rect.x//3, rect.y//3, rect.w//3, rect.h//3)
            active = index == self.selection
            border = "#ffcf7a" if active else "#525479"
            pygame.draw.rect(canvas, border, box, border_radius=3)
            pygame.draw.rect(canvas, "#473049" if active else "#15162f",
                             box.inflate(-2, -2), border_radius=2)
            if active:
                sparkle(canvas, box.left+9, box.centery, 2, "#ffdc94")
                sparkle(canvas, box.right-10, box.centery, 2, "#ffdc94")
            pixel_text(canvas, label, box.y+4, "#ffe4a6" if active else "#d2dafa")
        if self.mode == "title":
            self.opening.draw(canvas, now)
        if self.exit_started is not None:
            fade = max(0, (now-self.exit_started-550)/(FAREWELL_MS-550))
            shade = pygame.Surface(PIXEL_SIZE)
            shade.set_alpha(round(255*min(1, fade)))
            canvas.blit(shade, (0, 0))
        pygame.transform.scale(canvas, (WIDTH, HEIGHT), self.screen)
        if self.mode == "menu":
            self.peek.draw(self.screen, now, self.selection == len(MENU)-1, self.exit_started)

    def draw_loading(self, elapsed):
        regular, large, small = self.fonts
        progress = min(1, max(0, elapsed / TRANSITION_MS))
        tint = pygame.Color(self.room.color)[:3]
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
        draw_lumi(self.screen, (center[0], center[1]+4*math.sin(progress*math.tau)), self.frame)
        text(self.screen, small, f"WORLD {self.room.number+1} / {len(LEVELS)}", (480, 242), GOLD)
        text(self.screen, large, self.room.name, (480, 300), PALE)
        text(self.screen, regular, self.room.subtitle, (480, 354), MUTED)
        pygame.draw.line(self.screen, (81, 80, 71), (352, 418), (608, 418), 2)
        tip = 352 + round(256*progress)
        pygame.draw.line(self.screen, GOLD, (352, 418), (tip, 418), 2)
        pygame.draw.circle(self.screen, GOLD, (tip, 418), 4)
        text(self.screen, small, "Soul Light : made by Group 4: Pabalan, Bue, Delos Reyes, and De Marquez",
             (WIDTH//2, 490), MUTED)

    def draw(self):
        s=self.screen
        ms=pygame.time.get_ticks()-self.since
        if self.mode in ("title","menu"):
            self.draw_menu()
        elif self.mode=="map":
            p=self.progress
            draw_map(s,self.fonts,self.selection,p["completed"],p["current"],p["hearts"],self.frame)
        elif self.mode in ("intro","ending"):
            story(s,self.fonts,self.mode=="ending",self.selection,ms)
        elif self.mode=="death":
            death(s,self.fonts,ms)
        elif self.mode=="loading":
            self.draw_loading(ms)
        elif self.mode=="portal":
            self.room.draw(s,self.fonts,min(1,ms/PORTAL_MS))
        elif self.mode in ("play","complete"):
            self.room.draw(s,self.fonts,.95 if self.mode=="complete" else None)
            if self.mode=="complete":
                s.blit(shade(162),(0,0))
                text(s,self.fonts[1],"Light restored",(480,210),GOLD)
                text(s,self.fonts[0],"Click or press Enter to return to the lantern road",(480,322))
        else:
            self.draw_panel()
        if self.save_error:
            panel(s,(180,4,600,40),"#ff7187")
            text(s,self.fonts[0],"Save update failed. Check your local storage.",(480,24))

    def tick(self, direction, pressed):
        self.frame += 1
        ms = pygame.time.get_ticks()-self.since
        if self.mode=="loading" and ms>=TRANSITION_MS:
            self.finish_loading()
        elif self.mode=="portal" and ms>=PORTAL_MS:
            self.page("ending" if self.room.number==4 else "complete")
        elif self.mode=="play":
            outcome=self.room.update(direction,pressed)
            for event in self.room.events:
                self.play_cue(event)
            self.room.events.clear()
            if outcome=="save":
                self.checkpoint()
            elif outcome=="dead":
                self.progress=None
                self.save()
                self.page("death")
            elif outcome=="done":
                n=self.room.number
                p=self.progress
                p["completed"]=max(p["completed"],n+1)
                p["current"]=min(4,n+1)
                p["hearts"]=self.room.hearts
                p["rooms"].pop(str(n),None)
                self.save()
                self.page("portal")

    def run(self):
        while True:
            pressed=set()
            for event in pygame.event.get():
                if event.type==pygame.QUIT:
                    if self.mode in ("play","pause","restart"):
                        self.checkpoint()
                    pygame.quit()
                    return
                if self.exit_started is not None:
                    continue
                if event.type==pygame.KEYDOWN:
                    pressed.add(event.key)
                    self.handle(event.key)
                if event.type==pygame.WINDOWLEAVE and self.mouse_selecting:
                    self.selection=self.keyboard_selection
                    self.mouse_selecting=False
                click=event.type==pygame.MOUSEBUTTONDOWN and event.button==1
                if event.type==pygame.MOUSEMOTION or click:
                    self.pointer(event.pos,click)
            if self.exit_started is not None and pygame.time.get_ticks()-self.exit_started>=FAREWELL_MS:
                pygame.quit()
                return
            keys=pygame.key.get_pressed()
            if keys[pygame.K_s] or keys[pygame.K_DOWN]:
                pressed.add(pygame.K_DOWN)
            direction=int(keys[pygame.K_d] or keys[pygame.K_RIGHT])-int(keys[pygame.K_a] or keys[pygame.K_LEFT])
            self.tick(direction, pressed)
            self.music_for_mode()
            self.draw()
            pygame.display.flip()
            self.clock.tick(60)


if __name__=="__main__":
    game=Game()
    if "--smoke-test" in sys.argv:
        game.draw_menu()
        game.handle(pygame.K_RETURN)
        game.opening.accepted-=560
        game.draw_menu()
        game.show_menu()
        game.peek.started-=2400
        game.draw_menu()
        game.progress=campaign(5)
        for mode in ("intro","saves","map","ending","death"):
            game.page(mode)
            game.draw()
        for world in range(len(LEVELS)):
            game.start(world)
            game.draw()
            game.finish_loading()
            game.music_for_mode()
            game.draw()
        pygame.quit()
    else:
        game.run()
