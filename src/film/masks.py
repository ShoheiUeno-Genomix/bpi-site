import numpy as np,cv2,onnxruntime as ort
P={'desk':'/home/claude/bpi-site/web/img/before.jpg','couple':'/home/claude/bpi-site/web/img/after.jpg','hold':'/home/claude/bpi-site/fvb2-hold.jpg','lift':'/home/claude/bpi-site/fvb1-lift.jpg','street':'/home/claude/bpi-site/fvb3-street.jpg'}
sg=ort.InferenceSession('human.onnx'); md=ort.InferenceSession('midas.onnx')
for n,f in P.items():
    im=cv2.imread(f)[2:-2,2:-2]; im=cv2.resize(im,(2208,1242),interpolation=cv2.INTER_LANCZOS4); im=cv2.addWeighted(im,1.25,cv2.GaussianBlur(im,(0,0),2),-.25,0)
    r=cv2.cvtColor(im,cv2.COLOR_BGR2RGB).astype(np.float32)/255
    x=(cv2.resize(r,(1024,1024))-.5).transpose(2,0,1)[None]; m=sg.run(None,{sg.get_inputs()[0].name:x})[0][0,0]; m=(m-m.min())/(m.max()-m.min())
    x=((cv2.resize(r,(384,384),interpolation=cv2.INTER_CUBIC)-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype(np.float32)
    d=md.run(None,{md.get_inputs()[0].name:x})[0].squeeze(); d=(d-d.min())/(d.max()-d.min())
    M=cv2.resize(m,(2208,1242)); Dp=cv2.resize(d,(2208,1242),interpolation=cv2.INTER_CUBIC)
    cv2.imwrite(n+'.png',im); cv2.imwrite(n+'_m.png',(M*255).clip(0,255).astype(np.uint8)); cv2.imwrite(n+'_d.png',(Dp*255).clip(0,255).astype(np.uint8))
S=np.zeros((5*300,3*534,3),np.uint8)
for i,n in enumerate(P):
    for j,s in enumerate(('','_m','_d')): S[i*300:i*300+300,j*534:j*534+534]=cv2.resize(cv2.imread(n+s+'.png'),(534,300))
cv2.imwrite('/tmp/m.jpg',S)
