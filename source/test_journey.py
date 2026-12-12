"""Headless campaign checks. Run with the same interpreter as main.py."""
import os
import tempfile
import unittest
from unittest.mock import patch


os.environ["SDL_VIDEODRIVER"]="dummy"
os.environ["SDL_AUDIODRIVER"]="invalid"

import pygame as pg
import main
from journey import DEATH_MS, EYE_RADIUS, GROUND, STEP_WIDTH, WIDTH, Room, card


def traverse(room, game=None):
    """Play with actual inputs, aiming for each landing before walking on."""
    target = None
    for _ in range(9000):
        x = room.x
        keys = set()
        move = 1
        if target is not None:
            if room.grounded:
                target = None
            elif x>=target:
                move = 0
        for a,k in room.sections:
            d = a-x
            if abs(d)>520:
                continue
            if k in ("lamp","soul") and abs(d)<45:
                keys.add(pg.K_f)
            if k in ("orb","fade") and 30<d<50:
                keys.add(pg.K_e)
            if k=="dart" and -320<d<325:
                keys.add(pg.K_DOWN)
            if k=="ferry" and -390<d<21:
                move=0
            if k=="tower" and -55<d<300 and room.grounded:
                step=(GROUND-room.y)//62
                if step==3:
                    keys.add(pg.K_f)
                elif 0<=step<3 and d<=(295,235,100)[step]:
                    keys.add(pg.K_SPACE)
                    target=a-270+135*step
            if k=="body" and ((not room.host and 84<d<102) or
                              (room.host==a and d < -50)):
                keys.add(pg.K_p)
            if k=="trick" and 34<d<55:
                if a not in room.tricked:
                    keys.add(pg.K_SPACE)
                    move=0
                elif room.timer[a]>room.frame:
                    move=0
            if not room.grounded:
                continue
            if k in ("thorns","spikes") and 75<d<86:
                keys.add(pg.K_SPACE)
            if k=="trick" and 6<d<15:
                keys.add(pg.K_SPACE)
            if k in ("stairs","steps","wind"):
                gap=room.gap(k)
                for i in range(3):
                    edge=a+i*(gap+STEP_WIDTH)
                    if 3<=edge-x<=9:
                        keys.add(pg.K_SPACE)
                        target=edge+gap+32
        if room.exit-x<50:
            keys.add(pg.K_f)
        if room.awake and room.grounded and not room.host and (
                room.capture>room.limit-65 or room.hidden and room.capture):
            keys.intersection_update({pg.K_DOWN})
            if not room.hidden:
                keys.add(pg.K_h)
            move=0
        if game:
            game.tick(move,keys)
            outcome="done" if game.mode=="portal" else None
        else:
            outcome=room.update(move, keys)
        if room.stun or outcome=="dead":
            raise AssertionError((room.number,room.frame,x,room.message))
        if outcome=="done":
            return
    raise AssertionError(("Stuck",room.number,room.x,room.y,room.instructions()))


class CampaignTests(unittest.TestCase):
    def test_draw_while_ducking_past_projectiles(self):
        pg.init()
        screen=pg.display.set_mode((960,540))
        fonts=[pg.font.Font(None,size) for size in (27,74,21)]
        room=Room(0)
        room.lit.update(room.lamps)
        room.rescued.update(room.souls)
        room.x=next(x for x,k in room.sections if k=="dart")-245
        room.frame=178
        for i in range(244):
            room.update(1,{pg.K_DOWN})
            if i%8==0:
                room.draw(screen,fonts)
            self.assertTrue(room.duck)
        self.assertEqual(room.hearts,3)
        pg.quit()

    def test_keeper_and_two_way_seals(self):
        for n in (2,3,4):
            room=Room(n)
            room.lit.update(room.lamps)
            room.rescued.update(room.souls)
            for gate in room.keepers:
                room.capture=0
                room.x=gate-22
                for _ in range(5):
                    room.update(1,set())
                self.assertEqual(room.x,gate-18)
                room.x=gate-95
                room.update(0,{pg.K_p})
                self.assertEqual(room.host,gate)
                room.update(0,{pg.K_DOWN})
                self.assertTrue(room.duck)
                for _ in range(48):
                    room.update(1,set())
                room.update(0,{pg.K_p})
                self.assertIsNone(room.host)
                left=room.x
                self.assertGreater(left,gate)
                for _ in range(18):
                    room.update(-1,set())
                self.assertEqual(room.x,gate+18)
                self.assertEqual(room.keepers[gate][0],left)
                self.assertEqual(Room(n,state=room.snapshot()).keepers[gate][0],left)
                room.update(0,{pg.K_p})
                self.assertEqual(room.host,gate)
                for _ in range(32):
                    room.update(-1,set())
                self.assertLess(room.x,gate)
                room.update(0,{pg.K_p})

    def test_restart_retains_other_worlds(self):
        with tempfile.TemporaryDirectory() as folder, patch.dict(os.environ,LOCALAPPDATA=folder):
            g=main.Game()
            g.progress=main.campaign(3)
            g.progress["rooms"]["0"]=Room(0).snapshot()
            g.start(2)
            g.finish_loading()
            g.room.hearts=2
            g.room.lit.add(g.room.lamps[0])
            g.room.checkpoint=g.room.lamps[0]
            g.checkpoint()
            g.handle(pg.K_ESCAPE)
            g.pointer(main.choice_box(2,True).center,True)
            self.assertEqual(g.mode,"restart")
            g.pointer(main.choice_box(1,True).center,True)
            self.assertEqual(g.room.number,2)
            self.assertEqual(g.room.hearts,2)
            self.assertFalse(g.room.lit)
            self.assertEqual(g.room.x,80)
            saved=main.load_progress()
            self.assertEqual(saved["completed"],3)
            self.assertEqual(set(saved["rooms"]),{"0"})
            pg.quit()

    def test_watcher_stationary_and_hidden(self):
        room = Room(1)
        room.x = room.watchers[0]
        for _ in range(60):
            room.update(0,set())
        self.assertTrue(room.awake)
        self.assertEqual(room.capture,60)
        room.update(0,{pg.K_h})
        for _ in range(room.limit):
            room.update(0,set())
        self.assertEqual(room.capture,0)
        self.assertEqual(room.hearts,3)
        room.update(0,{pg.K_h})
        for _ in range(room.limit-1):
            room.update(0,set())
        self.assertEqual(room.hearts,2)

    def test_watcher_screen_edges(self):
        room = Room(1)
        eye = room.watchers[0]
        room.camera = eye-WIDTH-EYE_RADIUS
        self.assertFalse(room.awake)
        room.camera += 1
        self.assertTrue(room.awake)
        room.x = eye+320+EYE_RADIUS-1
        room.update(0,set())
        self.assertTrue(room.awake)
        room.capture = room.limit-1
        room.update(1,set())
        self.assertFalse(room.awake)
        self.assertEqual(room.capture,0)
        for _ in range(room.limit+1):
            room.update(0,set())
        self.assertEqual(room.hearts,3)
        room.update(-1,set())
        self.assertEqual(room.capture,1)
        state=room.snapshot()
        self.assertNotIn("awake",state)
        state["awake"]=True
        self.assertFalse(Room(1,state=state).awake)

    def test_hurt_recordings(self):
        game=main.Game()
        played=[]
        class Clip:
            def __init__(self,name):
                self.name=name
            def set_volume(self,volume):
                pass
            def play(self):
                played.append(self.name)
        names={"hurt1","hurt2","hurt3"}
        game.beds={name:Clip(name) for name in names}
        for _ in range(15):
            game.play_cue("return")
        for i in range(0,15,3):
            self.assertEqual(set(played[i:i+3]),names)
        self.assertTrue(all(a!=b for a,b in zip(played,played[1:])))
        pg.quit()

    def test_raft_from_different_arrival_times(self):
        for frame in (0,55,140,220,305):
            room=Room(0)
            room.lit.update(room.lamps)
            room.rescued.update(room.souls)
            dock=next(a for a,k in room.sections if k=="ferry")
            room.frame=frame
            room.x=dock-20
            for _ in range(540):
                room.update(0,set())
            self.assertGreaterEqual(room.x,dock+390)
            self.assertEqual(room.hearts,3)

    def test_duck_hitbox(self):
        for keys,hearts in (({pg.K_DOWN},3),(set(),2)):
            room=Room(0)
            room.lit.update(room.lamps)
            room.rescued.update(room.souls)
            dart=next(a for a,k in room.sections if k=="dart")
            room.x=room.dart(dart)
            room.update(0,keys)
            self.assertEqual(room.hearts,hearts)

    def test_story_to_ending(self):
        with tempfile.TemporaryDirectory() as folder, patch.dict(os.environ,LOCALAPPDATA=folder):
            g=main.Game()
            g.begin()
            for _ in range(3):
                g.draw()
                g.advance()
            for n in range(5):
                self.assertEqual(g.mode,"loading")
                self.assertEqual(g.room.number,n)
                g.finish_loading()
                traverse(g.room,g)
                self.assertEqual(g.mode,"portal")
                g.draw()
                g.since-=main.PORTAL_MS
                g.tick(0,set())
                self.assertEqual(main.load_progress()["completed"],n+1)
                if n<4:
                    g.advance()
                    g.handle(pg.K_RETURN)
            self.assertEqual(g.mode,"ending")
            for _ in range(2):
                g.draw()
                g.advance()
            self.assertEqual(g.selection,2)
            g.draw()
            g.pointer((15,20),True)
            self.assertEqual(g.mode,"menu")
            pg.quit()

    def test_trap_and_cloak(self):
        r=Room(0)
        trap=next(a for a,k in r.sections if k=="trick")
        r.x=trap-30
        r.update(0,{pg.K_SPACE})
        self.assertEqual(r.timer[trap]-r.frame,180)
        for _ in range(180):
            r.update(0,set())
        r.update(0,{pg.K_SPACE})
        self.assertLess(r.timer[trap],r.frame)
        r=Room(1)
        r.update(0,{pg.K_h})
        self.assertTrue(r.hidden)
        r.update(1,set())
        self.assertFalse(r.hidden)

    def test_every_route(self):
        for n in range(5):
            for hearts in (1,2,3):
                with self.subTest(world=n+1, hearts=hearts):
                    traverse(Room(n,hearts))

    def test_lives(self):
        room=Room(0)
        for n in (2,1,0):
            room.y=600
            result=room.update(0,set())
            self.assertEqual(room.hearts,n)
            self.assertEqual(result,"save" if n else "dead")
            for _ in range(42):
                room.update(0,set())

    def test_menu_and_progress(self):
        with tempfile.TemporaryDirectory() as folder, patch.dict(os.environ,LOCALAPPDATA=folder):
            g=main.Game()
            g.show_menu()
            g.pointer(main.choice_box(1).center,True)
            self.assertEqual(g.mode,"intro")
            g.handle(pg.K_ESCAPE)
            g.finish_loading()
            g.room.lit.add(g.room.lamps[0])
            g.room.checkpoint=g.room.lamps[0]
            g.room.hearts=2
            g.handle(pg.K_ESCAPE)
            g.pointer(main.choice_box(1,True).center,True)
            g.progress=main.load_progress()
            g.show_menu()
            g.handle(pg.K_RETURN)
            g.handle(pg.K_RETURN)
            self.assertEqual(g.mode,"map")
            g.pointer(card(3).center,True)
            self.assertEqual(g.mode,"map")
            g.pointer(card(0).center,True)
            self.assertEqual(g.room.x,g.room.lamps[0])
            self.assertEqual(g.room.hearts,2)
            g.finish_loading()
            g.room.hearts=1
            g.room.y=620
            g.tick(0,set())
            self.assertEqual(g.mode,"death")
            self.assertIsNone(main.load_progress())
            g.since-=DEATH_MS+1
            g.pointer((0,0),True)
            self.assertEqual(g.mode,"menu")
            g.begin()
            g.show_menu()
            g.handle(pg.K_RETURN)
            for _ in range(2):
                g.handle(pg.K_DOWN)
                g.handle(pg.K_RETURN)
            self.assertIsNone(main.load_progress())
            pg.quit()


if __name__=="__main__":
    unittest.main()
