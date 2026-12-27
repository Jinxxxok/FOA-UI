#!/usr/bin/env python3
"""
포에버 공격대 3곳(지하굴 · 하이잘 정상 · 오닉시아) 보스별 전리품 합치기 → JSON
 자료: AllTheThings (MIT) db/Camelot/Categories/Instances.lua (2026-12-27 갱신 · 하이잘 정상 제보 전리품 · 야생왕 추가)
       ∪ conquestcapped.com 전리품 표 (세 공격대 12-26 · 아이템 번호 = Wowhead 링크)
 같은 공격대의 다른 보스 전리품으로 ATT 가 둔 아이템은 ATT 를 따른다
사용: python3 -I raid_loot.py <Instances.lua> <출력.json>  → ForeverLoot.lua 의 barrow · hyjal · onyxia 목록에 손으로 옮긴다
"""
import json, re, sys
att = {}
src = open(sys.argv[1], encoding='utf-8').read()
def block_items(start_pat, end_pat=None):
    i = src.index(start_pat)
    # 대괄호 맞추기: start_pat 다음 '{' 부터 짝이 맞는 '}' 까지
    j = src.index('{', i)
    depth = 0
    for k in range(j, len(src)):
        c = src[k]
        if c == '{': depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0: break
    body = src[j:k+1]
    ids = []
    for m in re.finditer(r'\b(?:s\(\d+,(\d+)|i\((\d+))', body):
        v = int(m.group(1) or m.group(2))
        if v not in ids: ids.append(v)
    return ids
inst_b = src.index('inst(78790,')
def npc(n, after=inst_b):
    a = src.find('n(%d,{' % n, after)
    b = src.find('npcID=%d,' % n, after)
    c = src.find('crs={%d,' % n, after)
    if c >= 0 and (b < 0 or c < b): b = c
    if b >= 0 and (a < 0 or b < a):
        i = src.rindex('e(', after, b)
    else:
        i = a
    if i < 0: raise ValueError(n)
    return block_items_at(i)
def block_items_at(i):
    j = src.index('{', i)
    depth = 0
    for k in range(j, len(src)):
        c = src[k]
        if c == '{': depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0: break
    body = src[j:k+1]
    ids = []
    for m in re.finditer(r'\b(?:s\(\d+,(\d+)|i\((\d+))', body):
        v = int(m.group(1) or m.group(2))
        if v not in ids: ids.append(v)
    return ids
barrow = {
 'Chillhowl': npc(259867), 'Khalith the Dreadspinner': npc(259902), 'Amethrax': npc(259907),
 'Ravus and Darlissa': npc(259906), 'Elder Tangleclaw': npc(259904), 'Well of Sorrow': npc(259866),
 "Del'lynar Songwood": npc(259911) + block_items_at(src.index('o(665113,', inst_b)),
 'Sonya Darkhallow': block_items_at(src.index('o(651023,', inst_b)),
 'Umbrinoth': npc(259913),
}
hy_b = src.index('inst(2981,')
hyjal = {
 'Bandalar': npc(249790, hy_b), 'Time-Lost Battalion': npc(250081, hy_b), 'Old Gloomlurker': npc(250070, hy_b),
 'Kathris the Haunted': npc(250077, hy_b), 'Elder Minderel': npc(253861, hy_b), 'Council of Thorns': npc(250080, hy_b),
 'The Wild King': npc(250079, hy_b), 'Ancient of Decay': npc(250076, hy_b), 'Sylvestris Dusksong': npc(257638, hy_b),
 'Gharalis the Abyssal': npc(250075, hy_b), 'Anara Chillwind': npc(249787, hy_b), 'Tracker Stillwind': npc(250074, hy_b),
 'Nythus the Dreambound': npc(250078, hy_b),
}
ony_b = src.index('inst(760,')
onyxia = {'Onyxia': npc(10184, ony_b)}
# conquestcapped
CQ = {}
def add(boss, ids):
    CQ.setdefault(boss, [])
    for i in ids:
        if i not in CQ[boss]: CQ[boss].append(i)
# conquestcapped 2026-12-26 갱신 (하이잘 · 지하굴 · 오닉시아) · 브로치 조각 277136 은 장비가 아니라 뺌
add('Bandalar',[278202,278209,18202,278208,278519,278215,278203,278210,278204,278212,278509,278211,278206,278205,278496,278213,278207,278513,278214])
add('Time-Lost Battalion',[278218,278260,278269,278498,278259,278520,278254,278263,278264,278255,278257,278256,279489,278266,278526,278267,278258,278268,278539])
add('Old Gloomlurker',[278227,278226,278419,278426,278514,278420,278413,278508,278421,278414,278503,278417,278422,278510,278416,278425,278418,278424])
add('Kathris the Haunted',[279028,279029,279030,278229,278453,278449,278450,278445,278474,278463,278505])
add('Elder Minderel',[278222,278223,278323,278317,278318,278312,278541,278501,278313,278542,278319,278480,278320,278314,278544,278321,278315,278322,278316])
add('Council of Thorns',[278447,278454,278460,278506,278446,278455,278407,278456,278457,279488,278409,278522,278408,278443,278392,278458,279490,278459,278411])
add('The Wild King',[278477,278427,280207,278478,278495,280213,280212,291869,278487,280205,279024,279025,279026,280208,278488,279482,280209,280210,278481,278486,280211])
add('Ancient of Decay',[278217,278271,278270,278247,279484,278236,278237,279485,278250,278248,278497,278251,278511,278238,279486,278239,278240,272403,278253,278216])
add('Sylvestris Dusksong',[278220,18203,278219,278296,278297,278277,278537,278278,278546,278298,278547,278280,278272,278273,278294,278274,278275,278295,278499])
add('Gharalis the Abyssal',[280206,278228,278504,278433,278434,278428,279491,278441,278442,278435,278430,278431,278436,279492,278438,278432,278545,278439,278440])
add('Anara Chillwind',[278221,278305,278540,278304,278311,278299,278306,279487,278307,278300,278308,278302,278524,278309,278301,278310,278303,278538,278500])
add('Tracker Stillwind',[279040,279041,279042,16665,278224,278412,278389,278390,278502,278410,278451,278393])
add('Nythus the Dreambound',[278461,266151,278405,278475,278395,278476,278448,278429,278464,278473,278444,278394,278507])
add('Chillhowl',[277172,278555,278666,18204,278615,278607,278616,278611,278656,278657,279493])
add('Khalith the Dreadspinner',[277174,278664,278939,278659,278934,278936,278660,278935,278942,278938,279496])
add('Amethrax',[277179,278614,278663,278658,278921,278662,278914,278918,278919,279494,278920])
add('Elder Tangleclaw',[277175,278669,278668,278963,278962,278947,278958,278959,279497,278960,278961])
add('Well of Sorrow',[277178,278661,278667,278933,278927,278928,279495,278929,278930,278931,278932])
add("Del'lynar Songwood",[278665,278671,278975,278945,279499,278940,278971,278941,278943,278937])
add('Ravus and Darlissa',[278670,278969,279498,278964,278556,278965,278966,278967,278968,278916,279034,279035,279036])
add('Sonya Darkhallow',[269027,276786,278957,278980,278981,278976,278977,279503,278978,278944,278979,279037,279038,279039])
add('Umbrinoth',[278985,278913,278946,278922,278923,278986,278970,278608,278924,278925,278973,278988,278951,278613,278915,278685,278926])
add('Onyxia',[279047,228166,17067,17078,278552,278551,278548,17064,278549,278550,18813,228162,17068,17075,18205,228165,278553,279033,279032,279031])
out = {}
for raid, tbl in (('barrow', barrow), ('hyjal', hyjal), ('onyxia', onyxia)):
    out[raid] = {}
    allatt = {}
    for b2, ids2 in tbl.items():
        for i in ids2: allatt.setdefault(i, b2)
    for boss, ids in tbl.items():
        u = list(ids)
        for i in CQ.get(boss, []):
            # ATT 가 같은 공격대의 다른 보스 전리품으로 둔 것은 ATT 를 믿는다
            if i not in u and allatt.get(i, boss) == boss: u.append(i)
        out[raid][boss] = u
        only_att = [i for i in ids if i not in CQ.get(boss, [])]
        only_cq = [i for i in CQ.get(boss, []) if i not in ids]
        print(raid, boss, len(ids), len(CQ.get(boss, [])), '->', len(u), 'ATT만', only_att, 'CQ만', only_cq)
json.dump(out, open(sys.argv[2], 'w'), ensure_ascii=False, indent=0)
