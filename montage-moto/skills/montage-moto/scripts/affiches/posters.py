# posters: each is an ordered list of (layer name, kind, payload)
CSS='''@font-face{font-family:AR;src:url(ar.woff2);font-weight:100 900;font-stretch:62% 125%}
@font-face{font-family:IT;src:url(it.woff2);font-weight:100 900}
*{margin:0;box-sizing:border-box}html,body{width:1717px;height:2576px;overflow:hidden;background:transparent}
div,img,svg{position:absolute;white-space:nowrap}
.t{font-family:IT;font-weight:800;line-height:1}
.m{font-family:IT;font-weight:600;font-size:27px;line-height:1.32;letter-spacing:-.005em}
.x{font-family:AR;font-stretch:125%;font-weight:700;font-size:23px;line-height:1.45;letter-spacing:.02em}
'''
W='#f6f5f3';K='#111112';R='#c41422'
# fit: data-fit="x,y,w,h" stretches the ink box of the text exactly to that box
def T(txt,x,y,w,h,col,font='t',extra=''):
    return f'<div class="{font}" data-fit="{x},{y},{w},{h}" style="left:0;top:0;font-size:400px;color:{col};{extra}">{txt}</div>'
def D(x,y,txt,cls='m',col=W,extra=''): return f'<div class="{cls}" style="left:{x}px;top:{y}px;color:{col};{extra}">{txt}</div>'
def DR(r,y,txt,cls='m',col=W,extra=''): return f'<div class="{cls}" style="right:{1717-r}px;top:{y}px;text-align:right;color:{col};{extra}">{txt}</div>'
def B(x,y,w,h,col): return f'<div style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{col}"></div>'
def LG(c,x,y,w): return f'<img src="logo_{c}.png" style="left:{x}px;top:{y}px;width:{w}px">'
def LINE(pts,col,w=3,dot=True):
    p=' '.join(f'{a},{b}' for a,b in pts); a,b=pts[0]
    return f'<svg width="1717" height="2576" style="left:0;top:0"><polyline points="{p}" fill="none" stroke="{col}" stroke-width="{w}"/>'+(f'<circle cx="{a}" cy="{b}" r="8" fill="{col}"/>' if dot else '')+'</svg>'
GPS='44.8378° N<br>0.5792° W'
P={
'1_FRENCH-BIKER':dict(photo=1,layers=[
 ('photo originale','photo',None),
 ('titre FRENCH','html',T('FRENCH',84,300,1549,330,W,extra='letter-spacing:-.045em')),
 ('titre BIKER','html',T('BIKER',84,668,1549,440,W,extra='letter-spacing:-.045em')),
 ('pilote devant','cut',None),
 ('en-tete','html',LG('white',80,84,250)+D(700,98,'Yamaha MT-07<br>Bordeaux, France')+DR(1633,98,'01/04')+B(84,232,1549,3,W)),
 ('annotation Shark','html',LINE([(1072,1250),(1190,1345),(1633,1345)],R)+DR(1633,1284,'Shark','m',K,'font-size:44px;font-weight:700;letter-spacing:-.03em')),
 ('etiquette','html',B(1497,2300,220,276,W)+B(1497,2300,220,10,R)+LG('ink',1519,2332,176)+D(1519,2420,'frenchbiker<br>Bordeaux','m',K)+B(1519,2518,59,26,K)+B(1578,2518,59,26,R)+B(1637,2518,58,26,'#9fadb8')),
]),
'2_BORDEAUX':dict(photo=2,layers=[
 ('photo originale','photo',None),
 ('cadre','html',f'<div style="left:100px;top:1190px;width:1517px;height:800px;border:5px solid {W}"></div>'),
 ('pilote devant','cut',None),
 ('titre BORDEAUX','blur',T('BORDEAUX',150,1606,1385,278,W,extra='letter-spacing:-.05em')),
 ('infos cadre','html',D(150,1912,'Corvuxx')+D(858,1912,'Yamaha MT-07')+DR(1567,1912,'France')),
 ('en-tete','html',LG('ink',100,92,290)+DR(1617,104,'44.8378° N<br>0.5792° W','m',K)),
 ('pied','html',B(100,2440,1517,3,W)+D(100,2462,'02/04')+DR(1617,2462,'frenchbiker')+B(100,2434,190,9,R)),
]),
'3_CORVUXX':dict(photo=3,layers=[
 ('photo originale','photo',None),
 ('logo CORVUXX','html',LG('ink',96,206,1540)),
 ('pilote et moto devant','cut',None),
 ('en-tete','html',D(100,92,'Yamaha','m',K,'font-size:40px;font-weight:700;letter-spacing:-.03em')+D(700,98,'frenchbiker','m',K)+DR(1617,98,'03/04','m',K)),
 ('bloc moto','html',B(1178,2310,9,176,R)+T('MT-07',1216,2310,401,118,W,extra='letter-spacing:-.05em')+D(1214,2448,'Yamaha')+DR(1617,2448,'Bordeaux')),
]),
'4_MT-07':dict(photo=4,layers=[
 ('photo originale','photo',None),
 ('papier','paper',(700,1640)),
 ('lettres MT','band',T('MT',60,760,520,820,R,'t','font-family:AR;font-stretch:62%;font-weight:800;letter-spacing:0')),
 ('lettres 07','band',T('07',1066,760,591,820,R,'t','font-family:AR;font-stretch:62%;font-weight:800;letter-spacing:0')),
 ('pilote et moto devant','cut',None),
 ('en-tete','html',LG('ink',60,76,420)+D(1040,92,'Yamaha<br>MT-07','m',K)+DR(1657,92,'04/04','m',K)+B(60,640,1597,4,K)+D(60,590,'frenchbiker','m',K)+D(1040,590,'Bordeaux, France','m',K)),
 ('annotation Alpinestars','html',LINE([(1016,2112),(1255,1762),(1657,1762)],R)+DR(1657,1700,'Alpinestars','m',K,'font-size:38px;font-weight:700;letter-spacing:-.03em')),
 ('nuancier','html',B(1597,2240,60,80,K)+B(1597,2320,60,80,R)+B(1597,2400,60,80,'#e8d9a8')),
]),
}
