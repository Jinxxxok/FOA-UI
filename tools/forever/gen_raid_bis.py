# 포에버 공격대(Phase 1 · 오닉시아 · 지하굴 · 하이잘 정상) BIS → FOA_UI/ForeverBISRaid.lua
#  자료: raid_wowhead.txt (Wowhead 포에버 전문화별 BiS 공략 · 한 벌 + 칸별 등급 표) · raid_mythicsim.txt (MythicSim Tier 1 시뮬)
#        wowf_src.txt (레이드 전 아이템 획득처 글) · ForeverBIS.lua 의 진영 짝(pair) · 진영(fac)
#  사용: python3 -I gen_raid_bis.py <자료 폴더> <FOA_UI 폴더>
#  결과: ns.BIS_FOREVER.raid = { ["직업:전문화"] = { from, graded, g, alt = { {칸, 아이템, 등급, 메모} }, src } } · BIS 판 "레이드" 보기가 쓴다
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

# ── 등급 · 메모 ──────────────────────────────────────────────────────────────
#  Wowhead 등급 → FOA 등급 숫자 (0 BIS · 1 S+ · 2 S · 3 A · 4 B)
GRADE = {'B': 0, 'X': 1, 'S': 2, 'A': 3, 'O': 4}
MOB = [  # 대상(몹 종류) · 순서 = 긴 말 먼저
    (r'naga ?(?:&|/|and) ?satyrs?', '나가·사티로스'), (r'orcs? ?(?:&|/|and) ?ogres?', '오크·오우거'),
    (r'undead ?(?:&|/|and) ?plants?', '언데드·식물'), (r'humanoids?', '인간형'), (r'undead', '언데드'),
    (r'beasts?', '야수'), (r'demons?', '악마'), (r'dragonkin', '용족'), (r'elementals?', '정령'), (r'elves', '엘프'),
    (r'orcs?', '오크'), (r'ogres?', '오우거'), (r'dwarves', '드워프'), (r'mechanical', '기계'), (r'dinosaurs?', '공룡'),
    (r'plants?', '식물'), (r'trolls?', '트롤'), (r'furbolgs?', '퍼볼그'), (r'haunted', '유령'), (r'aquatic|water', '수중'),
]
LV = {'bis': 'BIS', 'amazing': 'S+', 'great': 'S'}
def ko_note(note, row_g):
    """Wowhead 메모 → 짧은 한국어 꼬리표 (최대 2개) · 모르는 말은 버림"""
    if not note: return ''
    n = note.strip().lower().replace('agaisnt', 'against')
    tags = []
    def add(t):
        if t and t not in tags: tags.append(t)
    # 대상 · 지역 조건 (같은 줄에 "BiS vs X" 처럼 더 높은 등급이 붙으면 "X 상대 BIS")
    mob = None
    for pat, ko in MOB:
        if re.search(r'\b(?:' + pat + r')\b', n): mob = ko; break
    if n.strip() == 'dwarf': add('드워프 종족')
    elif mob:
        m = re.search(r'\b(bis|amazing|great)\b[^a-z]*(?:2-set )?(?:vs\.?|against)?\s*(?:' + '|'.join(p for p, _ in MOB) + r')\b', n)
        lv = LV.get(m.group(1)) if m else None
        if lv and GRADE_LV.get(lv, 9) < row_g: add(mob + ' 상대 ' + lv)
        else: add(mob + ' 상대')
    up = ' BIS' if re.search(r'\bbis\b', n) and row_g > 0 else ''
    if 'grassland' in n or 'forest' in n: add('숲·초원 지역' + up)
    if 'marsh' in n or 'swamp' in n: add('늪 지역' + up)
    if re.search(r'\baoe tanking\b', n): add('광역 탱킹')
    elif re.search(r'\baoe\b', n): add('광역')
    if 'single' in n: add('단일 대상')
    if 'solo' in n: add('솔로')
    # 빌드 · 성향
    for pat, ko in ((r'\boffensive\b', '공격형'), (r'\bdefensive\b', '방어형'), (r'\bbalanced\b', '균형형'),
                    (r'^shadow\b', '암흑'), (r'^fire\b', '화염'), (r'\bshield\b', '방패'), (r'^oh$', '보조장비'),
                    (r'\bswap\b', '교체용'), (r'spell pierce', '주문 관통'), (r'non-tailors', '재봉 안 할 때'),
                    (r'alliance only', '얼라이언스 전용'), (r'\bhit\b', '적중'), (r'\bhp\b', '생명력'), (r'\bmp5\b', '마나 회복')):
        if re.search(pat, n): add(ko)
    if re.search(r'non-set', n): add('세트 없이')
    elif re.search(r'2-set', n): add('2세트')
    elif re.search(r'\bset\b|demonheart', n) and 'pre-raid' not in n: add('티어 세트' if 'demonheart' in n else '세트')
    if re.search(r'alternative bis', n): add('대안 BIS')
    elif re.search(r'alternative', n): add('대안')
    if n.strip() == '+': add('상위')
    # 레이드 전 꼬리표 (레이드 BiS 이기도 하면 "레이드 전에도 최고")
    pre = re.search(r'pre-?(?:raid|bis)|budget', n)
    if pre:
        if re.search(r'(?<!pre-)raid bis', n) or n.startswith('/'): add('레이드 전에도 최고')
        elif 'budget' in n: add('레이드 전 · 저렴')
        elif 'realistic' in n: add('레이드 전 · 구하기 쉬움')
        elif 'technical' in n: add('레이드 전 세트')
        else: add('레이드 전 BIS')
    if re.search(r'\bnear bis\b', n): add('거의 BIS')
    if 'hyjal' in n: add('하이잘')
    if 'boe/craftable' in n: add('제작 · 거래 가능')
    if 'crafter only' in n: add('제작자 전용')
    if 'legendary' in n: add('전설')
    if 'situational' in n and not mob: add('상황용')
    return ' · '.join(tags[:2])
GRADE_LV = {'BIS': 0, 'S+': 1, 'S': 2}
LABEL = {0: 'BIS', 1: 'S+', 2: 'S', 3: 'A', 4: 'B'}

def is_cond(note):
    """조건부(대상 · 지역 · 빌드 일부) BiS 는 한 벌(G)에 안 넣는다"""
    n = (note or '').lower()
    return bool(re.search(r'\bvs\b|against|\(|dwarf|aoe|single|biome|area|solo|swap|alternative|shield|\boh\b|non-set|offensive|tailor|alliance', n))

SIDE = {}   # 공략 칸의 얼라이언스(2) · 호드(1) 표시
for line in open(os.path.join(src_dir, 'raid_wowhead.txt'), encoding='utf-8'):
    if line.startswith('F|'):
        _, f, ids = line.strip().split('|')
        for x in ids.split(','): SIDE[int(x)] = 2 if f == 'A' else 1
def side_pair(a, b): return SIDE.get(a) and SIDE.get(b) and SIDE[a] != SIDE[b]
def cell_ids(ids):
    """한 칸 아이템들: 진영 짝이면 얼라이언스 것 하나(짝 기록) · 징표는 뺌 · 그 밖은 따로따로"""
    out, k = [], 0
    while k < len(ids):
        a = ids[k]
        if k + 1 < len(ids) and (side_pair(a, ids[k + 1]) or is_pair(a, ids[k + 1]) or pvp_like(a, ids[k + 1])):
            b = ids[k + 1]
            fa = SIDE.get(a) or SIDE.get(b) and 3 - SIDE[b] or fac.get(a, 2)
            al, ho = (a, b) if fa == 2 else (b, a)
            learned.add((a, b)); learned.add((b, a))
            newpair[al], newpair[ho] = ho, al
            if SIDE: fac[al], fac[ho] = 2, 1
            else: fac.setdefault(al, 2); fac.setdefault(ho, 1)
            out.append(al); k += 2; continue
        if not is_token(a): out.append(a)
        k += 1
    return out

# Wowhead 칸 제목 → 장비 칸 (inv) · 반지 11 · 장신구 13 · 무기는 아래 WEAP 로
H3 = {'head': 1, 'neck': 2, 'shoulders': 3, 'back': 15, 'chest': 5, 'wrists': 9, 'hands': 10, 'waist': 6, 'legs': 7,
      'feet': 8, 'rings': 11, 'trinkets': 13, '2h weapons': '2h', '1h weapons': 'mh', '1h slow weapons': 'mh',
      '1h dagger weapons': 'dag', 'weapons': 'mh', 'offhands': 17, 'off hands': 17, 'shield': 17,
      'ranged': 18, 'ranged weapon': 18, 'wands': 18, 'idols': 18, 'libram': 18, 'librams': 18, 'relics': 18}
H3_FIX = {('PALADIN:prot', '2h weapons'): 17}   # 보호 성기사 공략의 "2H Weapons" 칸은 실제로 방패 목록
# 공략 표 실수: 다른 칸 아이템이 섞인 줄 (아이템 페이지로 확인한 실제 칸) — 그 칸에서 뺀다
SLOT_ERR = {('PALADIN:holy', 'waist'): {278967}}   # 영원한 헌신의 킬트 = 다리 (허리 표에도 Great 로 올라 있음 · 12-21 공략)
GSLOT = {'head': 1, 'neck': 2, 'shoulders': 3, 'shoulder': 3, 'back': 15, 'chest': 5, 'wrist': 9, 'wrists': 9,
         'hands': 10, 'waist': 6, 'legs': 7, 'feet': 8, 'ring1': 11, 'ring2': 12, 'trinket1': 13, 'trinket2': 14,
         'mainhand': 16, 'main-hand': 16, 'weapon': 16, 'offhand': 17, 'ranged': 18, 'idol': 18, 'relic': 18}
# 한 벌 표가 없는 공략: 주무기 고르기 (2h = 양손 · mh = 한손+보조 · dw = 쌍수)
WEAP = {'WARRIOR:arms': '2h', 'WARRIOR:fury': 'dw', 'WARRIOR:prot': 'mh', 'PALADIN:prot': 'mh', 'PALADIN:ret': '2h',
        'SHAMAN:ele': 'mh', 'SHAMAN:enh': '2h', 'WARLOCK:aff': '2h', 'WARLOCK:demo': '2h', 'WARLOCK:destro': '2h',
        'HUNTER:mm': '2h', 'HUNTER:bm': '2h', 'DRUID:guardian': 'mh'}
# 칸별 표가 아직 레이드 전 목록인 공략 (레이드 BiS 중 레이드 아이템 비율로 가름) · 빌려 쓰는 전문화
BORROW = {'PRIEST:disc': ('PRIEST:holy', 'Wowhead 신성 사제 레이드 BiS %s (수양 공략은 아직 레이드 전 목록)'),
          'HUNTER:bm': ('HUNTER:mm', 'Wowhead 사격 사냥꾼 레이드 BiS %s (야수 공략은 아직 레이드 전 목록)')}

specs = {}
def read(path, kind):
    cur = None
    for line in open(path, encoding='utf-8'):
        line = line.strip()
        if not line or line.startswith('#'): continue
        if line.startswith('@'):
            p = line[1:].split('|')
            key, date = p[0], (p[1] if kind == 'mythicsim' and len(p) < 3 else p[1])
            if kind == 'mythicsim': date = p[2]
            cur = specs.setdefault(key, {})
            cur[kind] = {'date': date, 'G': None, 'S': [], 'M': {}}
            cur = cur[kind]
            continue
        if kind == 'wowhead':
            if line.startswith('F|'): continue
            if line.startswith('G|'):
                _, tab, cells = line.split('|', 2)
                cur['G'] = [(a.lower(), [int(x) for x in b.split('/')]) for a, b in (c.split(':') for c in cells.split(','))]
            elif line.startswith('S|'):
                _, h3, rows = line.split('|', 2)
                lst, zone = [], False
                for tok in rows.split(','):
                    g, ids = tok.rsplit(':', 1)
                    if g.startswith('Z'): zone, g = True, g[1:]
                    note = g.split('~', 1)[1] if '~' in g else ''
                    lst.append((GRADE[g[0]], note, [int(x) for x in ids.split('/')], zone))
                cur['S'].append((h3.lower(), lst))
        else:
            slot, ids = line.split(':', 1)
            cur['M'][slot] = [int(x) for x in re.findall(r'i(\d+)', ids)]
read(os.path.join(src_dir, 'raid_wowhead.txt'), 'wowhead')
read(os.path.join(src_dir, 'raid_mythicsim.txt'), 'mythicsim')

def is_raid_item(i): return 277000 <= i < 282000 or i in raid_loot
raid_loot = set()
for f in ('ForeverLoot.lua',):
    t = open(os.path.join(ui, f), encoding='utf-8').read()
    for key in ('onyxia', 'hyjal', 'barrow'):
        m = re.search(r'\["?' + key + r'[^\]]*"?\]\s*=\s*\{(.*?)\n\t\},', t, re.S)
        if m: raid_loot.update(int(x) for x in re.findall(r'\b(\d{4,6})\b', m.group(1)))

def raid_ready(w):
    """칸별 표가 레이드 목록인가 (BiS 줄 중 레이드 아이템이 30% 넘으면)"""
    b = [ids for slot, lst in w['S'] for g, n, ids, z in lst if g == 0]
    return bool(b) and sum(any(is_raid_item(i) for i in ids) for ids in b) / len(b) >= 0.3

def date_label(d):
    m = re.match(r'(\d{4})-(\d{2})-(\d{2})', d)
    if m: return f'{int(m.group(2))}/{int(m.group(3))}'
    m = re.match(r'(\d+) Dec (\d{4})', d)
    return f'12/{m.group(1)}' if m else d

out = {}
def build_wowhead(key, w, use_s):
    g, alt, slot_of = {}, [], {}
    gnote = {}
    if w['G']:
        for lab, ids in w['G']:
            inv = GSLOT.get(lab.replace(' ', ''))
            ids = cell_ids(ids)
            if inv and ids and inv not in g: g[inv] = ids[0]
    rows_by = []   # (inv, [(grade, note, id, zone)])
    if use_s:
        wp = WEAP.get(key, 'mh')
        for h3, lst in w['S']:
            t = H3_FIX.get((key, h3), H3.get(h3))
            if t is None: continue
            if t in ('2h', 'mh', 'dag'): inv = 16
            else: inv = t
            rs = []
            bad = SLOT_ERR.get((key, h3), ())
            for gr, note, ids, zone in lst:
                for i in cell_ids(ids):
                    if i not in bad: rs.append((gr, note, i, zone))
            rows_by.append((inv, t, rs))
        # 같은 아이템이 서로 다른 방어구 칸 표에 있으면 알려 준다 (공략 실수 · SLOT_ERR 에 넣기)
        seen_at = {}
        for inv, t, rs in rows_by:
            if inv in (16, 17, 18): continue
            for r in rs:
                k0 = 11 if inv in (11, 12) else (13 if inv in (13, 14) else inv)
                if r[2] in seen_at and seen_at[r[2]] != k0: print('  ! 칸 겹침', key, r[2], seen_at[r[2]], k0)
                seen_at.setdefault(r[2], k0)
        # 한 벌 표가 없거나 빠진 칸: 칸마다 조건 없는 BiS 첫째 (메모에 "Raid BiS" 가 있으면 그게 먼저)
        #  BiS 가 모자라면(반지 · 장신구 두 칸) 다음 등급에서
        def pick(rs, need):
            cand = [r for r in rs if not r[3]]
            cand.sort(key=lambda r: (r[0], is_cond(r[1]), 'raid bis' not in r[1].lower()))
            got = []
            for r in cand:
                if r[2] not in got and r[2] not in g.values(): got.append(r[2])
                if len(got) >= need: break
            return got
        for inv, t, rs in rows_by:
            if w['G'] and inv in (16, 17): continue      # 한 벌 표가 있으면 무기는 표 그대로 (양손이면 보조장비 칸 비움)
            if inv == 16 and ((wp == '2h' and t != '2h') or (wp in ('mh', 'dw') and t == '2h') or t == 'dag'): continue
            if inv == 17 and wp == '2h': continue
            need = 2 if inv in (11, 13) else 1
            free = [inv + n for n in range(need) if inv + n not in g]
            if not free: continue
            for slot, i in zip(free, pick(rs, len(free))): g[slot] = i
        # 대체: 등급 순 (같은 등급은 공략 순서) · 한 벌(BIS) 아이템은 빼고
        #  지역 · 대상 장신구 표(Z)에만 있는 건 그 등급 그대로 · 일반 표에도 있으면 일반 등급 + "늪 지역 BIS" 같은 메모
        gset = set(g.values())
        for inv, t, rs in rows_by:
            plain = {}
            for gr, note, i, zone in rs:
                if not zone and i not in plain: plain[i] = [gr, ko_note(note, gr)]
            for gr, note, i, zone in rs:
                if zone and i in plain:
                    p = plain[i]
                    if not p[1]:
                        z = ko_note(note, gr)
                        p[1] = z + ((' ' + LABEL[gr]) if gr < p[0] and not z.endswith(LABEL[gr]) else '')
            order = sorted(range(len(rs)), key=lambda k: (rs[k][0], k))
            for k in order:
                gr, note, i, zone = rs[k]
                # 같은 아이템은 한 번만 — 단 주장비 · 보조장비는 칸마다 따로 (쌍수: 같은 무기가 두 칸 표에 다른 등급으로 나온다)
                wpn = inv in (16, 17)
                if (g.get(inv) == i) if wpn else (i in gset): continue
                if any(a[1] == i and (a[0] == inv or not (wpn and a[0] in (16, 17))) for a in alt): continue
                if zone and i in plain: continue
                nt = plain[i][1] if (not zone and i in plain) else (ko_note(note, gr) or '상황용')
                gr = plain[i][0] if (not zone and i in plain) else gr
                alt.append((inv, i, gr, nt))
        # 한 벌(BIS) 아이템의 조건 메모 ("오크 상대" 같은 것)
        for inv, t, rs in rows_by:
            for gr, note, i, zone in rs:
                if i in gset and i not in gnote and not zone:
                    gnote[i] = ko_note(note, 0)
    for inv, i in g.items(): slot_of[i] = inv
    for a in alt: slot_of.setdefault(a[1], a[0])
    return g, alt, slot_of, {k: v for k, v in gnote.items() if v and v != '세트'}

def build_mythicsim(M):
    g, alt, slot_of = {}, [], {}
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
        lst = coll(lst)
        if lst: g[INV[slot]] = lst[0]
    for slot, lst in M.items():
        inv = INV[slot]
        base = 11 if inv in (11, 12) else (13 if inv in (13, 14) else inv)
        for i in coll(lst)[1:]:
            if base == 11 and i in (g.get(11), g.get(12)): continue
            if base == 13 and i in (g.get(13), g.get(14)): continue
            if i in g.values() or any(a[1] == i for a in alt): continue
            alt.append((base, i))
    for inv, i in g.items(): slot_of[i] = inv
    for a in alt: slot_of.setdefault(a[1], a[0])
    return g, alt, slot_of, {}

def make_src(slot_of):
    src = {}
    for i, inv in slot_of.items():
        if i in loot: continue
        if is_tier(i):
            t = TOKEN.get(12 if inv == 12 else inv)
            src[i] = ('%s · %s (티어 1 징표 교환)' % (t[1], t[0])) if t else UNCONF
        elif i in EXTRA: src[i] = EXTRA[i]
        elif i in wsrc: src[i] = wsrc[i]
        elif 277000 <= i <= 282000: src[i] = UNCONF
    return src

report = {}
for key, d in specs.items():
    if key in BORROW: continue   # 아래에서 (자기 공략이 레이드 목록이면 그것 · 아니면 빌림)
    w, ms = d.get('wowhead'), d.get('mythicsim')
    ready = w and raid_ready(w)
    if w and ready:
        g, alt, so, gn = build_wowhead(key, w, True)
        out[key] = ('Wowhead 레이드 BiS ' + date_label(w['date']), g, alt, make_src(so), True, gn)
        report[key] = 'wowhead+등급'
    elif ms:
        g, alt, so, gn = build_mythicsim(ms['M'])
        out[key] = ('MythicSim 레이드 시뮬 ' + date_label(ms['date']), g, alt, make_src(so), False, gn)
        report[key] = 'mythicsim (wowhead 칸별 표 레이드 전)'
    elif w and w['G']:
        g, alt, so, gn = build_wowhead(key, w, False)
        out[key] = ('Wowhead 레이드 BiS ' + date_label(w['date']) + ' (칸별 등급 표는 아직 레이드 전)', g, alt, make_src(so), False, {})
        report[key] = 'wowhead 한 벌만'
for key, (base, label) in BORROW.items():
    # 자기 공략이 레이드 목록이 되면 빌리지 않는다 (야수 사냥꾼: 12-22 공략 개편으로 레이드 표)
    own = specs.get(key, {}).get('wowhead')
    if own and raid_ready(own):
        g, alt, so, gn = build_wowhead(key, own, True)
        out[key] = ('Wowhead 레이드 BiS ' + date_label(own['date']), g, alt, make_src(so), True, gn)
        report[key] = 'wowhead+등급'
        continue
    if base in out:
        frm, g, alt, src, graded, gn = out[base]
        out[key] = (label % date_label(specs[base]['wowhead']['date']), g, alt, src, graded, gn)
        report[key] = '빌림 ← ' + base

# 칸별 표가 아직 레이드 전인 공략(생존 · 야성 · 복원 주술사 · 수양): 그 표의 아이템도 "레이드 전" 대체로 뒤에 붙인다
#  (레이드 BiS 는 MythicSim · 한 벌 표 · 신성 공략에서 · Wowhead 레이드 전 BiS → S · Great → A · 나머지 → B)
PRE_G = {0: 2, 1: 2, 2: 3, 3: 4, 4: 4}
def add_preraid(key, w, g, alt, so):
    grp = lambda inv: 11 if inv in (11, 12) else (13 if inv in (13, 14) else inv)
    have = {(grp(a[0]), a[1]): k for k, a in enumerate(alt)}
    gv = set(g.values())
    n = 0
    for h3, lst in w['S']:
        t = H3_FIX.get((key, h3), H3.get(h3))
        if t is None: continue
        inv = 16 if t in ('2h', 'mh', 'dag') else t    # 무기는 양손 · 한손 표 모두 (레이드 전 대안이라 무기 종류는 공략 그대로)
        bad = SLOT_ERR.get((key, h3), ())
        for gr, note, ids, zone in lst:
            if zone: continue
            for i in cell_ids(ids):
                if i in bad or (i in gv and inv not in (16, 17)) or g.get(inv) == i: continue
                kn = ko_note(note, gr)
                nt = ('레이드 전 BIS' if gr <= 1 else '레이드 전') + ((' · ' + kn) if kn and '레이드 전' not in kn else '')
                k = have.get((grp(inv), i))
                if k is not None:
                    # 시뮬 대체(등급 없음)에도 있는 아이템: 등급을 붙여 3개 제한에 안 잘리게
                    if len(alt[k]) == 2: alt[k] = (alt[k][0], i, PRE_G[gr], nt); n += 1
                    continue
                have[(grp(inv), i)] = len(alt)
                alt.append((inv, i, PRE_G[gr], nt)); so.setdefault(i, inv); n += 1
    return n
for key in list(out):
    w = specs.get(key, {}).get('wowhead')
    if not w or report.get(key) == 'wowhead+등급': continue
    frm, g, alt, src, graded, gn = out[key]
    alt = list(alt)
    so = {}
    n = add_preraid(key, w, g, alt, so)
    if n:
        src = dict(src); src.update({k: v for k, v in make_src(so).items() if k not in src})
        out[key] = (frm, g, alt, src, graded, gn)
        report[key] += f' + 레이드 전 표 {n}줄'

L = ['-- FOA UI · 포에버 공격대(Phase 1) BIS (자동 생성 · tools/forever/gen_raid_bis.py)',
     '--  Wowhead 포에버 전문화별 BiS 공략 (2026-12-16~22 고친 것 · 12/22 받음) · 한 벌 = BIS · 칸별 등급 표 = 대체',
     '--  alt = { 칸, 아이템, 등급(0 BIS · 1 S+ · 2 S · 3 A · 4 B), "조건 메모" } · gn = BIS 아이템 조건 메모 · graded = 공략 등급이 있는 전문화',
     '--  칸별 표가 아직 레이드 전인 공략: 생존 사냥꾼 · 야성 = MythicSim Tier 1 시뮬 (12/19) · 야수 = 사격 공략 · 수양 = 신성 공략',
     '--  티어 1 세트는 보스가 주는 징표를 바꿔 받는다 (머리 오닉시아 · 어깨 카트리스 · 가슴 야생의 왕 · 손 라부스 · 다리 소냐 · 발 스틸윈드)',
     '--  BIS 판 "레이드" 보기 · 레이드 전 목록(ForeverBIS.lua specs)은 "던전" 보기 그대로',
     'local _, ns = ...',
     'local B = ns.BIS_FOREVER',
     'if not B then return end',
     'B.raid = {']
def alt_lua(a):
    if len(a) == 2: return f'{{ {a[0]}, {a[1]} }}'
    return f'{{ {a[0]}, {a[1]}, {a[2]}' + (f', "{esc(a[3])}"' if a[3] else '') + ' }'
for key in sorted(out):
    frm, g, alt, src, graded, gn = out[key]
    gs = ', '.join(f'[{k}] = {v}' for k, v in sorted(g.items()))
    gns = (', gn = { ' + ', '.join(f'[{k}] = "{esc(v)}"' for k, v in sorted(gn.items())) + ' }') if gn else ''
    als = ', '.join(alt_lua(a) for a in alt)
    ss = ', '.join(f'[{k}] = "{esc(v)}"' for k, v in sorted(src.items()))
    gf = ', graded = true' if graded else ''
    L.append(f'\t["{key}"] = {{ from = "{frm}"{gf}, g = {{ {gs} }}{gns}, alt = {{ {als} }}, src = {{ {ss} }} }},')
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
    frm, g, alt, src, graded, gn = out[key]
    miss = [s for s in (1, 2, 3, 15, 5, 9, 10, 6, 7, 8, 11, 12, 13, 14, 16, 18) if s not in g]
    print(key, len(g), 'g', len(alt), 'alt', len(src), 'src', 'missing', miss, report.get(key, ''))
