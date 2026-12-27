# 区ごとのページの「担当地域の地図」。丁目の代表点（国土地理院）から、担当ごとのおおよその範囲を塗り分けたSVGを作る
import json, re
import numpy as np
from scipy.spatial import Voronoi
from shapely.geometry import shape, Polygon, box
from shapely.ops import unary_union
from shapely import affinity
SRC = '/home/claude/map/'
FILL = ['#DCE3D3', '#C3CFB4', '#A9BA94', '#EDEBDD', '#CFD8D2']
KAN = {c: i + 1 for i, c in enumerate('一二三四五六七八九')}

def match(name, cho, rules):
    """町名と丁目から担当を返す。'駒沢1〜2丁目' '池尻4丁目（1〜32番）' の書き方に対応"""
    for t, k in rules:
        b = re.sub(r'（.*?）', '', t); m = re.match(r'(.+?)(\d)(?:〜(\d))?丁目$', b)
        if m:
            if m[1] == name and cho and int(m[2]) <= cho <= int(m[3] or m[2]): return k
        elif b == name: return k

def svg(W, rules, sites):
    """sites: {担当: (町名, 丁目)} 総合支所のある丁目"""
    town = [t for t in json.load(open(SRC + f'town-{W.SLUG}.json')) if not t.get('koaza')]
    geo = shape(json.load(open(SRC + f's-{W.SLUG}.json'))['features'][0]['geometry']).simplify(.0002)
    kx = np.cos(np.radians(35.64)); S = getattr(W, 'MAP_S', 6600)
    f = lambda lng, lat: ((lng - 139.58) * kx * S, (35.69 - lat) * S)
    P, K, site = [], [], {}
    for t in town:
        m = re.match(r'(.+?)([一二三四五六七八九])?(?:丁目)?$', t['town']); nm, c = m[1], KAN.get(m[2])
        k = match(nm, c, rules)
        assert k, t['town']
        P.append(f(t['lng'], t['lat'])); K.append(k)
        for o, (a, b) in sites.items():
            if a == nm and b == c: site[o] = P[-1]
    ward = affinity.affine_transform(geo, [kx * S, 0, 0, -S, -139.58 * kx * S, 35.69 * S]).buffer(0)
    pts = np.array(P); far = np.array([[-5e3, -5e3], [5e3, -5e3], [-5e3, 5e3], [5e3, 5e3]])
    v = Voronoi(np.vstack([pts, far])); out = []
    x0, y0, x1, y1 = ward.bounds; lab = []
    for i, (k, o) in enumerate(W.OFFICES.items()):
        cells = [Polygon(v.vertices[v.regions[v.point_region[j]]]) for j in range(len(P)) if K[j] == k]
        g = unary_union([c.buffer(.05) for c in cells]).intersection(ward).simplify(.6)
        ps = [p for p in getattr(g, 'geoms', [g]) if p.area > 6]
        d = ''.join('M' + 'L'.join(f'{x-x0:.0f} {y-y0:.0f}' for x, y in p.exterior.coords) + 'Z' for p in ps)
        out.append(f'<path d="{d}" fill="{FILL[i]}" stroke="#F6F3EC" stroke-width="2.5" stroke-linejoin="round"/>')
        c = max(ps, key=lambda p: p.area).representative_point(); s = site[k]
        lab.append((o['n'], c.x - x0, c.y - y0, s[0] - x0, s[1] - y0))
    rim = ''.join('M' + 'L'.join(f'{x-x0:.0f} {y-y0:.0f}' for x, y in p.exterior.coords) + 'Z' for p in getattr(ward, 'geoms', [ward]) if p.area > 6)
    t = ''
    for n, cx, cy, sx, sy in lab:
        up = sy < cy
        t += f'<circle cx="{sx:.0f}" cy="{sy:.0f}" r="6" fill="#1F4A3A" stroke="#fff" stroke-width="2"/><text x="{sx:.0f}" y="{sy-14:.0f}" text-anchor="middle">{n}</text>'
    w, h = x1 - x0, y1 - y0
    return f'<svg class="wm" viewBox="-6 -6 {w+12:.0f} {h+12:.0f}" role="img" aria-label="{getattr(W, 'MAP_ARIA', W.NAME + 'の5つの総合支所と、担当する地域のおおよその範囲')}">{"".join(out)}<path d="{rim}" fill="none" stroke="#1F4A3A" stroke-width="2"/>{t}</svg>'
