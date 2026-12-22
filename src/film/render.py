import sys,subprocess; sys.path.insert(0,'/home/claude/film')
from lib import *
from playwright.sync_api import sync_playwright
DUR=50.0; FPS=30
stills=[float(x) for x in sys.argv[1].split(',')] if len(sys.argv)>1 else None
with sync_playwright() as p:
    b=p.chromium.launch(args=['--force-color-profile=srgb']); pg=b.new_page(viewport={'width':1920,'height':1080}); install(pg,{})
    pg.on('console',lambda m:print('C',m.text) if 'NO' in m.text or m.type=='error' else None); pg.on('pageerror',lambda e:print('ERR',e))
    pg.goto('http://film.local/film.html'); pg.wait_for_timeout(2500); pg.evaluate('setup()')
    if stills:
        n=0
        for s in stills:
            while n/FPS<=s: pg.evaluate(f'R({n/FPS})'); n+=(1 if len(stills)<4 else 3)
            pg.wait_for_timeout(60); pg.screenshot(path=f'/tmp/st_{s}.jpg',type='jpeg',quality=85)
    else:
        ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-framerate',str(FPS),'-c:v','mjpeg','-i','-','-c:v','libx264','-crf','17','-preset','fast','-pix_fmt','yuv420p','howto_silent.tmp.mp4'],stdin=subprocess.PIPE)
        for n in range(int(DUR*FPS)):
            pg.evaluate(f'new Promise(r=>{{R({n/FPS});requestAnimationFrame(()=>r())}})'); ff.stdin.write(pg.screenshot(type='jpeg',quality=92))
            if n%150==0: print(n,flush=True)
        ff.stdin.close(); assert ff.wait()==0; os.rename('howto_silent.tmp.mp4','howto_silent.mp4')
    b.close()
