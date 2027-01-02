"""Versions 4:5 des affiches 1 a 4, recomposees (1717x2146), pour publication Instagram 1080x1350"""
import sys,numpy as np
from PIL import Image
import build as b, posters as q
from posters import T,D,DR,B,LG,LINE,W,K,R
from playwright.sync_api import sync_playwright
b.H=2146; b.CSS=q.CSS.replace('font-size:27px','font-size:31px')
F="font-family:AR;font-stretch:62%;font-weight:800;letter-spacing:0"; A='font-size:46px;font-weight:700;letter-spacing:-.03em'
b.P=P={
'1_FRENCH-BIKER':dict(photo=1,dy=-154,layers=[
 ('photo originale','photo',None),
 ('titre FRENCH','html',T('FRENCH',84,206,1549,300,W,extra='letter-spacing:-.045em')),
 ('titre BIKER','html',T('BIKER',84,538,1549,396,W,extra='letter-spacing:-.045em')),
 ('pilote devant','cut',None),
 ('en-tete','html',LG('white',80,56,270)+D(700,66,'Yamaha MT-07<br>Bordeaux, France')+DR(1633,66,'01/05')),
 ('annotation Shark','html',LINE([(1072,1096),(1190,1191),(1633,1191)],R)+DR(1633,1124,'Shark','m',K,A))]),
'2_BORDEAUX':dict(photo=2,dy=-300,layers=[
 ('photo originale','photo',None),
 ('cadre','html',f'<div style="left:100px;top:890px;width:1517px;height:810px;border:5px solid {W}"></div>'),
 ('pilote devant','cut',None),
 ('titre BORDEAUX','blur',T('BORDEAUX',150,1306,1385,278,W,extra='letter-spacing:-.05em')),
 ('infos cadre','html',D(150,1614,'Corvuxx')+D(858,1614,'Yamaha MT-07')+DR(1567,1614,'France')),
 ('en-tete','html',LG('ink',100,78,320)+DR(1617,90,'44.8378° N<br>0.5792° W','m',K)),
 ('pied','html',B(100,2010,1517,3,W)+B(100,2004,190,9,R)+D(100,2034,'02/05')+DR(1617,2034,'frenchbiker'))]),
'3_CORVUXX':dict(photo=3,dy=-310,layers=[
 ('photo originale','photo',None),
 ('logo CORVUXX','html',LG('ink',96,100,1540)),
 ('pilote et moto devant','cut',None),
 ('en-tete','html',D(760,42,'frenchbiker','m',K)+DR(1617,42,'03/05','m',K)),
 ('bloc moto','html',B(1178,1958,9,142,R)+T('MT-07',1216,1958,401,92,W,extra='letter-spacing:-.05em')+D(1214,2064,'Yamaha')+DR(1617,2064,'Bordeaux'))]),
'4_MT-07':dict(photo=4,dy=-430,layers=[
 ('photo originale','photo',None),('papier','paper',(270,1210)),
 ('lettres MT','band',T('MT',60,330,520,820,R,'t',F)),('lettres 07','band',T('07',1066,330,591,820,R,'t',F)),
 ('pilote et moto devant','cut',None),
 ('en-tete','html',LG('ink',60,66,370)+D(1066,92,'Yamaha<br>Bordeaux, France','m',K)+DR(1657,92,'04/05','m',K)),
 ('annotation Alpinestars','html',LINE([(1016,1682),(1255,1332),(1657,1332)],R)+DR(1657,1264,'Alpinestars','m',K,A)),
 ('nuancier','html',B(1597,1810,60,80,K)+B(1597,1890,60,80,R)+B(1597,1970,60,80,'#e8d9a8'))]),
}
cut0=b.cut
b.cut=lambda i:[a[-DY:-DY+b.H] for a in cut0(i)]
with sync_playwright() as s:
    pg=s.chromium.launch(executable_path='/opt/pw-browsers/chromium').new_page(viewport=dict(width=b.W,height=b.H))
    for n in P:
        if n[0] not in sys.argv[1:]: continue
        DY=P[n]['dy']; import os; keep=Image.open(f'out/CORVUXX_{n}.png').copy()
        im,_=b.build(pg,n); keep.save(f'out/CORVUXX_{n}.png')     # build() writes there: restore the 2:3 version
        im.save(f'ig/hd_{n}.png'); im.resize((1080,1350),Image.LANCZOS).save(f'ig/CORVUXX_{n}_IG.png')
