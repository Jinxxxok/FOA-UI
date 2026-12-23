# FOA 지도 · 레이드 입구 표시 (초록 문) — 던전 입구(Portal.tga)와 같은 아치 틀, 안쪽은 초록 두 짝 문
#  python3 raid_door.py <출력 .tga>   (cairocffi · Pillow)
import sys, math, io
import cairocffi as cairo
from PIL import Image

S = 8                      # 64px 아이콘을 8배로 그려서 줄인다
W = 64 * S
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, W)
c = cairo.Context(surf)
c.scale(S, S)

def arch(x0, x1, ytop, ybot):
    cx, r = (x0 + x1) / 2, (x1 - x0) / 2
    cy = ytop + r
    c.new_path()
    c.move_to(x0, ybot)
    c.line_to(x0, cy)
    c.arc(cx, cy, r, math.pi, 2 * math.pi)
    c.line_to(x1, ybot)
    c.close_path()

GOLD = (235 / 255, 198 / 255, 124 / 255)
DARK = (22 / 255, 23 / 255, 18 / 255)

# 바깥 그림자 테두리 → 금 틀 → 안쪽 어두운 틈
arch(8.6, 55.4, 1.8, 58); c.set_source_rgb(*DARK); c.fill()
arch(10.0, 54.0, 3.2, 58); c.set_source_rgb(*GOLD); c.fill()
arch(12.6, 51.4, 5.8, 58); c.set_source_rgb(*DARK); c.fill()

# 문 (안쪽 아치)
x0, x1, yt, yb = 13.6, 50.4, 6.8, 57.5
arch(x0, x1, yt, yb)
g = cairo.LinearGradient(0, yt, 0, yb)
g.add_color_stop_rgb(0, 0.44, 0.90, 0.58)
g.add_color_stop_rgb(0.45, 0.20, 0.66, 0.38)
g.add_color_stop_rgb(1, 0.07, 0.36, 0.20)
c.set_source(g); c.fill_preserve()
c.save(); c.clip()
# 위쪽 은은한 빛
rg = cairo.RadialGradient(32, 16, 1, 32, 16, 20)
rg.add_color_stop_rgba(0, 0.80, 1.0, 0.82, 0.55)
rg.add_color_stop_rgba(1, 0.80, 1.0, 0.82, 0)
c.set_source(rg); c.paint()
# 널빤지 결 (세로)
c.set_line_width(0.9)
for x in (19.8, 25.9, 38.1, 44.2):
    c.set_source_rgba(0.02, 0.18, 0.08, 0.45)
    c.move_to(x, yt); c.line_to(x, yb); c.stroke()
# 쇠띠 (가로 두 줄) + 못
for y in (21.5, 45.5):
    c.set_source_rgba(0.04, 0.16, 0.09, 0.85)
    c.rectangle(x0, y - 1.5, x1 - x0, 3.0); c.fill()
    c.set_source_rgba(*GOLD, 0.85)
    c.rectangle(x0, y - 1.5, x1 - x0, 0.7); c.fill()
    for x in (16.8, 22.8, 28.6, 35.4, 41.2, 47.2):
        c.arc(x, y, 0.75, 0, 2 * math.pi); c.fill()
# 가운데 이음매
c.set_source_rgba(0.01, 0.10, 0.05, 0.95)
c.rectangle(31.3, yt, 1.4, yb - yt); c.fill()
c.restore()

# 고리 손잡이 두 개
for x in (28.9, 35.1):
    c.set_source_rgb(*DARK)
    c.arc(x, 33.5, 2.5, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*GOLD); c.set_line_width(1.1)
    c.arc(x, 33.5, 1.75, 0, 2 * math.pi); c.stroke()

# 문턱
c.set_source_rgb(*DARK); c.rectangle(8.6, 56.2, 46.8, 5.6); c.fill()
c.set_source_rgb(*GOLD); c.rectangle(9.8, 57.2, 44.4, 3.6); c.fill()
c.set_source_rgba(1, 1, 1, 0.25); c.rectangle(9.8, 57.2, 44.4, 0.9); c.fill()
# 꼭대기 장식
c.set_source_rgb(*DARK)
c.move_to(32, -0.2); c.line_to(35.0, 2.9); c.line_to(32, 6.0); c.line_to(29.0, 2.9); c.close_path(); c.fill()
c.set_source_rgb(1.0, 0.95, 0.70)
c.move_to(32, 0.9); c.line_to(34.0, 2.9); c.line_to(32, 4.9); c.line_to(30.0, 2.9); c.close_path(); c.fill()

buf = io.BytesIO(); surf.write_to_png(buf); buf.seek(0)
im = Image.open(buf).convert('RGBA').resize((64, 64), Image.LANCZOS)
out = sys.argv[1] if len(sys.argv) > 1 else 'RaidDoor.tga'
im.save(out)
bg = Image.new('RGBA', (64, 64), (20, 22, 28, 255)); bg.alpha_composite(im)
bg.resize((256, 256), Image.NEAREST).save('/tmp/raiddoor_view.png')
print('ok', out)
