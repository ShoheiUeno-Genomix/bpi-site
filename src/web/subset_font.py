# Rebuilds css/serif.woff2 (見出し: Noto Serif JP 600) and css/sans.woff2 (本文: Noto Sans JP 400-700)
# with only the characters the site uses. Run after gen_pages.py and seo.py.
import glob, re, html, os
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools import subset
chars = set()
for p in glob.glob('*.html') + glob.glob('tokyo/**/*.html', recursive=True) + glob.glob('../content/*.html'):
    t = open(p, encoding='utf-8').read()
    t = re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', t, flags=re.S)
    chars |= set(html.unescape(re.sub(r'<[^>]+>', ' ', t)))
chars |= set(chr(c) for c in range(0x20, 0x7f)) | set(chr(c) for c in range(0x3041, 0x3097)) | set(chr(c) for c in range(0x30a1, 0x30fb)) | set('ー・、。「」『』（）！？％〜…―／：　→＋×−')
def build(src, axis, out):
    f = TTFont(src)
    f = instancer.instantiateVariableFont(f, axis)
    o = subset.Options(); o.flavor = 'woff2'; o.layout_features = ['palt', 'kern', 'liga', 'vert']; o.name_IDs = ['*']
    s = subset.Subsetter(o); s.populate(text=''.join(chars)); s.subset(f)
    subset.save_font(f, out, o)
    print(out, os.path.getsize(out))
build('/home/claude/fonts/NotoSerifJP.ttf', {'wght': 600}, 'css/serif.woff2')
build('/home/claude/fonts/NotoSansJP.ttf', {'wght': 400}, 'css/sans-400.woff2')
build('/home/claude/fonts/NotoSansJP.ttf', {'wght': 700}, 'css/sans-700.woff2')
print(len(chars), 'chars')
