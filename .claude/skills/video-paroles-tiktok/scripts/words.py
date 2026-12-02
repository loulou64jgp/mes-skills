#!/usr/bin/env python3
"""Minutage mot par mot pour les vidéos « paroles ».
Entrée (JSON) : {"lines": [...], "starts": [début de chaque ligne, en s dans le morceau], "end": fin du dernier vers,
                 "recording": "enregistrement.mp4" (optionnel), "recOffset": instant de l'enregistrement = 0 s du morceau}
- Sans enregistrement : mots répartis dans chaque ligne selon leurs syllabes.
- Avec enregistrement (Spotify, son capté) : chaque mot est recalé sur l'attaque de voix la plus proche (± 0,14 s).
Sortie : {"words": [{"w", "line", "t"}], "lineStarts", "end"}
Usage : python3 words.py entree.json sortie.json"""
import sys, json, math, re, subprocess, array
cfg = json.load(open(sys.argv[1])); out = sys.argv[2]
lines, starts, end = cfg['lines'], cfg['starts'], cfg['end']
flux, off = None, cfg.get('recOffset', 0.0)
if cfg.get('recording'):
    SR = 22050
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', cfg['recording'], '-map', '0:a', '-ac', '1', '-ar', str(SR),
                          '-af', 'highpass=f=250,lowpass=f=3500', '-f', 's16le', '-'], capture_output=True, check=True).stdout
    a = array.array('h'); a.frombytes(raw); hop = SR // 100
    env = [math.sqrt(sum(x * x for x in a[i:i + hop]) / hop) for i in range(0, len(a) - hop, hop)]
    flux = [0.0] + [max(0.0, math.log(env[i] + 1) - math.log(env[i - 1] + 1)) for i in range(1, len(env))]
def onset_near(t, win=0.14):
    if not flux: return t
    c = int((t + off) * 100); lo, hi = max(1, c - int(win * 100)), min(len(flux) - 1, c + int(win * 100))
    if lo >= hi: return t
    k = max(range(lo, hi), key=lambda i: flux[i]); return (k / 100 - off) if flux[k] > 0.25 else t
def syl(w):
    w = re.sub(r"[^a-zà-ÿ]", "", w.lower()); n = len(re.findall(r"[aeiouyàâéèêëîïôûù]+", w))
    if w.endswith('e') and n > 1 and not w.endswith('le'): n -= 1
    return max(1, n)
words = []
for li, (ln, t0) in enumerate(zip(lines, starts)):
    t1 = starts[li + 1] if li + 1 < len(starts) else end
    ws = ln.split(); sy = [syl(w) for w in ws]; tot = sum(sy); span = (t1 - t0) * 0.78; acc = 0
    for wi, w in enumerate(ws):
        est = t0 + span * acc / tot; acc += sy[wi]
        t = t0 if wi == 0 else onset_near(est)
        if words and t <= words[-1]['t'] + 0.06: t = words[-1]['t'] + 0.08
        words.append({'w': w, 'line': li, 't': round(t, 3)})
json.dump({'words': words, 'lineStarts': starts, 'end': end}, open(out, 'w'), indent=1)
print(f"{len(words)} mots minutés" + (" (recalés sur l'enregistrement)" if flux else " (répartis par syllabes)"))
