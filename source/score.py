"""Render the extra soundtrack once with Python 3.12. No runtime DSP needed."""
import audioop
from array import array
import math
import random

from audio import ASSETS, RATE, _write_wav, _mix_key, Voice, BELL, WORLDS, CHORDS, PROGRESSIONS

TAU = math.tau
sin = math.sin


def phrase(world):
    # A separate lead, rhythm and register for each crossing.
    patterns = (
        (3, 4, -1, 2, 3, -1, 1, -1),
        (4, -1, -1, 3, -1, 2, 3, -1),
        (2, 3, 4, 2, -1, 1, 3, 4),
        (4, 2, 3, 4, 3, 2, -1, 3),
        (0, -1, 1, 0, -1, 1, 2, -1),
    )
    root = WORLDS[world]
    timbre = (
        Voice(57, ((2,.14),(3,.07)), .11, 1.8, .21, .8),
        BELL,
        Voice(55, ((2,.41),(3,.22),(5,.12)), .004, 4.1, .18, .86),
        Voice(60, ((2,.06),(3,.19)), .09, 1.3, .32, .72),
        Voice(52, ((2,.4),(3,.31),(4,.16)), .04, 1.4, .46, .94),
    )[world]
    loop = bytearray(2*round(32*root.beat*RATE))
    tones = {}
    for bar, idx in enumerate(PROGRESSIONS[world]):
        for i, note in enumerate(patterns[world]):
            if note<0:
                continue
            pitch = root.root+CHORDS[idx][note]+(12 if world!=4 else 0)
            if pitch not in tones:
                buf = array('f',[0])*(2*RATE)
                _mix_key(buf,0,pitch,.065,2,timbre)
                tones[pitch] = array("h",(round(x*32767) for x in buf)).tobytes()
            data = tones[pitch]
            start = 2*round((4*bar+i/2)*root.beat*RATE)
            count = min(len(data),len(loop)-start)
            loop[start:start+count] = audioop.add(loop[start:start+count],data[:count],2)
            if count<len(data):
                loop[:len(data)-count]=audioop.add(loop[:len(data)-count],data[count:],2)
    return loop


def hurt():
    # A quick breathy, high voiced "ah" with a falling pitch and closing vowel.
    rng=random.Random(3)
    phase=0
    for i in range(round(.38*RATE)):
        t=i/RATE
        u=t/.38
        pitch=325+95*sin(min(1,u*3)*math.pi)-124*u+4*sin(113*t)
        phase+=TAU*pitch/RATE
        env=min(1,t/.018)*(1-u)**1.6
        vowel=0
        for h in range(1,13):
            freq=h*pitch
            strength=sum(amp*math.exp(-((freq-f)/w)**2) for f,w,amp in
                         [(890-330*u,230,.76),(1480,270,.31),(2950,360,.14)])
            vowel+=(.26/h+strength)*sin(phase*h)
        yield env*(.29*vowel+.035*rng.uniform(-1,1))


def nightmare():
    rng=random.Random(160)
    hiss=0
    for i in range(9*RATE):
        t=i/RATE
        hiss=.91*hiss+.09*rng.uniform(-1,1)
        pulse=t%.96
        breath=sin(math.pi*min(1,t/4))**2
        drone=sin(TAU*48*t)+.7*sin(TAU*49.5*t)+.35*sin(TAU*73*t)
        beat=sin(374*pulse)*(math.exp(-22*pulse)+.65*math.exp(-22*abs(pulse-.21)))
        scrape=sin(TAU*(690*t-39*t*t)+3*sin(33*t))
        yield min(1,t/.025,(9-t)/.5)*(.082*drone+.19*beat+breath*(.042*scrape+.28*hiss)+.045*hiss)


def victory():
    buf=array("f",[0])*(4*RATE)
    for t,notes in [(0,[57,69]),(.19,[64]),(.38,[73]),(.56,[76]),(.86,[57,64,69,73,81]),(1.5,[88])]:
        for n in notes:
            _mix_key(buf,t,n,.079,4-t,BELL)
    return buf


if __name__=="__main__":
    for name,track in (("ache",hurt()),("nightmare",nightmare()),("triumph",victory())):
        _write_wav(str(ASSETS/(name+".wav")),track)
    for i in range(5):
        _write_wav(str(ASSETS/f"theme{i}.wav"),phrase(i))
