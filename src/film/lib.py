import json, mimetypes, os, re
APP='/tmp/bpi-pub/docs/app'; HERE='/home/claude/film'
def seed(edd='2027-07-10', onboarded=True, empty=False):
    k={"prof":{"name":"山田 太郎","age":"30-34","town":"三軒茶屋","office":"","partner":"あやさん","work":"kaisha","hosp":"other","edd":edd},
       "receipts":[{"id":"r1","d":"2026-12-10","kind":"医療費","place":"産婦人科（健診）","amt":7200,"img":""},{"id":"r2","d":"2026-12-10","kind":"交通費","place":"三軒茶屋→成城学園前","amt":580,"img":""}],
       "visits":[{"id":"v1","date":"2026-12-10","hosp":"病院","hb":"確認","size":"CRL 45mm","w":"","bp":"110/70","doc":"（見本）順調とのこと。次は4週間後。","memo":"","todos":[{"t":"次回の予約を入れる","done":True}],"imgs":[],"labs":[]}],
       "onboarded":True}
    if empty: k={}
    return k
def install(page, keys):
    def h(route):
        u=route.request.url; path=re.sub(r'[?#].*','',u.split('//',1)[1].split('/',1)[1] if '/' in u.split('//',1)[1] else '')
        J=lambda o: route.fulfill(status=200,content_type='application/json',body=json.dumps(o))
        if 'film.local' not in u:
            return route.abort()
        if path=='api/auth/config': return J({"ok":True,"mail":True})
        if path=='api/auth/me': return J({"ok":True,"user":True,"email":"taro@example.com","partnerConsent":True,"partnerCode":"AAAA-BBBB","twofa":False,"recoveryLeft":0,"hasPwRecovery":True,"emailOk":True})
        if path=='api/app/state' and route.request.method=='GET': return J({"ok":True,"keys":{k:{"at":1,"data":v} for k,v in keys.items()}})
        if path.startswith('api/'): return J({"ok":True})
        f = APP+'/index.html' if path in('','app') else (APP+'/'+path[4:] if path.startswith('app/') else HERE+'/'+path)
        if path=='film.html': f=HERE+'/film.html'
        if not os.path.isfile(f): return route.fulfill(status=404,body='')
        route.fulfill(status=200,content_type=mimetypes.guess_type(f)[0] or 'application/octet-stream',body=open(f,'rb').read())
    page.route('**/*',h)
