import re
# Wowhead 등급 글 → (FOA 등급 글자, 메모) · None = 버림
SKIP = re.compile(r'^(bare minimum|xxx|replace|requires \d+|healing item|helm & legs)', re.I)
WORDS = [  # (정규식, 등급) 앞에서부터
    (r'general bis', 'B'), (r'bis/situational', 'B'), (r'legendary', 'B'),
    (r'alternative hit bis', 'X'), (r'alternative bis', 'X'), (r'near bis', 'X'), (r'almost bis', 'X'), (r'amazing', 'X'), (r'great\+', 'X'),
    (r'alternative pre-?raid bis', 'A'),
    (r'pre-?bis/almost bis', 'S'), (r'pre-?raid bis', 'S'), (r'pre-?bis', 'S'), (r'budget pre-?bis', 'A'), (r'pre-?raid', 'S'),
    (r'bis', 'B'), (r'situational-bis', 'S'), (r'situational', 'S'), (r'against', 'S'),
    (r'great', 'S'), (r'good', 'A'), (r'decent', 'A'), (r'boe/craftable', 'A'), (r'bind on pickup: crafter only', 'A'), (r'alternative', 'A'),
    (r'okay', 'O'), (r'optional', 'O'), (r'option', 'O'), (r'far option', 'O'), (r'hit option', 'O'), (r'fine', 'O'),
]
KEEP_NOTE = {  # 등급 글 자체가 뜻을 가진 것 → 메모로 남김
    'alternative hit bis': 'Alternative BiS Hit', 'alternative bis': 'Alternative BiS', 'near bis': 'Near BiS', 'almost bis': 'Near BiS',
    'alternative pre-raid bis': 'Pre-raid BiS alternative', 'alternative pre raid bis': 'Pre-raid BiS alternative',
    'pre-bis/almost bis': 'Pre-raid BiS', 'pre-raid bis': 'Pre-raid BiS', 'preraid bis': 'Pre-raid BiS', 'pre-bis': 'Pre-raid BiS', 'prebis': 'Pre-raid BiS',
    'budget pre-bis': 'Budget Pre-BiS', 'pre-raid': 'Pre-raid', 'situational': 'situational', 'situational-bis': 'situational BiS',
    'against': 'against', 'legendary': 'Legendary', 'boe/craftable': 'BoE/Craftable', 'bind on pickup: crafter only': 'crafter only',
    'alternative': 'Alternative', 'general bis': '',
}
MOBWORD = re.compile(r'\b(undead|demons?|beasts?|elementals?|humanoids?|dragonkin|elves|orcs?|ogres?|naga|satyrs?|dwarves|dinosaurs?|trolls?|'
                     r'aquatic|mechanical|plants?|furbolgs?|biome|forest|grassland|marsh|swamp|aoe)\b', re.I)
def parse(lab, ztable=False):
    s = re.sub(r'\s+', ' ', lab.replace('BIS', 'BiS')).strip()
    if not s:
        return None
    if SKIP.match(s):
        return None
    pre = ''
    m = re.match(r'^(offensive|defensive|balanced)\s+(.*)$', s, re.I)
    if m and re.match(r'(bis|great|good|okay|optional)\b', m.group(2), re.I):
        pre, s = m.group(1), m.group(2)
    low = s.lower()
    # 흑마법사 공략의 "Pre-raid" 등급 = 레이드 전 아이템인데 Optional 보다 뒤 (1.5% 넘게 뒤처짐)
    mw = re.match(r'^pre-?raid ((?:fire |shadow )?pre-?raid.*)$', s, re.I)
    if mw:
        return 'O', ' '.join(x for x in (pre, mw.group(1)) if x)
    for pat, g in WORDS:
        mm = re.match(r'^(' + pat + r')(?![a-z])', low)
        if mm:
            word = mm.group(1)
            rest = s[len(word):].strip(' -:')
            kn = KEEP_NOTE.get(word, KEEP_NOTE.get(word.replace('-', ' ')))
            note = ' '.join(x for x in (pre, kn or '', rest) if x).strip()
            return g, note
    if ztable or MOBWORD.search(s):
        return ('B' if ztable else 'S'), s
    return None
