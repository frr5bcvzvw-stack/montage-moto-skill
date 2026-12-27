import cv2,json,numpy as np
L=json.load(open('s/lyrics2.json')); SH=[(0,'w/matte.mkv',1.0),(656,'w/ms2.mkv',1.30),(1307,'w/ms3.mkv',1.0),(1946,'w/ms4.mkv',1.0),(2556,)]
E=[]
for k in range(4):
    mc=cv2.VideoCapture(SH[k][1]); z=SH[k][2]*1.055
    y0=int(((110-97)/z+97)/.75); y1=int(((300-97)/z+97)/.75)
    for _ in range(SH[k+1][0]-SH[k][0]):
        ok,m=mc.read(); assert ok
        r=m[y0:y1,300:1500,0]>128; col=np.where(r.mean(0)>.12)[0]
        # keep the helmet's own run of columns
        g=np.split(col,np.where(np.diff(col)>6)[0]+1); g=max(g,key=len)
        E.append([((v+300)*.75-720)*z+720 for v in (g[0],g[-1])])
E=np.array(E); out=[]
for k,l in enumerate(L):
    a=max(0,int((l['t']-4)*120)); b=int((L[k+1]['t']-4)*120) if k+1<len(L) else 2556
    e=[np.percentile(E[a:b,0],20),np.percentile(E[a:b,1],75)]; out.append(e); print(k,np.round(e))
json.dump(out,open('w/edges2.json','w'))
