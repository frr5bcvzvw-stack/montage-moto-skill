"""Lettres CORVUXX decoupees dans la reference ; M T - 7 B Y dessinees dans la meme grille."""
import cv2,numpy as np,re
U="/root/.claude/uploads/4fdde100-0d81-5fa0-87f8-8045b20a6c1c/"
Y0=130; H=640; K=4   # grille de la reference (y 130..770), surechantillonnage
P={
'T':(250,["M5,212 Q55,290 125,287 Q190,284 240,218 Q216,268 226,300 Q228,306 244,314 Q222,320 212,345 L204,378 Q192,336 149,333 L149,392 Q150,399 163,404 Q150,409 149,418 L149,478 Q150,488 170,496 Q134,522 124,612 Q114,522 78,496 Q99,488 100,478 L100,418 Q99,409 87,404 Q100,399 100,392 L100,333 Q58,336 46,345 L38,384 Q34,338 6,314 Q24,306 26,296 Q28,262 5,212Z"]),
'M':(290,["M6,203 Q40,268 92,290 L146,392 L198,290 Q252,268 286,192 Q257,262 258,298 Q259,305 273,311 Q258,317 257,328 L257,392 Q258,399 270,404 Q258,409 257,416 L257,478 Q258,488 278,495 Q222,520 212,606 L210,372 L146,512 L82,372 L82,606 Q72,522 12,495 Q33,488 34,478 L34,416 Q33,409 21,404 Q33,399 34,392 L34,328 Q33,317 18,311 Q34,304 35,288 Q28,250 6,203Z"]),
'-':(140,["M0,398 Q34,391 44,366 Q48,377 58,377 L84,377 Q92,377 97,362 Q106,390 140,394 Q106,403 97,430 Q92,420 84,420 L58,420 Q48,420 44,434 Q34,405 0,398Z"]),
'7':(232,["M6,203 Q46,288 120,287 Q184,286 230,236 Q212,300 176,372 Q176,382 190,388 Q166,396 157,418 Q132,490 104,692 Q84,560 98,486 Q108,430 152,334 L74,334 Q46,338 36,352 L28,392 Q26,338 4,316 Q24,308 26,294 Q28,258 6,203Z"]),
'B':(178,["M25,211 Q85,295 172,285 Q152,302 153,345 Q154,352 164,358 Q136,370 118,394 Q150,412 154,436 Q155,444 170,450 Q154,457 154,470 Q154,488 176,497 Q104,516 84,606 Q72,522 0,495 Q18,488 20,476 L20,418 Q20,410 8,403 Q20,398 20,388 L20,306 Q18,297 0,291 Q34,284 38,270 Q38,246 25,211Z","M62,297 L111,317 L111,350 L62,380Z","M62,412 L106,436 L106,480 L84,500 L62,484Z"]),
'Y':(246,["M0,299 Q50,284 80,216 Q62,272 72,296 Q62,304 66,326 L112,412 L154,326 Q158,300 142,291 Q196,270 244,202 Q212,262 198,326 Q197,336 209,342 Q194,346 186,358 L139,446 Q138,456 150,463 Q138,469 137,482 Q134,600 114,694 Q94,600 89,482 Q88,470 73,466 Q87,458 86,446 L34,350 Q20,308 0,299Z"]),
}
def poly(d):
    t=re.findall(r'[MLQZ]|-?\d+\.?\d*',d); i=0; pts=[]; 
    while i<len(t):
        c=t[i]
        if c in'ML': pts.append((float(t[i+1]),float(t[i+2]))); i+=3
        elif c=='Q':
            a=np.array(pts[-1]); b=np.array([float(t[i+1]),float(t[i+2])]); e=np.array([float(t[i+3]),float(t[i+4])])
            for u in np.linspace(0,1,25)[1:]: pts.append(tuple((1-u)**2*a+2*u*(1-u)*b+u*u*e))
            i+=5
        else: i+=1
    return np.array(pts)
PAD=12
def load():
    """dict char -> masque float haute def (echelle K)"""
    G={}
    for ch,(w,ds) in P.items():
        m=np.zeros((H*K,(w+2*PAD)*K),np.uint8)
        q=[np.round((poly(d)+[PAD,-Y0])*K*16).astype(np.int32) for d in ds]
        cv2.fillPoly(m,q,255,cv2.LINE_AA,4)
        m=cv2.GaussianBlur(m,(0,0),3.2); m=np.clip((m.astype(np.float32)-127)*3+127,0,255)/255
        G[ch]=m
    g=cv2.imread(U+"d734b698-image.png",0)
    n,l,s,c=cv2.connectedComponentsWithStats((g>110).astype(np.uint8),connectivity=8)
    ids=sorted([i for i in range(1,n) if s[i,4]>1000],key=lambda i:c[i,0])
    R=[]
    for i in ids:
        x,w=s[i,0],s[i,2]
        keep=cv2.dilate((l==i).astype(np.uint8),np.ones((5,5)))
        a=np.pad(np.where(keep,g,0),((0,0),(PAD,PAD)))[Y0:Y0+H,x:x+w+2*PAD]
        m=cv2.resize(a,None,fx=K,fy=K,interpolation=cv2.INTER_CUBIC).astype(np.float32)
        m=np.clip((cv2.GaussianBlur(m,(0,0),2.5)-127)*3+127,0,255)/255
        R.append((int(x),int(w),m))
    for k,ch in enumerate("CORVU"): G[ch]=R[k][2]
    G['X1'],G['X2']=R[5][2],R[6][2]; G['0']=G['O']
    return G,R
def layout1():
    """ligne 1 : position x (grille ref) de chaque signe"""
    seq=[('M',0),('T',290),('-',548),('0',698),('7',920),('B',1210),('Y',1396)]
    return seq
if __name__=="__main__":
    G,R=load()
    c=np.zeros((1300*2,1620*2),np.float32)
    def put(m,x,y):
        m=cv2.resize(m,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA); h,w=m.shape
        x=int(x*2);y=int(y*2); c[y:y+h,x:x+w]=np.maximum(c[y:y+h,x:x+w],m[:c.shape[0]-y,:c.shape[1]-x])
    for ch,x in layout1(): put(G[ch],x+10,0)
    for x,w,m in R: put(m,x-PAD,600)
    cv2.imwrite("g.png",cv2.resize(c*255,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
