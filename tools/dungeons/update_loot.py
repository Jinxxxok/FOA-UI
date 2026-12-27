#!/usr/bin/env python3
"""
ForeverLoot.lua 전리품 목록을 새 자료로 덧붙여 고치기 (다시 만들지 않는다 · 손으로 넣은 것 · learn · 순서는 그대로)
 1) 공격대 3곳: raid_loot.py 가 만든 JSON (AllTheThings ∪ conquestcapped)
    · 보스마다 새 아이템은 뒤에 붙이고, AllTheThings 가 같은 공격대의 다른 보스로 옮긴 아이템만 뺀다
      (어느 보스에도 없는 것 = 손으로 넣었거나 게임에서 배운 것은 남긴다 · 예: 오닉시아 18705)
 2) 옛 던전: tools/quests/gen_dungeons.py 가 만든 JSON 의 NPC 별 아이템 중 빠진 것만 뒤에 붙인다 (빼지는 않는다)
 3) 포에버 새 던전 3곳(알카즈 감옥 · 검은아귀 요새 · 구체자의 정원): AllTheThings Instances.lua 의 전투(e) 블록에서 바로 읽는다
    · NPC 번호를 몰라 0 이던 보스는 FIX_NPC 로 채운다 (감독관 렉스 = Wowhead 포에버 확인 · 왕 옵 = 전투 순서 3503 신더 → 3504 → 3597 눈발톱)
사용: python3 -I update_loot.py <Instances.lua> <raid.json> <dungeons.json> <ForeverLoot.lua>
  raid.json     = python3 -I raid_loot.py <Instances.lua> raid.json
  dungeons.json = python3 -I ../quests/gen_dungeons.py <Instances.lua> dungeons.json
"""
import json, re, sys

inst_src, raid_json, dg_json, loot_path = sys.argv[1:5]
s = open(inst_src, encoding='utf-8').read()

def match_end(j, o='{', c='}'):
    d = 0
    for k in range(j, len(s)):
        if s[k] == o: d += 1
        elif s[k] == c:
            d -= 1
            if d == 0: return k

def items(body):
    ids = []
    for m in re.finditer(r'\b(?:s\(\d+,(\d+)|i\((\d+))', body):
        v = int(m.group(1) or m.group(2))
        if v not in ids: ids.append(v)
    return ids

# 3) 새 던전: 인스턴스 블록 안 전투(e) 마다 NPC → 아이템
NEW_INST = {'alcaz': 2994, 'blackmaw': 2974, 'shapers': 3001}
NEWD = {}
for key, iid in NEW_INST.items():
    a = s.find('inst(%d,' % iid)
    if a < 0: continue
    end = match_end(s.index('(', a), '(', ')')
    seg = s[a:end]
    for m in re.finditer(r'e\((\d+),\{', seg):
        st = a + m.start()
        body = s[st:match_end(s.index('{', st)) + 1]
        head = re.match(r'e\((\d+),\{(?:npcID=(\d+)|crs=\{([\d,]+)\})?', body)
        for n in (head.group(2) or head.group(3) or '').split(','):
            if n: NEWD[(key, int(n))] = items(body)
FIX_NPC = {('alcaz', 'Overseer Wrex'): 255391, ('shapers', 'King Op'): 261993}

# 2) 옛 던전
NPC = {}
for x in json.load(open(dg_json, encoding='utf-8')):
    if x['inst'] in (2981, 78790, 760): continue
    for bo in x['bosses']:
        n = int(bo.get('npc') or 0)
        if not n: continue
        lst = NPC.setdefault(n, [])
        for i in bo.get('items', []):
            if i not in lst: lst.append(i)

# 1) 공격대
RAID = {}
for raid, t in json.load(open(raid_json, encoding='utf-8')).items():
    owner = {}
    for b, ids in t.items():
        for i in ids: owner.setdefault(i, b)
    for b, ids in t.items(): RAID[(raid, b)] = (ids, owner)

lines = open(loot_path, encoding='utf-8').read().split('\n')
cur, changes = None, []
for k, l in enumerate(lines):
    m = re.search(r'\bkey = "([a-z_0-9]+)"', l)
    if m: cur = m.group(1)
    m = re.match(r'^(\t+)\{ "([^"]*)", \{ ([0-9, ]*) \}, (\d+), (\d+), "([^"]+)"(.*)$', l)
    if not m: continue
    ind, ko, ids, npc0, kind, en, rest = m.groups()
    npc = int(npc0)
    old = [int(x) for x in ids.replace(' ', '').split(',') if x]
    if npc == 0 and (cur, en) in FIX_NPC: npc = FIX_NPC[(cur, en)]
    if cur in ('onyxia', 'barrow', 'hyjal'):
        got = RAID.get((cur, en))
        if not got: continue
        nl, owner = got
        keep = [i for i in old if i in nl or owner.get(i) is None]
        new = keep + [i for i in nl if i not in keep]
    else:
        src = NEWD.get((cur, npc)) if cur in NEW_INST else NPC.get(npc)
        new = old + [i for i in (src or []) if i not in old]
    if new != old or npc != int(npc0):
        lines[k] = '%s{ "%s", { %s }, %d, %s, "%s"%s' % (ind, ko, ', '.join(map(str, new)) if new else ' ', npc, kind, en, rest)
        changes.append((cur, en, [i for i in new if i not in old], [i for i in old if i not in new]))
open(loot_path, 'w', encoding='utf-8').write('\n'.join(lines))
for c in changes: print(c[0], c[1], '+', c[2], '-', c[3])
print('바뀐 보스', len(changes))
