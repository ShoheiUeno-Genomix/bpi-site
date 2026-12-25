# 港区の病院・区のイラスト（既存の線画に合わせた自作SVG）→ webp
import subprocess
from PIL import Image
G,L,B='#5B7B33','#1C2414','#F1F3F0'
def tree(x,y,s=1):
    return f'<g transform="translate({x} {y}) scale({s})"><path d="M0 62V104" stroke-width="{10/s:.1f}"/><path d="M-20 74c-24 0-32-34-10-46-4-34 56-34 52 0 22 12 14 46-10 46-10 10-24 8-32 0z" fill="{G}" transform="translate(4 -6)"/><path d="M0 50V78"/></g>'
def bld(x,y,w,h,cols,rows,f='#fff',top=0,ww=20,wh=24):
    s=f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{f}"/>'
    if top: s+=f'<rect x="{x}" y="{y}" width="{w}" height="{top}" fill="{G}"/>'
    gx=(w-cols*ww)/(cols+1); gy=(h-top-rows*wh)/(rows+1)
    for r in range(rows):
        for c in range(cols): s+=f'<rect x="{x+gx+c*(ww+gx):.0f}" y="{y+top+gy+r*(wh+gy):.0f}" width="{ww}" height="{wh}" fill="{B if f=="#fff" else "#fff"}" stroke-width="4"/>'
    return s
wave=lambda x,y:f'<path d="M{x} {y}c12-12 24 8 40 0s24-6 36 0" fill="none"/>'
P={}
# 区：運河と橋とまち
tower=lambda x:f'<path d="M{x-13} 470V212h26v258z" fill="{G}"/><path d="M{x-13} 262h26"/>'
P['h-minato']=(bld(196,176,96,226,3,5,top=26)+bld(306,112,84,290,2,7)+bld(404,222,104,180,3,4,f=G)+bld(858,150,92,252,2,6)+bld(964,204,110,198,3,4,top=24)
 +tree(556,300,.95)+tree(812,300,.9)+tree(1112,300,.95)+f'<path d="M160 402H1144" />'
 +f'<path d="M150 470H1130" stroke-width="16"/><path d="M150 470H1130" stroke="#fff" stroke-width="5"/>'
 +'<path d="M150 440Q270 400 396 222Q640 560 884 222Q1010 400 1130 440" fill="none" stroke-width="5"/>'
 +''.join(f'<path d="M{x} {y}V466" stroke-width="4"/>' for x,y in[(456,300),(516,350),(576,380),(640,390),(704,380),(764,350),(824,300),(336,304),(276,366),(944,304),(1004,366)])
 +tower(396)+tower(884)+'<path d="M383 478v66h26v-66M871 478v66h26v-66" fill="#fff"/>'
 +'<path d="M560 556h190l-26 48H590z" fill="#fff"/><path d="M604 556v-34h84v34" fill="'+G+'"/><path d="M646 522v-26"/>'
 +wave(222,560)+wave(300,612)+wave(470,628)+wave(790,632)+wave(960,570)+wave(1050,618))
# 愛育：ベビーベッドとピアノ（毎月のコンサート）
P['h-10117']=(f'<path d="M196 566V250c0-22 14-34 36-34h330c70 0 60 84 116 104 44 16 62 34 62 74v44H196z" fill="{G}"/><path d="M232 216 604 118l40 16-70 86" fill="#fff"/><path d="M560 126l-14 88" />'
 f'<path d="M196 438h544v52H196z" fill="#fff"/>'+''.join(f'<path d="M{x} 438v52" stroke-width="4"/>' for x in range(236,740,36))+''.join(f'<rect x="{x}" y="438" width="14" height="28" fill="{L}" stroke="none"/>' for x in (229,265,337,373,409,481,517,589,625,661))
 +'<path d="M226 490v92M706 490v92" stroke-width="14"/>'
 +f'<path d="M806 338h270l-22 116H828z" fill="#fff"/><path d="M838 400q50-46 104-14 60-20 104 14l-8 54H846z" fill="{G}"/><circle cx="886" cy="380" r="26" fill="#fff"/><path d="M842 454v72M1040 454v72M822 526h240"/><circle cx="846" cy="560" r="18" fill="#fff"/><circle cx="1036" cy="560" r="18" fill="#fff"/><path d="M846 526v16M1036 526v16"/>'
 +f'<path d="M846 236v-60l46-12v58M968 200v-52" /><ellipse cx="832" cy="238" rx="16" ry="12" fill="{L}"/><ellipse cx="878" cy="224" rx="16" ry="12" fill="{L}"/><ellipse cx="954" cy="202" rx="16" ry="12" fill="{L}"/>')
# 山王バース：産後のディナー
P['h-11189']=(f'<path d="M170 540h940M230 540v70M1050 540v70"/><ellipse cx="640" cy="508" rx="270" ry="34" fill="#fff"/><path d="M430 496c0-150 90-226 210-226s210 76 210 226z" fill="{G}"/><circle cx="640" cy="248" r="22" fill="#fff"/><path d="M486 460c10-70 44-114 90-134" stroke="#fff" fill="none"/>'
 '<path d="M300 540V380M276 300v52q0 28 24 28t24-28v-52M300 300v80" fill="none"/><path d="M980 540V300q36 30 36 92v30h-36" fill="#fff"/>'
 +f'<path d="M1050 540V372h-34M1050 372h34" fill="none" opacity="0"/><path d="M174 506h72l-8-90h-56z" fill="#fff"/><path d="M210 416V330" /><path d="M210 352q-46-4-52-46 48 0 52 46zM210 336q46-4 52-52-48 4-52 52z" fill="{G}"/><circle cx="210" cy="302" r="0"/><path d="M600 214q-18-26 0-48t0-44M680 214q-18-26 0-48t0-44" fill="none"/>')
# 山王病院：ホテルのような個室
P['h-10436']=(f'<path d="M150 576h980"/><rect x="196" y="116" width="250" height="250" fill="#fff"/><path d="M321 116v250M196 240h250"/><path d="M196 116h64q0 160-64 250zM446 116h-64q0 160 64 250z" fill="{G}"/><path d="M176 116h290" stroke-width="12"/>'
 f'<path d="M520 356q0-60 56-60h230q56 0 56 60v64H520z" fill="{G}"/><path d="M548 420h286v86H548z" fill="#fff"/><path d="M548 462h286" stroke-width="4"/><path d="M476 420q0-32 36-32t36 32v116h-72zM834 420q0-32 36-32t36 32v116h-72z" fill="#fff"/><path d="M548 506h286v30H548z" fill="{G}"/><path d="M500 536v40M882 536v40"/>'
 f'<path d="M1020 576V250M970 576h100"/><path d="M976 250l22-96h44l22 96z" fill="{G}"/><path d="M620 340h86v80h-86z" fill="#fff" transform="rotate(-9 663 380)"/>')
# 虎の門：駅前の高層の病院
P['h-10542']=(bld(486,92,240,480,5,9,top=34,ww=26,wh=28)+'<rect x="566" y="492" width="80" height="80" fill="#fff"/><path d="M606 492v80"/>'
 +f'<path d="M546 492h120l-12-30h-96z" fill="{G}"/><path d="M590 48h32v44h-32z" fill="#fff"/>'+bld(300,300,170,272,4,5)+bld(742,232,150,340,3,7,f=G)+tree(238,470,1.05)+tree(952,470,1.05)+tree(1060,480,.95)+'<path d="M150 576h980"/>'
 +'<path d="M160 624h70M290 624h70M420 624h70M550 624h70M680 624h70M810 624h70M940 624h70M1070 624h50" stroke-width="7"/>')
# 慈恵：母子の部屋（大人のベッドと赤ちゃんのベッド）
P['h-10822']=(f'<path d="M140 580h1000"/><path d="M190 580V250M700 580V400" stroke-width="12"/><path d="M190 440h510v80H190z" fill="#fff"/><path d="M340 408h326q34 0 34 34v44H340z" fill="{G}"/><path d="M206 440q-4-62 46-62h58q34 0 34 62z" fill="#fff"/>'
 f'<path d="M786 340h270l-24 104H810z" fill="#fff"/><path d="M820 400q50-42 100-14 60-18 104 14l-8 44H826z" fill="{G}"/><circle cx="866" cy="384" r="24" fill="#fff"/><path d="M820 444v84M1022 444v84M800 528h242"/><circle cx="824" cy="560" r="17" fill="#fff"/><circle cx="1018" cy="560" r="17" fill="#fff"/><path d="M824 528v14M1018 528v14"/>'
 f'<rect x="430" y="112" width="230" height="170" fill="#fff"/><path d="M470 210h36l18-46 26 84 20-56 14 18h40" fill="none"/><path d="M545 282v60M500 342h90"/><path d="M880 130q-32-40-60-6-22 32 60 90 82-58 60-90-28-34-60 6z" fill="{G}"/><path d="M984 190q-20-24-37-4-14 20 37 56 51-36 37-56-17-20-37 4z" fill="#fff"/>')
# 済生会：オンラインのマタニティクラス
P['h-10076']=(f'<path d="M150 566h980"/><rect x="250" y="130" width="560" height="360" rx="20" fill="#fff"/><path d="M286 166h488v288H286z" fill="{B}"/><path d="M430 490h200l24 76H406z" fill="{G}"/>'
 f'<circle cx="440" cy="260" r="42" fill="#fff"/><path d="M398 256q-2-54 42-54t42 54q-24 0-34-22-16 22-50 22z" fill="{L}"/><path d="M360 454q0-120 80-120t80 120z" fill="{G}"/>'
 f'<path d="M560 206h176v110H560z" fill="#fff"/><path d="M590 240h116M590 268h116M590 296h70" stroke-width="5"/><path d="M560 346h176v76H560z" fill="{G}"/><circle cx="604" cy="384" r="16" fill="#fff"/><path d="M640 384h66" stroke="#fff"/>'
 f'<path d="M890 566V436h120v130z" fill="{G}"/><path d="M1010 460q56-4 56 40t-56 40" fill="none"/><path d="M920 408q-14-22 0-42t0-38M972 408q-14-22 0-42t0-38" fill="none"/>')
for n,s in P.items():
    open(n+'.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 720" width="1280" height="720"><rect width="1280" height="720" fill="{B}"/><g stroke="{L}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round" fill="none">{s}</g></svg>')
    subprocess.run(['rsvg-convert',n+'.svg','-o',n+'.png'],check=True)
    Image.open(n+'.png').convert('RGB').save(f'/home/claude/bpi-site/web/img/{n}.webp',quality=84)
W=Image.new('RGB',(1290,1090),'white')
for i,n in enumerate(P): W.paste(Image.open(n+'.png').convert('RGB').resize((640,360)).resize((426,240)) if 0 else Image.open(n+'.png').convert('RGB').resize((426,240)),((i%3)*430,(i//3)*244))
W.crop((0,0,1290,732)).save('sheet.jpg')
