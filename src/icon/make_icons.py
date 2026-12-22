"""ホーム画面用アイコン（緑の背景に白字のBPI）を作る。文字の形は docs/img/favicon.svg と同じ。"""
import re, os, json, cairosvg
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'docs')
d = re.search(r' d="([^"]+)"', open(os.path.join(R, 'img/favicon.svg'), encoding='utf-8').read())[1]
def png(path, size, w):  # w＝文字の横幅（全体に対する割合）。角は端末側が丸めるので四角のまま
    s = w * 64 / 50
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" fill="#2E5547"/><g transform="translate(32 32) scale({s}) translate(-32 -32)"><path fill="#FFFFFF" d="{d}"/></g></svg>'
    cairosvg.svg2png(bytestring=svg.encode(), write_to=path, output_width=size, output_height=size)
for base, pre in ((R, '/icon/'), (os.path.join(R, 'app'), '/app/icon/')):
    o = os.path.join(base, 'icon'); os.makedirs(o, exist_ok=True)
    png(o + '/apple-touch-icon.png', 180, .72); png(o + '/icon-192.png', 192, .72); png(o + '/icon-512.png', 512, .72); png(o + '/maskable-512.png', 512, .60)
    m = {"name": "BirthPrep Intelligence", "short_name": "BPI", "lang": "ja", "start_url": "/", "scope": "/", "display": "browser",
         "background_color": "#2E5547", "theme_color": "#2E5547",
         "icons": [{"src": pre + "icon-192.png", "sizes": "192x192", "type": "image/png"}, {"src": pre + "icon-512.png", "sizes": "512x512", "type": "image/png"},
                   {"src": pre + "maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}]}
    open(o + '/manifest.json', 'w', encoding='utf-8').write(json.dumps(m, ensure_ascii=False, indent=1))
png(os.path.join(R, 'apple-touch-icon.png'), 180, .72)  # 決まった場所を直接見に来る端末用
