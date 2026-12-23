# raid_wowhead_raw.txt (Wowhead 칸별 표 원본) → raid_wowhead.txt 의 S 줄 다시 쓰기
#  G(한 벌) · F(진영) 줄과 머리말은 그대로 · 원본이 없는 전문화는 예전 S 줄 유지
#  등급 글 해석: wowhead_labels.py (Pre-Raid BiS · Alternative BiS · Near BiS · Option 등 예전에 버려지던 줄까지)
import os, re, sys, collections
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
from wowhead_labels import parse, MOBWORD
DATES = {}  # 공략 고친 날 (dateModified) · 원본 @ 줄 2번째 칸이 있으면 그것
SLOTS = {'head', 'neck', 'shoulders', 'back', 'chest', 'wrists', 'hands', 'waist', 'legs', 'feet', 'rings', 'trinkets', '2h weapons', '1h weapons',
         '1h slow weapons', '1h dagger weapons', 'weapons', 'offhands', 'off hands', 'shield', 'ranged', 'ranged weapon', 'wands', 'idols', 'libram',
         'librams', 'relics'}
new = collections.OrderedDict(); cur = None
for l in open(os.path.join(here, 'raid_wowhead_raw.txt'), encoding='utf-8'):
    l = l.rstrip('\n')
    if not l or l.startswith('#'): continue
    if l.startswith('@'):
        p = l[1:].split('\t'); cur = p[0]; new[cur] = []
        if len(p) > 1 and re.match(r'\d{4}-\d\d-\d\d$', p[1]): DATES[cur] = p[1]
        continue
    p = l.split('\t')
    if p[0] == 'S' and cur:
        new[cur].append((p[1], int(p[2]), [r.rsplit('=', 1) for r in p[3].split('¦')]))
path = os.path.join(here, 'raid_wowhead.txt')
old = open(path, encoding='utf-8').read().split('\n')
head, specs, cur = [], collections.OrderedDict(), None
for l in old:
    if l.startswith('@'):
        cur = l[1:].split('|')[0]; specs[cur] = {'at': l, 'G': [], 'S': []}; continue
    if cur is None: head.append(l); continue
    if l.startswith('G|'): specs[cur]['G'].append(l)
    elif l.startswith('S|'): specs[cur]['S'].append(l)
stat = collections.Counter()
out = list(head)
for key, sp in specs.items():
    p = sp['at'][1:].split('|')
    out.append('@%s|%s|%s' % (key, DATES.get(key, p[1]), p[2]))
    out.extend(sp['G'])
    tables = new.get(key) or []
    if not tables:
        out.extend(sp['S']); stat['예전 유지'] += 1; continue
    lines = collections.OrderedDict()
    for slot, n, rows in tables:
        if slot.lower() not in SLOTS: continue
        z = False
        if n == 2 and slot == 'Trinkets':
            labs = [a for a, _ in rows]
            if sum(1 for a in labs if MOBWORD.search(a)) * 2 < len(labs): continue
            z = True
        elif n != 1:
            continue
        toks = []
        for lab, ids in rows:
            r = parse(lab, z)
            if not r: stat['버림'] += 1; continue
            g, note = r
            note = note.replace(',', ';').replace(':', ' -').replace('|', '/')
            tok = g + ('~' + note if note else '') + ':' + ids
            if z and not any(t.startswith('Z') for t in toks): tok = 'Z' + tok
            toks.append(tok); stat['줄'] += 1
        if toks: lines.setdefault(slot, []).extend(toks)
    for slot, toks in lines.items():
        out.append('S|%s|%s' % (slot, ','.join(toks)))
open(path, 'w', encoding='utf-8').write('\n'.join(out).rstrip('\n') + '\n')
print(dict(stat))
