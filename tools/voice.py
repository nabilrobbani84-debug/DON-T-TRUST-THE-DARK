"""Speaks every line with a local TTS model (Kokoro, Apache-2.0) and packs them into one sprite. usage: voice.py <model dir> <out dir>"""
import sys, json, subprocess, numpy as np, os
from kokoro_onnx import Kokoro
M, OUT = sys.argv[1:3]; K = Kokoro(f'{M}/kokoro.onnx', f'{M}/voices.bin'); SR = 24000
VO = dict(adam=('am_michael', .96), maya=('af_sarah', .97), elias=('am_onyx', .97), sarah=('af_kore', 1.0))
ID = dict(adam='Adam Reed. Still here.', maya='Maya Cross. I am right here.', elias='Elias Morgan. Present.', sarah='Sarah Vale. I hear you.')
L = dict(here="I'm over here.", follow='On me. Stay close.', help="Help me! I'm over here!", wait="Wait. Don't move.", found='Come back. I found something.', door="Don't open that door.", behind='Behind you!', clear="It's clear. For now.", run='Run! Go, go!', hear='Did you hear that?', hurt="I'm down. I can't get up.", up="I'm okay. Keep moving.", notme="That wasn't me.", fuse='Got a fuse.', power="Power's back. Get to the train!", dark='The lights. Stay together.', where='Where are you?', never='I never left your side.', five="There's one too many of us.", fake="That one! It isn't one of us!", hurry='The train is waiting. Hurry.', cold="It's so quiet in here.")
PA = dict(intro=('bf_emma', "This is Site Nine, calling anyone. Our recordings have started to answer us. Four of us went in. Please. Count who comes out.", .92), count=('bf_emma', 'Attention. Four visitors have entered.', .9), power=('bf_emma', 'Mains power restored. Lockdown is now in effect. If you hear your name, do not answer.', .92), depart=('bf_emma', 'The train is ready to depart. Please count your party before boarding.', .92), five=('bf_emma', 'Five visitors aboard. Please recount.', .85), log1=('bm_george', 'Session forty one. We asked Orpheus to listen. Tonight it asked us to stop talking.', .88), log2=('bm_george', 'The echo comes back before I speak. I want that written down.', .88), log3=('af_nicole', 'It does not copy the voice. It copies who we were expecting.', .85), w1=('af_nicole', 'come closer', .7), w2=('af_nicole', 'turn around', .7), w3=('af_nicole', 'you came alone', .7), w4=('af_nicole', 'who is behind you', .7))
def say(v, t, sp):
    s, r = K.create(t, voice=v, speed=sp); assert r == SR; s = np.asarray(s, np.float32); i = np.flatnonzero(np.abs(s) > .012); s = s[max(0, i[0]-600):i[-1]+2400]; s = np.tanh(s/np.abs(s).max()*1.6)*.75; f = 400; s[:f] *= np.linspace(0, 1, f); s[-1200:] *= np.linspace(1, 0, 1200); return s
out, idx, at = [], {}, 0
def add(k, s): global at; idx[k] = [round(at/SR, 4), round(len(s)/SR, 4)]; out.append(s); out.append(np.zeros(int(.12*SR), np.float32)); at += len(s)+int(.12*SR)
for c, (v, sp) in VO.items():
    add(f'{c}.id', say(v, ID[c], sp))
    for k, t in L.items(): add(f'{c}.{k}', say(v, t, sp*(1.12 if k in ('help', 'behind', 'run', 'fake', 'power') else 1)))
for k, (v, t, sp) in PA.items(): add(f'pa.{k}', say(v, t, sp))
a = np.concatenate(out); os.makedirs(f'{OUT}/snd', exist_ok=True); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '56k', f'{OUT}/snd/voice.mp3'], input=a.astype(np.float32).tobytes(), check=True)
json.dump(dict(idx=idx, lines=L, ids=ID, pa={k: v[1] for k, v in PA.items()}), open(f'{OUT}/snd/voice.json', 'w')); print(len(idx), 'lines', round(at/SR), 's')
