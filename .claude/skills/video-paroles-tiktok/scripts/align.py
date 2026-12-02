#!/usr/bin/env python3
"""Aligne un refrain sur LRCLIB : python3 align.py <spotify_id> <refrain.txt> <sortie.json>"""
import sys, json, re, subprocess, unicodedata, urllib.parse
tid, lyr, out = sys.argv[1:4]
def get(u): return subprocess.run(['curl', '-sSfL', '-m', '25', u], capture_output=True, check=True).stdout.decode()
h = get(f'https://open.spotify.com/embed/track/{tid}')
e = json.loads(re.search(r'<script id="__NEXT_DATA__" type="application/json">(.*?)</script>', h, re.S).group(1))['props']['pageProps']['state']['data']['entity']
title = re.sub(r'\s*[(\[](feat|ft|from)\.?[^)\]]*[)\]]', '', e['name'], flags=re.I).strip(); artists = [a['name'] for a in e['artists']]; dur = e.get('duration', 0) / 1000
lines = [l.strip() for l in open(lyr, encoding='utf-8') if l.strip()]
def norm(s): s = unicodedata.normalize('NFD', s.lower()); s = ''.join(c for c in s if unicodedata.category(c) != 'Mn'); s = re.sub(r'\([^)]*\)', ' ', s); return re.sub(r'[^a-z0-9 ]+', ' ', s).split()
def sim(a, b):
    A, B = norm(a), norm(b)
    if not A or not B: return 0
    bag = {}; [bag.__setitem__(w, bag.get(w, 0) + 1) for w in B]; c = 0
    for w in A:
        if bag.get(w): c += 1; bag[w] -= 1
    return 2 * c / (len(A) + len(B))
res = json.loads(get('https://lrclib.net/api/search?q=' + urllib.parse.quote(f'{artists[0]} {title}')))
res = [r for r in res if r.get('syncedLyrics') and (not dur or not r.get('duration') or abs(r['duration'] - dur) <= 4)]
best = None
for r in res:
    L = [(int(m[0]) * 60 + float(m[1]), m[2].strip()) for m in re.findall(r'^\[(\d+):(\d+(?:\.\d+)?)\]\s*(.*)$', r['syncedLyrics'], re.M)]
    L = [x for x in L if x[1]]
    for s in range(len(L)):
        if sim(L[s][1], lines[0]) < 0.6: continue
        p, sc, tt = s, 0, []
        for ln in lines:
            cand = [(sim(L[j][1], ln), j) for j in range(p, min(len(L), p + 3))]
            v, j = max(cand) if cand else (0, -1)
            if v < 0.4: tt.append(None); continue
            tt.append(L[j][0]); sc += v; p = j + 1
        if not best or sc > best[0]: best = (sc, tt, L[p][0] if p < len(L) else None, r['id'])
if not best: sys.exit('refrain non trouvé sur LRCLIB')
sc, tt, nxt, rid = best
for i in range(len(tt)):
    if tt[i] is None: tt[i] = (tt[i-1] + 2.0) if i else tt[i+1] - 2.0
end = min(nxt, tt[-1] + 5) if nxt and nxt > tt[-1] else tt[-1] + 3
json.dump({'title': title, 'artists': artists, 'duration': dur, 'lines': lines, 'starts': tt, 'end': end, 'lrclib': rid}, open(out, 'w'), ensure_ascii=False, indent=1)
print(title, artists, 'LRCLIB', rid, 'score', round(sc, 2), [round(x, 2) for x in tt], 'fin', round(end, 2))
