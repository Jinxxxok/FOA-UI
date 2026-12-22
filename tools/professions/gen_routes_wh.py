#!/usr/bin/env python3
"""
포에버 전문기술 빠른 레벨링 경로 → FOA_UI/ProfessionRoutes.lua
 자료: Wowhead 포에버 전문기술 레벨링 공략 "Tried & Tested in Forever" 단계 표 (한국어판 · 2026-12-22 받음)
       https://www.wowhead.com/forever/ko/profession-leveling-guides/<기술>
       wh_raw.txt 한 줄 = R|숙련 범위|s주문:제조법|만드는 수|수:아이템:재료;…|배우는 곳|i도안+n상인…|메모
                         T|숙련 범위|글 (제작 대신 하는 일 · 예: 마력 추출)
 재료 구하는 곳: 경로에서 만드는 것 = 직접 제작 · VendorMatsData.lua (상인이 늘 파는 것) = 상인
                · 이 기술로 만들 수 있는 것 = 직접 제작 · 그 밖 = 경매장
 교관 제조법 값: 예전 경로 자료(wowf.io)에 같은 제조법이 있으면 그 값
 사용: python3 -I gen_routes_wh.py <wh_raw.txt> <FOA_UI 폴더> [예전 ProfessionRoutes.lua]
"""
import re, sys, os

raw, ui = sys.argv[1], sys.argv[2]
old_path = sys.argv[3] if len(sys.argv) > 3 else os.path.join(ui, 'ProfessionRoutes.lua')

PROF = {'alchemy': ('연금술', 171), 'blacksmithing': ('대장기술', 164), 'enchanting': ('마법부여', 333),
        'engineering': ('기계공학', 202), 'leatherworking': ('가죽세공', 165), 'tailoring': ('재봉술', 197),
        'cooking': ('요리', 185), 'first-aid': ('응급치료', 129)}

# 영어 메모 → 한국어 (짧게)
NOTE = [
    ("Keep the Philosopher's Stone", "현자의 돌은 버리지 마세요 · 변환에 필요해요"),
    ("Taught by special trainers after a short questline",
     "짧은 연계 퀘스트를 마치면 특별 훈련사가 가르쳐요 (얼라이언스 서부 몰락지대 · 호드 은빛소나무 숲)"),
    ("how a new enchanter gets the first rod",
     "룬문자 구리마법막대는 버리지 마세요 · 155까지 모든 마법부여에 필요해요 · 마법의 티끌은 마법부여 재료 상인이 팔아요"),
    ("Disenchant Uncommon", "녹색(고급) 이상 아이템을 마력 추출하면 한 번에 1씩 올라요 (20까지) · 가루 · 정수는 다음 구간에 쓰니 모아 두세요"),
    ("Keep the Runed Silver Rod", "룬문자 은마법막대는 버리지 마세요 · 155까지 필요해요"),
    ("Keep the Runed Golden Rod", "룬문자 금마법막대는 버리지 마세요 · 200까지 필요해요"),
    ("Keep the Runed Truesilver Rod", "룬문자 진은마법막대는 버리지 마세요 · 290까지 필요해요"),
    ("Keep the Runed Arcanite Rod", "룬문자 아케이나이트 마법막대는 버리지 마세요 · 마지막 마법부여에 필요해요"),
    ("Craft 60 and Save", "60개 만들어 두세요 · 51–75 구간(천연 구리 폭탄) 재료"),
    ("Craft 30 and Save", "30개 만들어 두세요 · 51–75 구간(천연 구리 폭탄) 재료"),
    ("Keep the Arclight Spanner", "만능 스패너는 버리지 마세요 · 뒤 제조법 대부분에 도구로 필요해요"),
    ("Keep the Gyromatic Micro-Adjustor", "자동회전 초정밀조율기는 버리지 마세요 · 고글 · 조준경에 도구로 필요해요"),
    ("Doctor Gustaf VanHowzen", "테라모어(얼라이언스) · 해머폴(호드)의 의사가 가르쳐요 (클래식과 같음 · 실서버 확인 전)"),
]
def ko_note(en):
    res = []
    for key, ko in NOTE:
        if key in en and ko not in res: res.append(ko)
    if en and not res: print('  ! 번역 없는 메모:', en[:80])
    return ' · '.join(res)

# 상인이 늘 파는 재료 (수량 한정 상인만 있으면 경매장으로 본다)
vm = open(os.path.join(ui, 'VendorMatsData.lua'), encoding='utf-8').read()
VENDOR = set()
for m in re.finditer(r'\[(\d+)\] = \{ \d+, \d+, "[^"]*", \{ ([^}]*) \} \}', vm):
    if any(not v.strip().startswith('-') for v in m.group(2).split(',') if v.strip()): VENDOR.add(int(m.group(1)))
VENDOR.add(247786)   # 마법의 티끌: 마법부여 재료 상인 (공략 메모)

# 주문 → 만들어지는 아이템 · 기술별 훈련사 제조법
ci = open(os.path.join(ui, 'CraftItems.lua'), encoding='utf-8').read()
CRAFT = {int(a): int(b) for a, b in re.findall(r'\[(\d+)\]=(\d+)', ci)}
pt = open(os.path.join(ui, 'ProfessionTrainers.lua'), encoding='utf-8').read()
TRAINED = {}
for m in re.finditer(r'\n\t\[(\d+)\] = \{\n(.*?)\n\t\},', pt, re.S):
    sk = int(m.group(1))
    for lst in re.findall(r'\},\{([\d,]*)\},"', m.group(2)):
        nums = [int(x) for x in lst.split(',') if x]
        TRAINED.setdefault(sk, set()).update(nums[0::2])

# 예전 경로의 교관 제조법 값
OLD = {}
if os.path.exists(old_path):
    for name, src in re.findall(r'\{ \d+, \d+, "([^"]+)", \d+, \{.*?\}, "(교관 · [^"]+)"', open(old_path, encoding='utf-8').read()):
        OLD.setdefault(name, src)

def q(s): return '"' + s.replace('\\', '\\\\').replace('"', '\\"') + '"'

routes, cur = {}, None
for line in open(raw, encoding='utf-8'):
    line = line.rstrip('\n')
    if not line: continue
    if line.startswith('@'):
        cur = PROF[line[1:]]; routes[cur] = []; continue
    f = line.split('|')
    a, b = (int(x) for x in f[1].split('–'))
    if f[0] == 'T':
        # 제작이 아닌 구간 (마법부여 2–20: 마력 추출 · 주문 13262)
        routes[cur].append({'a': a, 'b': b, 'name': '마력 추출 (녹색 이상 아이템)', 'n': b - a, 'mats': [],
                            'src': '기본 습득', 'note': ko_note(f[2]), 'guide': True, 'sid': 13262})
        continue
    _, _, rec, n, mats, lt, ll, note = f
    sid, name = rec.split('+')[0].split(':', 1)
    sid = int(sid[1:])
    ms = []
    for tok in mats.split(';'):
        cnt, iid, mn = tok.split(':', 2)
        ms.append([mn, int(cnt), int(iid)])
    links = [x.split(':', 1) for x in ll.split('+') if x]
    npcs = [nm for t, nm in links if t.startswith('n')]
    recipe = [nm for t, nm in links if t.startswith('i')]
    if lt == '알려짐': src = '기본 습득'
    elif lt == '상급자': src = OLD.get(name, '교관')
    elif lt == '상인': src = ('상인 · ' + ' · '.join(npcs[:2])) if npcs else '상인'
    elif lt == '드랍': src = '드랍 · ' + (recipe[0] if recipe else '도안')
    else: src = lt
    routes[cur].append({'a': a, 'b': b, 'name': name, 'n': int(n), 'mats': ms, 'src': src, 'note': ko_note(note), 'sid': sid})

# 재료 구하는 곳
#  가죽은 가죽세공으로도 만들 수 있지만(얇은 → 일반 → 질긴 …) 보통 무두질 · 경매장으로 구한다
LEATHER = {2318, 2319, 4234, 4304, 8170}
for (pname, sk), steps in routes.items():
    route_made = {CRAFT.get(s['sid']) for s in steps} - LEATHER
    trained_made = {CRAFT.get(sp) for sp in TRAINED.get(sk, ())} - LEATHER
    for s in steps:
        for m in s['mats']:
            iid = m[2]
            # 경로에서 만드는 것(숙련도도 오름) → 상인이 늘 파는 것 → 이 기술로 만들 수 있는 것 → 경매장
            m.insert(2, '직접 제작' if iid in route_made else ('상인' if iid in VENDOR else ('직접 제작' if iid in trained_made else '경매장')))

lines = ["-- FOA UI · 포에버 전문기술 빠른 레벨링 경로 (자동 생성 · tools/professions/gen_routes_wh.py)",
         "-- 자료: Wowhead 포에버 전문기술 레벨링 공략 \"Tried & Tested in Forever\" (포에버 자료로 확인한 단계 · 2026-12-22 받음)",
         "--  재료 수는 그 구간 전체 합계 · 재료 구하는 곳: 상인(늘 파는 것) · 직접 제작(이 기술로 만듦) · 경매장",
         "-- { 숙련 시작, 끝, 제작, 횟수, { { 재료, 수, 구하는 곳, 아이템 } }, 제조법 얻는 곳, 메모, 안내 구간(제작 아님), 주문 }",
         "local _, ns = ...",
         "ns.PROF_ROUTES_SRC = \"Wowhead\"",
         "ns.PROF_ROUTES = {"]
tot = {}
for (pname, sk), steps in routes.items():
    lines.append("\t[%s] = {" % q(pname))
    for s in steps:
        mats = ", ".join("{ %s, %d, %s, %d }" % (q(m[0]), m[1], q(m[2]), m[3]) for m in s['mats'])
        note = q(s['note']) if s['note'] else 'nil'
        lines.append("\t\t{ %d, %d, %s, %d, { %s }, %s, %s, %s, %d }," % (s['a'], s['b'], q(s['name']), s['n'], mats, q(s['src']),
                                                                      note, 'true' if s.get('guide') else 'nil', s['sid']))
        if not s.get('guide'): tot[pname] = tot.get(pname, 0) + s['n']
    lines.append("\t},")
lines.append("}")
open(os.path.join(ui, 'ProfessionRoutes.lua'), 'w', encoding='utf-8').write("\n".join(lines) + "\n")
for k, v in tot.items(): print(k, v, '번')
