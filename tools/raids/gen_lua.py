#!/usr/bin/env python3
"""raid_bosses.json → FOA_UI/RaidBossData.lua (ns.RaidBossData, 공대장 도구 · 공략 저널 · 보스 툴팁용)
사용: python3 -I gen_lua.py raid_bosses.json ../../FOA_UI/RaidBossData.lua
"""
import json, os, re, sys

# 한국어 이름 (names_ko.txt · 포에버 게임 자료 한국어판) — 영어 이름은 en/name 에 그대로 두고 ko 를 더함
NAMES, SID, NPCID, BOSS, DISP = {}, {}, {}, {}, {}
for line in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "names_ko.txt"), encoding="utf-8"):
    line = line.rstrip("\n")
    if not line or (line.startswith("#") and not line.startswith("#npc ")): continue
    if line.startswith("#npc "):
        en, nid = line[5:].split("|"); NPCID[en] = int(nid); continue
    p = line.split("|")
    if line.startswith("@"):
        BOSS[p[0][1:]] = {"ko": p[1], "enc": p[2] or None, "encID": int(p[3]) if len(p) > 3 and p[3] else None}; continue
    if line.startswith("="):
        DISP[p[0][1:]] = p[1]; continue
    NAMES[p[0]] = p[1].lstrip("*")
    if len(p) > 2 and p[2]: SID[p[0]] = int(p[2])
ORDER = sorted(NAMES, key=len, reverse=True)
RX = re.compile("|".join("(?<![A-Za-z'])" + re.escape(n) + "(?![A-Za-z])" for n in ORDER))
LEFT = set()
def Batchim(ch):  # 받침: 0 없음 · 8 ㄹ · 그 밖 있음
    c = ord(ch) - 0xAC00
    if not (0 <= c < 11172): return None
    return c % 28
PAIRS = (("으로", "로"), ("과", "와"), ("을", "를"), ("은", "는"), ("이 ", "가 "))
def Particle(word, rest):
    # 영어 이름 뒤에 붙은 조사를 한국어 이름에 맞게 (영어 읽기 기준으로 붙였던 것)
    b = Batchim(word[-1]) if word else None
    if b is None: return rest
    for hard, soft in PAIRS:
        for cur in (hard, soft):
            if rest.startswith(cur):
                if hard == "으로": want = soft if b in (0, 8) else hard
                else: want = soft if b == 0 else hard
                return want + rest[len(cur):]
    return rest
def T(s):
    if not isinstance(s, str): return s
    parts, last = [], 0
    for m in RX.finditer(s):
        parts.append(s[last:m.start()])
        ko = NAMES[m.group(0)]
        parts.append(ko)
        last = m.end()
        tail = s[last:last + 3]
        fixed = Particle(ko, tail)
        if fixed != tail:
            parts.append(fixed); last += len(tail)
    parts.append(s[last:])
    out = "".join(parts)
    for w in re.findall(r"[A-Z][A-Za-z'\-]+(?: [A-Za-z'\-]+)*", out):
        if w not in NPCID and w not in ("FOA",): LEFT.add(w)
    return out
def KoName(en):
    if en in NAMES: return NAMES[en]
    if en in NPCID: return None
    return T(en)
def Sid(en):
    if en in SID: return SID[en]
    for part in re.split(r" / | \+ ", en):
        if part in SID: return SID[part]

ALIAS = {  # 같은 전투에 나오는 다른 NPC (툴팁 · 보스 알아보기)
    "battalion": [263564, 250080], "council": [250082, 250083, 250084, 263142, 263143], "ravus": [259906],
    "wildking": [256466], "sylvestris": [250071],
}

def lua(v, ind=0):
    if v is None: return "nil"
    if isinstance(v, bool): return "true" if v else "false"
    if isinstance(v, (int, float)): return repr(v)
    if isinstance(v, str): return '"' + v.replace("\\", "\\\\").replace('"', '\\"') + '"'
    if isinstance(v, list): return "{ " + ", ".join(lua(x) for x in v) + " }"
    if isinstance(v, dict): return "{ " + ", ".join("%s = %s" % (k, lua(x)) for k, x in v.items()) + " }"
    raise TypeError(v)

def tag(b, m):
    name, what, tgt = m["name"], m.get("what", ""), m.get("target", "")
    if any(d["what"].split(" / ")[0] in name or name in d["what"] for d in b.get("dispels", [])): return "disp"
    if any(i in name for i in b.get("interrupts", [])): return "int"
    if "탱커" in tgt: return "tank"
    if any(w in what for w in ("즉사", "죽음", "폭발", "전멸")): return "risk"
    if "쫄" in what or name in ("Adds", "Foglurker", "Force of Nature"): return "add"
    return "all"

src = json.load(open(sys.argv[1], encoding="utf-8"))
out = []
out.append("-- FOA UI · 포에버 공격대 우두머리 공략 자료 (공대장 도구 · 공략 저널 · 보스 툴팁)")
out.append("-- 만든 곳: tools/raids/build_raid_bosses.py → raid_bosses.json → gen_lua.py (손으로 고치지 말 것)")
out.append("-- 기준: %s 공개 공략 · 핫픽스 반영 (체력 · 시간 값은 실제 기록으로 보정 필요)" % src["asOf"])
out.append("-- 한국어 이름: 포에버 게임 자료(DB2) 한국어판 (wago.tools wowf 1.60.1.71542 · names_ko.txt) · ko = 보이는 이름 · enc = 전투 이름 · sid = 기술 주문 번호(게임 언어 이름 · 툴팁) · en/name = 영어")
out.append("local _, ns = ...")
out.append("ns.RaidBossData = {")
out.append("\tasOf = %s," % lua(src["asOf"]))
out.append("\ttier = %s," % lua(src["tierTokens"]["slots"]))
out.append("\traids = {")
for r in src["raids"]:
    out.append("\t\t{ key = %s, ko = %s, en = %s, size = %s, layout = %s, bosses = {" % (lua(r["key"]), lua(r["ko"]), lua(r["en"]), lua(r["size"]), lua(T(r.get("layout")))))
    for b in r["bosses"]:
        d = {"key": b["key"], "en": b["en"], "npc": b["npc"]}
        bk = BOSS.get(b["key"]) or {}
        if bk.get("ko"): d["ko"] = bk["ko"]
        if bk.get("enc"): d["enc"] = bk["enc"]
        if b.get("encounterID") or bk.get("encID"): d["encID"] = b.get("encounterID") or bk["encID"]
        if ALIAS.get(b["key"]): d["npcs"] = ALIAS[b["key"]]
        for k in ("wing", "order", "tanks", "healers", "tierToken", "health"):
            if b.get(k) is not None: d[k if k != "tierToken" else "tier"] = b[k]
        if b.get("phases"): d["phases"] = [{"at": p.get("at"), "what": T(p["what"])} if p.get("at") is not None else {"what": T(p["what"])} for p in b["phases"]]
        if b.get("mechanics"):
            d["mech"] = []
            for m in b["mechanics"]:
                e = {"name": m["name"], "what": T(m["what"]), "tag": tag(b, m)}
                k = KoName(m["name"])
                if k and k != m["name"]: e["ko"] = k
                if Sid(m["name"]): e["sid"] = Sid(m["name"])
                if m["name"] in NPCID: e["npc"] = NPCID[m["name"]]
                if m.get("target"): e["target"] = T(m["target"])
                d["mech"].append(e)
        if b.get("calls"): d["calls"] = [T(c) for c in b["calls"]]
        if b.get("dispels"): d["dispels"] = [{"what": T(x["what"]), "type": DISP.get(x["type"], x["type"])} for x in b["dispels"]]
        if b.get("interrupts"): d["interrupts"] = [T(x) for x in b["interrupts"]]
        if b.get("tankSwap"): d["swap"] = [{k: (T(v) if k == "debuff" else v) for k, v in sw.items()} for sw in b["tankSwap"]]
        out.append("\t\t\t" + lua(d) + ",")
    out.append("\t\t} },")
out.append("\t},")
out.append("}")
open(sys.argv[2], "w", encoding="utf-8").write("\n".join(out) + "\n")
print("ok", sum(len(r["bosses"]) for r in src["raids"]))
if LEFT: print("영어로 남은 말:", sorted(LEFT))
