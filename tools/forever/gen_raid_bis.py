# 포에버 공격대(Phase 1 · 오닉시아 · 지하굴 · 하이잘 정상) BIS → FOA_UI/ForeverBISRaid.lua
#  자료: raid_wowhead.txt (Wowhead 포에버 BiS 공략의 레이드 목록) · raid_mythicsim.txt (MythicSim Tier 1 시뮬)
#        wowf_src.txt (레이드 전 아이템 획득처 글) · ForeverBIS.lua 의 진영 짝(pair) · 진영(fac)
#  사용: python3 -I gen_raid_bis.py <자료 폴더> <FOA_UI 폴더>
#  결과: ns.BIS_FOREVER.raid = { ["직업:전문화"] = { from, g, alt, src } } · BIS 판 "레이드" 보기가 쓴다
import sys, re, os
src_dir, ui = sys.argv[1], sys.argv[2]

def esc(s): return s.replace('\\', '\\\\').replace('"', '\\"')

# 진영 짝 · 진영 (ForeverBIS.lua 에 이미 있는 것)
bis = open(os.path.join(ui, 'ForeverBIS.lua'), encoding='utf-8').read()
pair = {int(a): int(b) for a, b in re.findall(r'\[(\d+)\] = (\d+)', re.search(r'\tpair = \{(.*?)\},\n', bis).group(1))}
fac = {int(a): int(b) for a, b in re.findall(r'\[(\d+)\] = (\d+)', re.search(r'\tfac = \{(.*?)\},\n', bis).group(1))}
def is_pair(a, b):
    # 이미 짝이 있는 아이템은 그 짝만 (예: 테라모어 사슬 어깨 271956 = 검은창 272106 · 가죽 272105 아님)
    if a in pair or b in pair: return pair.get(a) == b
    return (a, b) in learned or bool(fac.get(a) and fac.get(b) and fac[a] != fac[b])
def pvp_like(a, b):
    # Wowhead 칸의 "얼라이언스 것 / 호드 것" (명예 · 평판 · 계급 장비 번호대가 같은 것끼리) · 레이드 아이템끼리는 진영 짝이 아님
    if a in pair or b in pair: return False
    fam = lambda i: 1 if 16000 <= i <= 23500 else (2 if 270000 <= i <= 275999 else 0)
    return a < 278000 and b < 278000 and fam(a) and fam(a) == fam(b) and not (fac.get(a) and fac.get(a) == fac.get(b))
newpair, learned = {}, set()

# FOA 던전 · 공격대 전리품에 이미 있는 아이템 (획득처를 FOA 가 안다)
loot = set()
for f in ('ForeverLoot.lua', 'ForeverLootExtra.lua', 'ForeverLootPatch.lua'):
    p = os.path.join(ui, f)
    if os.path.exists(p):
        for m in re.finditer(r'\{ "[^"]+", \{([^}]*)\}', open(p, encoding='utf-8').read()):
            loot.update(int(x) for x in re.findall(r'\d+', m.group(1)))

# 레이드 전 아이템 획득처 글 (wowf_src.txt · gen_bis.py 와 같은 읽기)
wsrc, mac = {}, {}
for line in open(os.path.join(src_dir, 'wowf_src.txt'), encoding='utf-8'):
    line = line.strip()
    if not line or line.startswith('#'): continue
    if line.startswith('@'):
        k, v = line[1:].split('=', 1); mac['@' + k] = v; continue
    ids, lab = line.split('|', 1)
    for i in ids.split(','): wsrc[int(i)] = mac.get(lab, lab)

# 티어 1 세트(징표 교환): 부위 → 징표 주는 보스 (Wowhead · MythicSim 획득처 · ForeverLoot 징표 번호)
#  머리 = 오닉시아 · 어깨 = 귀신 들린 카트리스 · 가슴 = 야생의 왕 · 손 = 라부스와 다를리사 · 다리 = 소냐 다크할로 · 발 = 추적자 스틸윈드
HY, BD, ON = '하이잘 정상', '지하굴', '오닉시아의 둥지'
TOKEN = {1: ('{n:10184|Onyxia}', ON), 3: ('{n:250077|Kathris the Haunted}', HY), 5: ('{n:250079|The Wild King}', HY),
         10: ('{n:259905|Ravus and Darlissa}', BD), 7: ('{n:259912|Sonya Darkhallow}', BD), 8: ('{n:250074|Tracker Stillwind}', HY)}
def is_tier(i): return 280450 <= i <= 280455 or 280872 <= i <= 280942 or 280952 <= i <= 280977 or 280989 <= i <= 281003
def is_token(i): return 279024 <= i <= 279042
# 전리품 표에 없는 레이드 아이템 획득처 (Wowhead 공략 획득처 칸 · MythicSim · 2026-12-20)
B = lambda n, en, r: '%s · {n:%d|%s}' % (r, n, en)
EXTRA = {
    278488: B(250079, 'The Wild King', HY), 278495: B(250079, 'The Wild King', HY), 278478: B(250079, 'The Wild King', HY),
    278487: B(250079, 'The Wild King', HY), 278486: B(250079, 'The Wild King', HY), 280205: B(250079, 'The Wild King', HY),
    280208: B(250079, 'The Wild King', HY), 280210: B(250079, 'The Wild King', HY), 280211: B(250079, 'The Wild King', HY),
    278946: B(259913, 'Umbrinoth', BD), 278913: B(259913, 'Umbrinoth', BD), 280573: B(259913, 'Umbrinoth', BD),
    278223: B(253861, 'Elder Minderel', HY), 278323: B(253861, 'Elder Minderel', HY),
    278393: B(250074, 'Tracker Stillwind', HY), 278502: B(250074, 'Tracker Stillwind', HY),
    278458: B(250083, 'Council of Thorns', HY), 278459: B(250083, 'Council of Thorns', HY), 278460: B(250083, 'Council of Thorns', HY),
    278498: B(250081, 'Time-Lost Battalion', HY), 278507: B(250078, 'Nythus the Dreambound', HY),
    278540: B(249787, 'Anara Chillwind', HY), 278499: B(259907, 'Amethrax', BD),
    278411: HY + ' · 보스 미확인', 278446: HY + ' · 보스 미확인', 279490: HY + ' · 보스 미확인',
    278444: HY + ' · 보물 상자', 278448: HY + ' · 보물 상자',
    279512: BD + ' · 일반 몹', 279511: BD + ' · 일반 몹', 278992: BD + ' · 일반 몹',
    279515: HY + ' · 일반 몹', 279517: HY + ' · 일반 몹', 279513: HY + ' · 일반 몹 (착용 귀속)',
    278506: BD + ' · 보스 미확인', 278917: BD + ' · 보스 미확인', 278974: BD + ' · 보스 미확인', 279503: BD + ' · 보스 미확인',
    266151: B(250078, 'Nythus the Dreambound', HY) + ' (전설 연계 퀘스트)', 266152: HY + ' · 전설 연계 퀘스트',
    266153: HY + ' · 전설 연계 퀘스트',
}
UNCONF = '공격대 드랍 · 보스 미확인'

INV = {'head': 1, 'neck': 2, 'shoulder': 3, 'shoulders': 3, 'back': 15, 'chest': 5, 'wrist': 9, 'wrists': 9, 'hands': 10,
       'waist': 6, 'legs': 7, 'feet': 8, 'ring1': 11, 'ring2': 12, 'trinket1': 13, 'trinket2': 14, 'mainhand': 16,
       'main-hand': 16, 'weapon': 16, 'offhand': 17, 'ranged': 18, 'idol': 18, 'relic': 18}
SINV = {'head': 1, 'neck': 2, 'shoulder': 3, 'back': 15, 'chest': 5, 'wrist': 9, 'hands': 10, 'waist': 6, 'legs': 7,
        'feet': 8, 'ring': 11, 'trinket': 13, 'mh': 16, 'dagger': 16, '2h': 16, 'oh': 17, 'ranged': 18}
# 한 벌 표(G)가 없는 Wowhead 공략: 무기 고르기 (칸별 순위 표 첫 BiS)
WEAP = {'WARRIOR:arms': '2h', 'WARRIOR:fury': 'dw', 'WARRIOR:prot': 'mh', 'PALADIN:prot': 'mh', 'SHAMAN:ele': 'mh',
        'SHAMAN:enh': '2h', 'WARLOCK:aff': '2h', 'WARLOCK:demo': '2h', 'WARLOCK:destro': '2h'}

def cell_ids(cell):
    """i1/i2 칸: 진영 짝이면 얼라이언스 것 하나(짝 기록) · 징표는 뺌 · 그 밖은 따로따로"""
    ids = [int(x) for x in re.findall(r'i(\d+)', cell)]
    out = []
    k = 0
    while k < len(ids):
        a = ids[k]
        if k + 1 < len(ids) and (is_pair(a, ids[k + 1]) or pvp_like(a, ids[k + 1])):
            b = ids[k + 1]
            al, ho = (a, b) if fac.get(a, 2) == 2 else (b, a)
            learned.add((a, b)); learned.add((b, a))
            newpair[al], newpair[ho] = ho, al
            fac.setdefault(al, 2); fac.setdefault(ho, 1)
            out.append(al); k += 2; continue
        if not is_token(a): out.append(a)
        k += 1
    return out

specs = {}
def read(path, kind):
    cur = None
    for line in open(path, encoding='utf-8'):
        line = line.strip()
        if not line or line.startswith('#'): continue
        if line.startswith('@'):
            key, _, date = line[1:].split('|')
            cur = specs.setdefault(key, {'kind': kind, 'date': date, 'G': None, 'S': [], 'M': {}})
            continue
        if kind == 'wowhead':
            if line.startswith('G|'):
                cur['G'] = [(a.lower(), b) for a, b in (x.split('=') for x in line[2:].split(','))]
            elif line.startswith('S|'):
                _, slot, rows = line.split('|', 2)
                cur['S'].append((slot, [(r[0], r[1:]) for r in rows.split(',')]))
        else:
            slot, ids = line.split(':', 1)
            cur['M'][slot] = [int(x) for x in re.findall(r'i(\d+)', ids)]
read(os.path.join(src_dir, 'raid_wowhead.txt'), 'wowhead')
read(os.path.join(src_dir, 'raid_mythicsim.txt'), 'mythicsim')

def date_label(d):
    m = re.match(r'(\d{4})-(\d{2})-(\d{2})', d)
    if m: return f'{int(m.group(2))}/{int(m.group(3))}'
    m = re.match(r'(\d+) Dec (\d{4})', d)
    return f'12/{m.group(1)}' if m else d

out = {}
for key, d in specs.items():
    g, alt, slot_of = {}, [], {}
    def add_alt(inv, i):
        if i in g.values() or any(a == (inv, i) for a in alt): return
        alt.append((inv, i))
    if d['kind'] == 'wowhead':
        frm = 'Wowhead 레이드 BiS ' + date_label(d['date'])
        if d['G']:
            for lab, cell in d['G']:
                inv = INV.get(lab.replace(' ', ''))
                ids = cell_ids(cell)
                if inv and ids and inv not in g: g[inv] = ids[0]
        else:
            w = WEAP.get(key, '2h')
            for slot, rows in d['S']:
                inv = SINV[slot]
                if slot == 'dagger': continue
                if inv == 16 and ((w == '2h' and slot != '2h') or (w in ('mh', 'dw') and slot == '2h')): continue
                if inv == 17 and w == '2h': continue
                need = 2 if slot in ('ring', 'trinket') else 1
                picks = [i for f, c in rows if f == 'B' for i in cell_ids(c)] + [i for f, c in rows if f == 'O' for i in cell_ids(c)]
                got = []
                for i in picks:
                    if i not in got: got.append(i)
                    if len(got) >= need: break
                for n, i in enumerate(got): g[inv + n] = i
        for slot, rows in d['S']:
            inv = SINV[slot]
            for f, c in rows:
                for i in cell_ids(c):
                    if slot == 'ring' and i in (g.get(11), g.get(12)): continue
                    if slot == 'trinket' and i in (g.get(13), g.get(14)): continue
                    add_alt(inv, i)
                    slot_of.setdefault(i, inv)
    else:
        frm = 'MythicSim 레이드 시뮬 ' + date_label(d['date'])
        M = d['M']
        def coll(lst):   # 진영 짝이 나란히 있으면 하나로
            res, k = [], 0
            while k < len(lst):
                a = lst[k]
                if k + 1 < len(lst) and is_pair(a, lst[k + 1]):
                    b = lst[k + 1]
                    al, ho = (a, b) if fac.get(a, 2) == 2 else (b, a)
                    newpair[al], newpair[ho] = ho, al
                    res.append(al); k += 2; continue
                res.append(a); k += 1
            return res
        for slot, lst in M.items():
            inv = INV[slot]
            lst = coll(lst)
            if lst: g[inv] = lst[0]
        for slot, lst in M.items():
            inv = INV[slot]
            base = 11 if inv in (11, 12) else (13 if inv in (13, 14) else inv)
            for i in coll(lst)[1:]:
                if base == 11 and i in (g.get(11), g.get(12)): continue
                if base == 13 and i in (g.get(13), g.get(14)): continue
                add_alt(base, i)
    for inv, i in g.items(): slot_of[i] = inv
    for inv, i in alt: slot_of.setdefault(i, inv)
    src = {}
    for i, inv in slot_of.items():
        if i in loot: continue
        if is_tier(i):
            t = TOKEN.get(12 if inv == 12 else inv)
            src[i] = ('%s · %s (티어 1 징표 교환)' % (t[1], t[0])) if t else UNCONF
        elif i in EXTRA: src[i] = EXTRA[i]
        elif i in wsrc: src[i] = wsrc[i]
        elif 277000 <= i <= 282000: src[i] = UNCONF
    out[key] = (frm, g, alt, src)

# 수양 사제: Wowhead 수양 공략이 아직 레이드 전 목록이라 신성 사제 레이드 목록을 같이 쓴다
if 'PRIEST:disc' not in out and 'PRIEST:holy' in out:
    frm, g, alt, src = out['PRIEST:holy']
    out['PRIEST:disc'] = ('Wowhead 신성 사제 레이드 BiS (수양 공략 미반영)', g, alt, src)

L = ['-- FOA UI · 포에버 공격대(Phase 1) BIS (자동 생성 · tools/forever/gen_raid_bis.py)',
     '--  Wowhead 포에버 BiS 공략의 레이드 목록 (2026-12-16~19 고친 것 · 세트 효과까지 따진 한 벌 = BIS · 칸 순위 = 대체)',
     '--  공략이 아직 레이드 아이템을 안 넣은 전문화(암살 · 잠행 · 징벌 · 사냥꾼 · 야성 · 수호)는 MythicSim Tier 1 시뮬 (12/19)',
     '--  티어 1 세트는 보스가 주는 징표를 바꿔 받는다 (머리 오닉시아 · 어깨 카트리스 · 가슴 야생의 왕 · 손 라부스 · 다리 소냐 · 발 스틸윈드)',
     '--  BIS 판 "레이드" 보기 · 레이드 전 목록(ForeverBIS.lua specs)은 "던전" 보기 그대로',
     'local _, ns = ...',
     'local B = ns.BIS_FOREVER',
     'if not B then return end',
     'B.raid = {']
for key in sorted(out):
    frm, g, alt, src = out[key]
    gs = ', '.join(f'[{k}] = {v}' for k, v in sorted(g.items()))
    als = ', '.join(f'{{ {a}, {b} }}' for a, b in alt)
    ss = ', '.join(f'[{k}] = "{esc(v)}"' for k, v in sorted(src.items()))
    L.append(f'\t["{key}"] = {{ from = "{frm}", g = {{ {gs} }}, alt = {{ {als} }}, src = {{ {ss} }} }},')
L.append('}')
add = {k: v for k, v in newpair.items() if k not in pair}
if add:
    L.append('-- 레이드 목록에서 새로 나온 진영 짝 (얼라이언스 · 호드)')
    L.append('B.pair = B.pair or {}')
    L.append('B.fac = B.fac or {}')
    for k, v in sorted(add.items()):
        L.append(f'B.pair[{k}] = {v}; B.fac[{k}] = B.fac[{k}] or {fac.get(k, 2)}')
L.append('')
open(os.path.join(ui, 'ForeverBISRaid.lua'), 'w', encoding='utf-8').write('\n'.join(L))
print(len(out), 'specs', len(add), 'new pairs')
for key in sorted(out):
    frm, g, alt, src = out[key]
    miss = [s for s in (1, 2, 3, 15, 5, 9, 10, 6, 7, 8, 11, 12, 13, 14, 16, 18) if s not in g]
    print(key, len(g), 'g', len(alt), 'alt', len(src), 'src', 'missing', miss)
