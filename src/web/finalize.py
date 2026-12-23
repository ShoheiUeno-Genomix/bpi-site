# 公開用に整える：リンクを拡張子なしの最終URLにそろえ（転送を減らす）、下の階層でも動く絶対パスにして docs/ へ書き出す
import glob, os, re, sys
OUT = sys.argv[1]
ATTR = r'(href|src|poster|data-src)="'
def page(m):
    a, u = m[1], m[2]
    if re.match(r'(https?:|mailto:|tel:|data:|#|/|javascript:|\$)', u) or not u: return m[0]
    p, sep, rest = re.match(r'([^?#]*)([?#]?)(.*)', u, re.S).groups()
    if p.endswith('.html'): p = '' if p == 'index.html' else p[:-5]
    elif p == './': p = ''
    return f'{a}="/{p}{sep}{rest}"'
def srcset(m):
    return 'srcset="' + ', '.join(x if re.match(r'(https?:|/|data:)', x) else '/' + x for x in re.split(r',\s*', m[1])) + '"'
n = 0
for f in glob.glob('*.html') + glob.glob('tokyo/**/*.html', recursive=True):
    s = open(f, encoding='utf-8').read()
    parts = re.split(r'(<script\b[^>]*>.*?</script>|<style>.*?</style>)', s, flags=re.S)
    for i, x in enumerate(parts):
        if x.startswith('<style'): continue
        if x.startswith('<script'):
            head, _, tail = x.partition('>'); parts[i] = re.sub(ATTR + r'([^"]*)"', page, head) + '>' + tail; continue
        parts[i] = re.sub(r'srcset="([^"]*)"', srcset, re.sub(ATTR + r'([^"]*)"', page, x))
    s = ''.join(parts)
    v = re.search(r'site\.css\?v=(\w+)', s)
    if v: s = s.replace('/js/site.js"', '/js/site.js?v=' + v[1] + '"')
    o = os.path.join(OUT, f); os.makedirs(os.path.dirname(o), exist_ok=True); open(o, 'w', encoding='utf-8').write(s); n += 1
print('finalized', n)
