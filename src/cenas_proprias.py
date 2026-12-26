"""Animações de jogo desenhadas pelo canal: cidade em movimento, código digitado, painel, garagem.

Entram no lugar de gameplay. A Rockstar só tolera o uso das imagens dela por quem não ganha dinheiro com o vídeo,
e o YouTube pede licença da editora para monetizar; estas cenas são nossas. No roteiro: "broll": "animação:retro".
"""
import math
import random
import subprocess

import numpy as np
import skia

from .core.config import RAIZ
from .core.ff import ferramenta

FPS = 30
PASTA = RAIZ / "data" / "animacoes"
C=lambda h,a=1.:skia.Color4f(int(h[1:3],16)/255,int(h[3:5],16)/255,int(h[5:7],16)/255,a)
def P(h,a=1.,**k): return skia.Paint(Color4f=C(h,a),AntiAlias=k.pop("aa",True),**k)
def grad(p,q,cs,pos=None): return skia.Paint(Shader=skia.GradientShader.MakeLinear([skia.Point(*p),skia.Point(*q)],[C(c).toColor() for c in cs],pos),AntiAlias=True)
def brilho(h,a,s): return skia.Paint(Color4f=C(h,a),MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,s),AntiAlias=True)
tf=skia.Typeface("Segoe UI",skia.FontStyle.Bold()); mono=skia.Typeface("Consolas",skia.FontStyle.Bold())
def txt(c,s,x,y,t,h,a=1.,f=tf,glow=None):
    F=skia.Font(f,t); w=F.measureText(s)
    if glow: c.drawString(s,x-w/2,y,F,brilho(glow,a*.9,t*.16))
    c.drawString(s,x-w/2,y,F,P(h,a))
def quad(c,ps,p): 
    k=skia.Path(); k.addPoly([skia.Point(*q) for q in ps],True); c.drawPath(k,p)
S=lambda x:max(0,min(1,x)); E=lambda x:(lambda v:v*v*(3-2*v))(S(x))
TEMA={"noite":dict(ceu=["#0b0524","#3a1066","#d1387f"],sol="#ff8a5c",chao="#120a26",pista="#1b1233",faixa="#ffd9f2",predio=["#1a1040","#24124f","#2e1660"],neon=["#ff4fb0","#35e0ff","#ffc93c","#9d6bff"],folha="#0d3b3a",tronco="#2a1836",carro="#e83e6b"),
"sol":dict(ceu=["#ff7a4d","#ffb25a","#ffe2a0"],sol="#fff2c4",chao="#c98d5b",pista="#5b4a5e",faixa="#fff6df",predio=["#f2a7a0","#f6c79a","#8fd0cf"],neon=["#ffffff","#ffe9b8","#ffffff","#fff0d0"],folha="#1e6b50",tronco="#7a4a34",carro="#1fa7b8"),
"retro":dict(ceu=["#3fa9e8","#7fd0f2","#ffd7c0"],sol="#fff0a0",chao="#e2c58c",pista="#6b6b78",faixa="#ffffff",predio=["#f58fb5","#8fe0d2","#f7d070"],neon=["#ffffff","#2d6fa8","#ffffff","#2d6fa8"],folha="#2f8f3e",tronco="#8a5a34",carro="#f4f4f4"),
"retron":dict(ceu=["#0a1248","#3a2080","#ff5fa8"],sol="#ffd0e8",chao="#241a4a",pista="#30305a",faixa="#ffe860",predio=["#5a2a8a","#2a4a9a","#8a2a6a"],neon=["#ff60c0","#40e8ff","#ffe860","#60ff90"],folha="#1a7a4a",tronco="#4a2a3a",carro="#ff4f5f")}
def cidade(c,W,H,t,tema,vel=14.,carro=True):
    K=TEMA[tema]; ret=tema.startswith("retro"); aa=not ret; hz=H*(.44 if W>H else .46); f=max(W*.62,H*.55); cam=2.3; cx=W/2+math.sin(t*math.pi/4)*W*.012
    c.drawRect(skia.Rect.MakeWH(W,H),grad((0,0),(0,hz),K["ceu"]))
    R=min(W,H)*.17; sx,sy=W/2,hz-R*.55
    if not ret: c.drawCircle(sx,sy,R*1.25,brilho(K["sol"],.55,R*.5))
    c.save(); c.clipRect(skia.Rect.MakeWH(W,hz)); c.drawCircle(sx,sy,R,P(K["sol"],1,aa=aa))
    if tema in("noite","retron"):
        for n in range(5): y=sy+R*(-.05+n*.2); c.drawRect(skia.Rect.MakeXYWH(sx-R,y,2*R,R*(.03+.018*n)),P(K["ceu"][2],1,aa=aa))
    c.restore()
    rn=random.Random(4)
    for n in range(26):
        w=W/20; x=n*w-W*.12; h=H*(.03+.09*rn.random()); c.drawRect(skia.Rect.MakeXYWH(x,hz-h,w*.9,h),P(K["predio"][n%3],.75 if ret else .8,aa=aa))
    c.drawRect(skia.Rect.MakeXYWH(0,hz,W,H-hz),P(K["chao"],1))
    pr=lambda x,y,z:(cx+f*x/z,hz+f*(cam-y)/z)
    zn=1.6; quad(c,[pr(-6,0,zn),pr(6,0,zn),pr(6,0,220),pr(-6,0,220)],P(K["pista"],1,aa=aa))
    if tema=="noite":
        for a,h in((-3.4,K["neon"][0]),(3.4,K["neon"][1])): quad(c,[pr(a-1,0,zn),pr(a+1,0,zn),pr(a+.8,0,120),pr(a-.8,0,120)],brilho(h,.16,30))
    d0=(t*vel)%112
    for l in(-6,6): quad(c,[pr(l-.18,0,zn),pr(l+.18,0,zn),pr(l+.18,0,200),pr(l-.18,0,200)],P(K["faixa"],.9,aa=aa))
    for n in range(40):
        z=n*7-(d0%7)+1
        if z>zn: quad(c,[pr(-.16,0,z),pr(.16,0,z),pr(.16,0,z+3),pr(-.16,0,z+3)],P(K["faixa"],.95,aa=aa))
    itens=[]
    for n in range(24):
        for lado in(-1,1):
            k=n%8; z=n*14-d0%112
            if z<-112: continue
            q=random.Random(k*7+(lado>0)*31); itens.append((z+3,"p",lado,q.choice([0,1,2]),7+q.random()*20,q.randrange(4),z)); itens.append((z,"t",lado,0,0,0,z)); itens.append((z+7,"t",lado,0,0,0,z+7))
    for z,q,l,cp,h,nn,z0 in sorted(itens,key=lambda i:-i[0]):
        if z>150: continue
        nev=S((150-z)/60)
        if q=="p":
            a,b=11.,24.; z1,z2=z0+1,z0+12
            if z2<2.2: continue
            z1=max(z1,2.0); face=[pr(l*a,0,z1),pr(l*a,h,z1),pr(l*a,h,z2),pr(l*a,0,z2)]
            quad(c,[pr(l*a,0,z1),pr(l*b,0,z1),pr(l*b,h,z1),pr(l*a,h,z1)],P(K["predio"][cp],nev,aa=aa)); quad(c,face,P(K["predio"][(cp+1)%3],nev,aa=aa))
            cor=K["neon"][nn]; passo=2.4 if ret else 1.7
            y=1.6
            while y<h-1:
                zz=z0+2
                while zz<z0+11:
                    if zz>2.1 and random.Random(int(y*10)*97+int((zz-z0)*10)+cp*5+nn).random()>.35: quad(c,[pr(l*a,y,zz),pr(l*a,y+passo*.5,zz),pr(l*a,y+passo*.5,zz+passo*.6),pr(l*a,y,zz+passo*.6)],P(cor if random.Random(int(y*7+zz-z0)).random()>.5 else K["neon"][2],.8*nev,aa=aa))
                    zz+=passo
                y+=passo
            if tema in("noite","retron"):
                p1,p2=pr(l*a,h,z1),pr(l*a,h,z2); g=skia.Paint(Color4f=C(cor,nev),StrokeWidth=max(2,W*.0022),Style=skia.Paint.kStroke_Style,AntiAlias=aa); c.drawLine(*p1,*p2,g); c.drawLine(*pr(l*a,0,z1),*p1,g)
        else:
            if z<2.2: continue
            x=l*8.2; ht=5.6; m=f/z; b0,tp=pr(x,0,z),pr(x+l*.35,ht,z)
            quad(c,[(b0[0]-m*.16,b0[1]),(b0[0]+m*.16,b0[1]),(tp[0]+m*.09,tp[1]),(tp[0]-m*.09,tp[1])],P(K["tronco"],nev,aa=aa))
            for g in range(7):
                an=math.pi*(g/6)+math.sin(t*1.5+z0)*.03; r=m*2.1; ex,ey=tp[0]-math.cos(an)*r,tp[1]-math.sin(an)*r*.45+r*.42; mx,my=tp[0]-math.cos(an)*r*.55,tp[1]-math.sin(an)*r*.55-r*.12
                k=skia.Path(); k.moveTo(*tp); k.quadTo(mx,my-r*.1,ex,ey); k.quadTo(mx,my+r*.16,*tp); c.drawPath(k,P(K["folha"],nev,aa=aa))
    if carro:
        u=min(W*.30,H*.36); x=W/2+math.sin(t*math.pi/2)*u*.10; y=H*(.90 if W>H else .74)+math.sin(t*9)*u*.004; q=lambda a,b,w,h,r,p:c.drawRoundRect(skia.Rect.MakeXYWH(x+a*u,y+b*u,w*u,h*u),r*u,r*u,p)
        c.drawOval(skia.Rect.MakeXYWH(x-.56*u,y-.05*u,1.12*u,.14*u),P("#000000",.45) if ret else brilho("#000000",.6,u*.04))
        for s in(-1,1): q(s*.36-.09,-.13,.18,.17,.03,P("#0a0a10",1,aa=aa))
        quad(c,[(x-.33*u,y-.36*u),(x-.23*u,y-.56*u),(x+.23*u,y-.56*u),(x+.33*u,y-.36*u)],P("#0c1020",1,aa=aa)); quad(c,[(x-.27*u,y-.38*u),(x-.20*u,y-.53*u),(x+.20*u,y-.53*u),(x+.27*u,y-.38*u)],P("#5fb8d8" if not tema=="noite" else "#4a3a86",.9,aa=aa))
        q(-.48,-.38,.96,.30,.05 if aa else 0,P(K["carro"],1,aa=aa)); q(-.48,-.17,.96,.10,.03 if aa else 0,P("#15121f",1,aa=aa)); q(-.13,-.25,.26,.09,.01,P("#f4f4f4",1,aa=aa))
        for s in(-1,1):
            if aa: q(s*.35-.12,-.32,.24,.08,.03,brilho("#ff2030",.9,u*.03))
            q(s*.35-.10,-.31,.20,.06,.01,P("#ff4050",1,aa=aa))
    return c
def fundo(c,W,H,a="#160a3a",b="#4a1a7a"):
    c.drawRect(skia.Rect.MakeWH(W,H),grad((0,0),(W,H),[a,b])); 
    for n in range(0,int(max(W,H)/60)+1): c.drawLine(n*60,0,n*60,H,P("#ffffff",.035)); c.drawLine(0,n*60,W,n*60,P("#ffffff",.035))
def zera(c,W,H,t):
    fundo(c,W,H); u=min(W,H); col=6 if W>H else 3; lin=12//col; g=min(W*.80/col,H*.5/lin,u*.26); x0=W/2-g*(col-1)/2; y0=H*(.47 if W>H else .43)-g*(lin-1)/2; cai=1.75; n=min(9,int(t/.16)); q=S((t-cai)/.25)
    for k in range(12):
        x,y=x0+k%col*g,y0+k//col*g; on=k<n and t<cai+k*.03
        if on: c.drawCircle(x,y,g*.40,brilho("#ffc93c",.5,g*.12))
        c.drawCircle(x,y,g*.33,P("#ffc93c" if on else "#2a1a55")); c.drawCircle(x,y,g*.33,skia.Paint(Color4f=C("#ffffff",.35),Style=skia.Paint.kStroke_Style,StrokeWidth=g*.02,AntiAlias=True)); txt(c,str(k+1),x,y+g*.13,g*.36,"#1b1040" if on else "#7d6bb0")
    if t>cai:
        c.drawRect(skia.Rect.MakeWH(W,H),P("#ff2850",.38*(1-S((t-cai)/.7)))); txt(c,"VOLTA PARA O ZERO",W/2,(y0-g*.62) if W<=H else H*.17,u*.078*(1+.25*(1-E(q))),"#ff5a78",q,glow="#ff2850")
    else: txt(c,f"{n} de 12",W/2,(y0-g*.62) if W<=H else H*.17,u*.078,"#ffffff")
def painel(c,W,H,t):
    fundo(c,W,H,"#0d1a2a","#14404a"); u=min(W,H); w,h=(W*.72,H*.62) if W>H else (W*.86,H*.36); x,y=(W-w)/2,H*.17 if W>H else H*.25
    c.drawRoundRect(skia.Rect.MakeXYWH(x,y,w,h),u*.03,u*.03,P("#3a4654")); c.drawRoundRect(skia.Rect.MakeXYWH(x+u*.02,y+u*.02,w-u*.04,h-u*.04),u*.02,u*.02,P("#596878"))
    for a in(0,1):
        for b in(0,1): c.drawCircle(x+u*.045+a*(w-u*.09),y+u*.045+b*(h-u*.09),u*.013,P("#2a333d"))
    seq=[0,1,3,2]; atual=min(3,int(t/.5)); certa=2
    for k,l in enumerate("DAW•"):
        cx=x+w*(k+.5)/4; ord_=seq.index(k); viva=ord_<=atual; f=E((t-ord_*.5)/.25) if viva else 0; ok=k==certa; f2=f if ok else f*(1-E((t-ord_*.5-.38)/.2))
        cor="#49e07a" if ok else "#ff4a5e"; L=u*.05
        if viva and (ok or t<ord_*.5+.5): c.drawCircle(cx,y+h*.17,L*1.6,brilho(cor,.8,L*.6))
        c.drawCircle(cx,y+h*.17,L*.8,P(cor if viva and (ok or t<ord_*.5+.5) else "#27303a"))
        c.drawRoundRect(skia.Rect.MakeXYWH(cx-u*.035,y+h*.33,u*.07,h*.36),u*.02,u*.02,P("#222a33")); yy=y+h*(.63-.25*f2); c.drawRoundRect(skia.Rect.MakeXYWH(cx-u*.065,yy-u*.03,u*.13,u*.06),u*.015,u*.015,P("#ffc93c")); txt(c,l,cx,y+h*.92,u*.10,"#ffffff")
    if t>1.6: txt(c,"SÓ UMA É A CERTA",W/2,y-u*.035,u*.062,"#7dffab",S((t-1.6)/.2),glow="#49e07a")
def botoes(c,W,H,t):
    fundo(c,W,H); u=min(W,H); its=[("D","○","#ff6b7d","círculo ou B"),("A","□","#ff8fd8","quadrado ou X"),("W","△","#49e0b4","triângulo ou Y"),("•","L1","#ffd34d","L1 ou LB")]; w=W*.205; x0=W*.06
    for k,(l,s,cor,n) in enumerate(its):
        q=E((t-.15-k*.42)/.35); x=x0+k*W*.225; y=H*.22; h=H*.50; c.save(); c.translate(x+w/2,y+h/2); k_=.92+.08*q; c.scale(k_,k_); c.translate(-w/2,-h/2)
        c.drawRoundRect(skia.Rect.MakeXYWH(0,0,w,h),40,40,P("#140a2e",.85)); c.drawRoundRect(skia.Rect.MakeXYWH(0,0,w,h),40,40,skia.Paint(Color4f=C(cor,.25+.75*q),Style=skia.Paint.kStroke_Style,StrokeWidth=6,AntiAlias=True)); txt(c,l,w/2,h*.32,u*.13,"#ffffff",.35+.65*q); r=w*.24
        st=skia.Paint(Color4f=C(cor,q),Style=skia.Paint.kStroke_Style,StrokeWidth=u*.012,AntiAlias=True,StrokeJoin=skia.Paint.kRound_Join); yy=h*.68; c.drawCircle(w/2,yy,r*1.25,P(cor,.16*q))
        if s=="○": c.drawCircle(w/2,yy,r*.62,st)
        elif s=="□": c.drawRect(skia.Rect.MakeXYWH(w/2-r*.55,yy-r*.55,r*1.1,r*1.1),st)
        elif s=="△": p=skia.Path(); p.addPoly([skia.Point(w/2,yy-r*.68),skia.Point(w/2+r*.68,yy+r*.48),skia.Point(w/2-r*.68,yy+r*.48)],True); c.drawPath(p,st)
        else: txt(c,"L1",w/2,yy+r*.32,r*.95,cor,q)
        c.restore(); txt(c,n,x+w/2,y+h+u*.075,u*.040,"#ffffff",q)
def codigo(c,W,H,t):
    cidade(c,W,H,0,"retron",0,False); u=min(W,H); s="LIFEISPASSINGMEBY"; n=min(len(s),int(t/.085)); ace=max(0,t-1.55); dia=.5+.5*math.sin(ace*5)
    if ace>0: c.drawRect(skia.Rect.MakeWH(W,H),P("#ffe9a0",.42*dia)); 
    cy=H*(.36 if W>H else .30); R=u*.20; c.drawCircle(W/2,cy,R*1.12,P("#1b1040")); c.drawCircle(W/2,cy,R,P("#fff4e0"))
    for k in range(12): a=k*math.pi/6; c.drawCircle(W/2+math.sin(a)*R*.82,cy-math.cos(a)*R*.82,R*.05,P("#1b1040"))
    g=.6+t*.25+ace*ace*9; 
    for a,l,e,h in((g/12,.5,.10,"#1b1040"),(g,.74,.065,"#e83e6b")): c.drawLine(W/2,cy,W/2+math.sin(a)*R*l,cy-math.cos(a)*R*l,skia.Paint(Color4f=C(h),StrokeWidth=R*e,StrokeCap=skia.Paint.kRound_Cap,AntiAlias=True))
    w=W*.86; h=u*.15; y=cy+R*1.45; c.drawRect(skia.Rect.MakeXYWH((W-w)/2,y,w,h),P("#0a0620",.92)); c.drawRect(skia.Rect.MakeXYWH((W-w)/2,y,w,h),skia.Paint(Color4f=C("#40e8ff"),Style=skia.Paint.kStroke_Style,StrokeWidth=u*.008))
    T=min(h*.62,w*.92/((len(s)+1.2)*.55)); F=skia.Font(mono,T); x=(W-F.measureText(s))/2; c.drawString(s[:n]+("_" if int(t*6)%2 or n<len(s) else ""),x,y+h/2+T*.33,F,P("#ffe860"))
def garagem(c,W,H,t):
    c.drawRect(skia.Rect.MakeWH(W,H),grad((0,0),(0,H),["#1a1040","#3a1a66"])); u=min(W,H); x,y,w,h=W*.20,H*.16,W*.60,H*.66
    c.drawRect(skia.Rect.MakeXYWH(0,y+h,W,H),P("#241a3a")); c.drawRect(skia.Rect.MakeXYWH(W*.08,H*.05,W*.84,y+h-H*.05),P("#5a4a86")); 
    for n in range(12): c.drawRect(skia.Rect.MakeXYWH(W*.08,H*.05+n*H*.07,W*.84,3),P("#3f3364"))
    c.save(); c.clipRect(skia.Rect.MakeXYWH(x,y,w,h)); c.drawRect(skia.Rect.MakeXYWH(x,y,w,h),grad((x,y),(x,y+h),["#ffd98a","#c98a4a"])); c.drawRect(skia.Rect.MakeXYWH(x,y+h*.86,w,h),P("#8a6038"))
    e=E(t/1.1); X=x-w*.30+(w*.80)*e; Y=y+h*.80; r=h*.15; esc=h*.62; st=lambda h_,l:skia.Paint(Color4f=C(h_),Style=skia.Paint.kStroke_Style,StrokeWidth=l,StrokeCap=skia.Paint.kRound_Cap,StrokeJoin=skia.Paint.kRound_Join,AntiAlias=True)
    for s in(-1,1): c.drawCircle(X+s*esc*.42,Y,r,st("#15101f",r*.26)); c.drawCircle(X+s*esc*.42,Y,r*.72,st("#c9c9d6",r*.07)); [c.drawLine(X+s*esc*.42,Y,X+s*esc*.42+math.cos(k*math.pi/3+X/r)*r*.8,Y+math.sin(k*math.pi/3+X/r)*r*.8,st("#c9c9d6",r*.04)) for k in range(6)]
    p=skia.Path(); p.moveTo(X+esc*.42,Y); p.lineTo(X+esc*.24,Y-esc*.46); c.drawPath(p,st("#c9c9d6",r*.16)); c.drawLine(X+esc*.24,Y-esc*.46,X+esc*.10,Y-esc*.52,st("#15101f",r*.16)); c.drawCircle(X+esc*.29,Y-esc*.36,r*.30,P("#fff4c0"))
    p=skia.Path(); p.moveTo(X-esc*.42,Y); p.lineTo(X-esc*.10,Y-esc*.02); p.lineTo(X+esc*.14,Y-esc*.02); p.lineTo(X+esc*.24,Y-esc*.34); c.drawPath(p,st("#3a3a4a",r*.22)); c.drawRoundRect(skia.Rect.MakeXYWH(X-esc*.12,Y-esc*.22,esc*.26,esc*.22),r*.2,r*.2,P("#4a4a5c"))
    p=skia.Path(); p.moveTo(X-esc*.04,Y-esc*.26); p.cubicTo(X,Y-esc*.46,X+esc*.2,Y-esc*.44,X+esc*.25,Y-esc*.32); p.close(); c.drawPath(p,P("#e83e6b")); p=skia.Path(); p.moveTo(X-esc*.50,Y-esc*.34); p.cubicTo(X-esc*.3,Y-esc*.24,X-esc*.2,Y-esc*.34,X,Y-esc*.30); p.lineTo(X-esc*.04,Y-esc*.22); p.lineTo(X-esc*.36,Y-esc*.22); p.close(); c.drawPath(p,P("#1b1528"))
    q=E((t-1.35)/1.0); 
    for n in range(8): c.drawRect(skia.Rect.MakeXYWH(x,y+h*(q-1)+n*h/8,w,h/8-4),P("#d8d4e6")); c.drawRect(skia.Rect.MakeXYWH(x,y+h*(q-1)+(n+1)*h/8-4,w,4),P("#8f88a8"))
    c.restore(); txt(c,"MOTO GUARDADA",W/2,y+h*.56,u*.085,"#1b1040",S((t-2.3)/.25))
# --- tecnologia e dinheiro ---
def traco(h, l, a=1.): return skia.Paint(Color4f=C(h, a), Style=skia.Paint.kStroke_Style, StrokeWidth=l, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join, AntiAlias=True)


def bloco(c, x, y, w, h, r, p): c.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r, p)


def esq(c, s, x, y, t, h, a=1., f=tf): c.drawString(s, x, y, skia.Font(f, t), P(h, a))


def visto(c, x, y, r, a=1., cor="#49e07a"):
    c.drawCircle(x, y, r, P(cor, a))
    k = skia.Path(); k.moveTo(x - r * .45, y + r * .02); k.lineTo(x - r * .1, y + r * .38); k.lineTo(x + r * .48, y - r * .32); c.drawPath(k, traco("#ffffff", r * .2, a))


def terminal(c, W, H, t):
    fundo(c, W, H, "#0a0f24", "#1a2a5a"); u = min(W, H); w, h = (W * .74, H * .66) if W > H else (W * .88, H * .42); x, y = (W - w) / 2, H * .15 if W > H else H * .2
    bloco(c, x, y, w, h, u * .025, P("#0b1020")); bloco(c, x, y, w, u * .065, u * .025, P("#26304f"))
    for k, h_ in enumerate(("#ff5f57", "#ffbd2e", "#28c840")): c.drawCircle(x + u * (.04 + k * .035), y + u * .033, u * .011, P(h_))
    L = [("def baixar_estoque(item, qtd):", "#8fd0ff"), ("    saldo = estoque[item] - qtd", "#ffffff"), ("    if saldo < 0:", "#ff9ecb"), ("        avisar('sem estoque')", "#ffe08a"), ("    estoque[item] = saldo", "#ffffff")]
    T = min(u * .046, w / 19.5); passo = (h - u * .1) / 7.6; n = int(t / .028)
    for k, (s, cor) in enumerate(L):
        q = s[:max(0, n)]; n -= len(s); esq(c, str(k + 1), x + u * .03, y + u * .13 + k * passo, T, "#4a5a8a", f=mono); esq(c, q, x + u * .09, y + u * .13 + k * passo, T, cor, f=mono)
    for k, (a, s, cor) in enumerate(((3.9, "teste 1: falhou", "#ff5a78"), (4.7, "corrigindo...", "#ffd34d"), (5.5, "12 testes passaram", "#49e07a"))):
        if a <= t < (4.7, 5.5, 99)[k]: esq(c, "> " + s, x + u * .03, y + u * .13 + 5.7 * passo, T * 1.12, cor, S((t - a) / .15), mono)


def estoque(c, W, H, t):
    fundo(c, W, H, "#10203a", "#1f4a6a"); u = min(W, H); w, h = (W * .74, H * .64) if W > H else (W * .88, H * .44); x, y = (W - w) / 2, H * .15 if W > H else H * .2
    bloco(c, x, y, w, h, u * .025, P("#f5f7fb")); bloco(c, x, y, w, u * .09, u * .025, P("#5b4bd6")); esq(c, "Controle de estoque", x + u * .035, y + u * .062, u * .042, "#ffffff")
    for k, (n, v, cor) in enumerate((("Camiseta", .82, "#3bb273"), ("Tênis", .55, "#3bb273"), ("Boné", .18, "#ff5a5f"), ("Mochila", .67, "#3bb273"))):
        q = E((t - .25 - k * .3) / .6); yy = y + u * .17 + k * (h - u * .16) / 4; esq(c, n, x + u * .035, yy + u * .015, u * .042, "#26304f", q); bx = x + w * .33; bw = w * .46
        bloco(c, bx, yy - u * .018, bw, u * .036, u * .018, P("#dfe5f0")); bloco(c, bx, yy - u * .018, max(u * .036, bw * v * q), u * .036, u * .018, P(cor)); esq(c, str(round(v * 60 * q)), x + w * .84, yy + u * .015, u * .044, cor if v < .2 else "#26304f", q)
    q = E((t - 1.9) / .3)
    if q: yy = y + u * .17 + 2 * (h - u * .16) / 4; bloco(c, x + w * .5, yy + u * .028, w * .29, u * .05, u * .025, P("#ff5a5f", q)); txt(c, "repor", x + w * .645, yy + u * .065, u * .034, "#ffffff", q)


def tokens(c, W, H, t):
    fundo(c, W, H); u = min(W, H); base = H * (.76 if W > H else .60); w = min(W * .30, u * .36); alt = H * (.46 if W > H else .28)
    for k, (s, v, cor, n) in enumerate((("Um e-mail", .035, "#35e0ff", 400), ("Um sistema inteiro", 1, "#ff6ec7", 400000))):
        cx = W * (.30 + .40 * k); q = E((t - .2 - k * .5) / (.5 + 1.6 * k)); h = max(u * .012, alt * v * q); bloco(c, cx - w / 2, base - h, w, h, min(h / 2, u * .02), P(cor))
        for m in range(int(h / (u * .05))): c.drawLine(cx - w * .42, base - (m + 1) * u * .05, cx + w * .42, base - (m + 1) * u * .05, P("#ffffff", .13, StrokeWidth=u * .005))
        txt(c, s, cx, base + u * .075, u * .046, "#ffffff")
    txt(c, "Quanto a IA trabalha", W / 2, base - alt - u * .085, u * .058, "#ffd34d"); txt(c, "comparação ilustrativa", W / 2, base + u * .135, u * .028, "#b9a8e0")


def contrato(c, W, H, t):
    fundo(c, W, H, "#1a1040", "#3a2a7a"); u = min(W, H); w, h = u * .50, u * .66; cx, cy = W / 2, H * (.48 if W > H else .42); n = t / .42
    for k in range(4): bloco(c, cx - w / 2 + (4 - k) * u * .018, cy - h / 2 + (4 - k) * u * .014, w, h, u * .012, P("#d9d6ea" if k % 2 else "#c7c2e2"))
    f = n % 1; bloco(c, cx - w / 2, cy - h / 2, w, h, u * .012, P("#ffffff")); rn = random.Random(int(n)); bloco(c, cx - w * .4, cy - h * .42, w * .5, u * .028, u * .008, P("#3a2a7a"))
    for k in range(12): y = cy - h * .30 + k * h * .058; m = k == rn.randrange(12); l = w * (.55 + .25 * rn.random()); m and bloco(c, cx - w * .42, y - u * .012, l + u * .02, u * .034, u * .006, P("#ffd34d")); bloco(c, cx - w * .4, y, l, u * .011, u * .005, P("#8a86a8"))
    y = cy - h / 2 + h * f; c.drawRect(skia.Rect.MakeXYWH(cx - w * .56, y - u * .035, w * 1.12, u * .07), brilho("#35e0ff", .35, u * .02)); c.drawLine(cx - w * .56, y, cx + w * .56, y, traco("#35e0ff", u * .008))
    txt(c, f"página {min(300, int(n * 17) + 1)}", cx, cy + h / 2 + u * .13, u * .052, "#ffffff")


def medidor(c, W, H, t):
    fundo(c, W, H, "#1a0f2e", "#4a1a4a"); u = min(W, H); cx, cy = W / 2, H * (.62 if W > H else .46); r = u * .34; v = min(1, E(t / 2.6)); caixa = skia.Rect.MakeLTRB(cx - r, cy - r, cx + r, cy + r)
    for a, l, cor in ((180, 100, "#49e07a"), (282, 40, "#ffd34d"), (324, 36, "#ff4a5e")): k = skia.Path(); k.addArc(caixa, a, l); q = traco(cor, u * .06); q.setStrokeCap(skia.Paint.kButt_Cap); c.drawPath(k, q)
    a = math.pi * (1 + v * .97) + (math.sin(t * 40) * .012 if v > .98 else 0); c.drawLine(cx, cy, cx + math.cos(a) * r * .82, cy + math.sin(a) * r * .82, traco("#ffffff", u * .018)); c.drawCircle(cx, cy, u * .035, P("#ffffff"))
    if v > .97: p = .65 + .35 * math.sin(t * 9); txt(c, "LIMITE ATINGIDO", cx, cy + u * .15, u * .078, "#ff6a7d", p, glow="#ff2850")
    else: txt(c, "uso da cota", cx, cy + u * .14, u * .055, "#ffffff")


def cartao(c, W, H, t):
    fundo(c, W, H); u = min(W, H); cx, cy = W * (.34 if W > H else .5), H * (.46 if W > H else .30); w, h = u * .58, u * .365; c.save(); c.translate(cx, cy + math.sin(t * 1.6) * u * .012); c.rotate(-7 + math.sin(t * 1.1) * 2)
    bloco(c, -w / 2 + u * .01, -h / 2 + u * .03, w, h, u * .03, brilho("#000000", .5, u * .03)); c.drawRoundRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), u * .03, u * .03, grad((-w / 2, -h / 2), (w / 2, h / 2), ["#ff4fb0", "#6a3df0", "#2a9df4"]))
    bloco(c, -w * .40, -h * .16, w * .15, h * .20, u * .008, P("#ffd98a")); esq(c, "•••• •••• •••• 2026", -w * .40, h * .27, u * .038, "#ffffff"); esq(c, "EMPRESA", -w * .40, h * .42, u * .026, "#ffffff", .85); c.restore()
    for k, n in enumerate(("Programação", "Atendimento", "Planilhas")):
        q = E((t - .5 - k * .45) / .35); x = W * .62 if W > H else W * .20; y = (H * .31 + k * u * .16) if W > H else (H * .48 + k * u * .13)
        if q: visto(c, x, y, u * .036 * (.6 + .4 * q), q); esq(c, n, x + u * .07, y + u * .018, u * .052, "#ffffff", q)


def celular(c, W, H, claro="#f6f7fb"):
    u = min(W, H); w, h = u * .44, u * .82; x, y = (W - w) / 2, H * (.09 if W > H else .13); bloco(c, x - u * .015, y - u * .015, w + u * .03, h + u * .03, u * .06, P("#0a0a14")); bloco(c, x, y, w, h, u * .048, P(claro)); bloco(c, x + w * .36, y + u * .014, w * .28, u * .022, u * .011, P("#0a0a14"))
    return u, x, y, w, h


def cobranca(c, W, H, t):
    fundo(c, W, H, "#2a0f2a", "#5a1a3a"); u, x, y, w, h = celular(c, W, H); txt(c, "Sua compra", x + w / 2, y + h * .16, u * .042, "#26304f")
    for k, a in enumerate((.35, 1.35)):
        q = E((t - a) / .25)
        if q: yy = y + h * (.25 + .25 * k) + (1 - q) * u * .04; cor = "#e8f7ee" if k == 0 else "#ffe3e6"; bloco(c, x + w * .07, yy, w * .86, h * .20, u * .02, P(cor, q)); esq(c, "Pagamento", x + w * .13, yy + h * .075, u * .032, "#5a6078", q); esq(c, "R$ 89,90", x + w * .13, yy + h * .155, u * .056, "#1f8a4c" if k == 0 else "#d92d45", q)
    q = E((t - 1.9) / .25)
    if q: txt(c, "COBRADO", x + w / 2, y + h * .82, u * .058, "#d92d45", q); txt(c, "DUAS VEZES", x + w / 2, y + h * .89, u * .058, "#d92d45", q)


def pagou(c, W, H, t):
    fundo(c, W, H, "#06332f", "#0f6a5a"); u, x, y, w, h = celular(c, W, H); rn = random.Random(3); q = E((t - 1.5) / .3)
    if q < 1:
        a = u * .30 / 13; x0, y0 = x + w / 2 - 6.5 * a, y + h * .26; txt(c, "R$ 12,00", x + w / 2, y + h * .19, u * .055, "#26304f", 1 - q)
        for m in range(13):
            for n in range(13):
                canto = any(i <= m < i + 4 and j <= n < j + 4 for i, j in ((0, 0), (0, 9), (9, 0)))
                if not canto and rn.random() > .5: c.drawRect(skia.Rect.MakeXYWH(x0 + m * a, y0 + n * a, a * .94, a * .94), P("#26304f", 1 - q))
        for i, j in ((0, 0), (0, 9), (9, 0)): c.drawRect(skia.Rect.MakeXYWH(x0 + (i + .4) * a, y0 + (j + .4) * a, a * 3, a * 3), traco("#26304f", a * .8, 1 - q)); c.drawRect(skia.Rect.MakeXYWH(x0 + (i + 1.3) * a, y0 + (j + 1.3) * a, a * 1.3, a * 1.3), P("#26304f", 1 - q))
        yy = y0 + 13 * a * (.5 - .5 * math.cos(t * 4)); c.drawLine(x0 - a, yy, x0 + 14 * a, yy, traco("#19c39c", u * .008, 1 - q)); bloco(c, x + w * .12, y + h * .78, w * .76, h * .10, u * .03, P("#19c39c", 1 - q)); txt(c, "Pagar", x + w / 2, y + h * .845, u * .042, "#ffffff", 1 - q)
    if q: visto(c, x + w / 2, y + h * .38, u * .11 * (.6 + .4 * q), q, "#19c39c"); txt(c, "Pago na hora", x + w / 2, y + h * .60, u * .052, "#26304f", q); txt(c, "taxa: R$ 0,00", x + w / 2, y + h * .69, u * .040, "#1f8a6c", S((t - 2.1) / .3))


def nuvem(c, W, H, t):
    fundo(c, W, H, "#123a6a", "#3a7ac0"); u = min(W, H); cx, cy = W / 2, H * (.46 if W > H else .40)
    for dx, dy, r in ((-.26, .06, .15), (-.10, -.06, .20), (.12, -.03, .18), (.27, .07, .14)): c.drawCircle(cx + dx * u, cy + dy * u, r * u, P("#ffffff"))
    bloco(c, cx - u * .38, cy + u * .02, u * .76, u * .20, u * .1, P("#ffffff"))
    for k, s in enumerate(("Vendas", "Folha", "Notas")): bloco(c, cx + (-.33 + k * .165) * u, cy + u * .01, u * .15, u * .13, u * .018, P("#5b7bd6")); txt(c, s, cx + (-.255 + k * .165) * u, cy + u * .09, u * .034, "#ffffff")
    q = E((t - .6) / .9); x = cx + u * (.165 + (1 - q) * 1.0); y = cy + u * .01; bloco(c, x, y, u * .15, u * .13, u * .018, P("#e8734a")); txt(c, "IA", x + u * .075, y + u * .087, u * .058, "#ffffff"); txt(c, "Tudo na mesma nuvem", cx, cy + u * .37, u * .055, "#ffffff", S((t - 1.5) / .3))


def confere(c, W, H, t):
    fundo(c, W, H, "#0f2a3a", "#1f5a5a"); u = min(W, H); w, h = u * .98, u * .60; w = min(w, W * .88); x, y = (W - w) / 2, H * (.17 if W > H else .22); bloco(c, x, y, w, h, u * .025, P("#ffffff")); esq(c, "Feito pela IA", x + u * .05, y + u * .085, u * .046, "#5b4bd6")
    for k, s in enumerate(("Valores conferem", "Nomes conferem", "Uma pessoa aprovou")):
        a = .45 + k * .6; q = E((t - a) / .22); yy = y + u * .20 + k * u * .145; c.drawCircle(x + u * .095, yy, u * .042, traco("#c5ccdc", u * .006)); q and visto(c, x + u * .095, yy, u * .046 * (.6 + .4 * q), q, "#2fb36a"); esq(c, s, x + u * .175, yy + u * .018, u * .052, "#26304f", .45 + .55 * q)


def rede(c, W, H, t):
    fundo(c, W, H, "#06332f", "#0f5a6a"); u = min(W, H); cx, cy = W / 2, H * (.48 if W > H else .40); n = 10; pts = [(cx + math.cos(k * 2 * math.pi / n - 1.57) * (W * .34 if W > H else W * .38), cy + math.sin(k * 2 * math.pi / n - 1.57) * u * .36) for k in range(n)]; par = [(i, j) for i in range(n) for j in range(i + 2, n) if (i * 7 + j * 3) % 4]
    for m, (i, j) in enumerate(par):
        q = E((t - .3 - m * .06) / .4); (a, b), (d, e) = pts[i], pts[j]
        if q: c.drawLine(a, b, a + (d - a) * q, b + (e - b) * q, traco("#6ff0d0", u * .004, .45)); f = (t * .5 + m * .37) % 1; q == 1 and c.drawCircle(a + (d - a) * f, b + (e - b) * f, u * .009, P("#ffd34d"))
    for k, (a, b) in enumerate(pts): r = u * .062; c.drawCircle(a, b, r, P(("#ff6ec7", "#35a0ff", "#ffb03a", "#8f6bff", "#2fc38a")[k % 5])); c.drawCircle(a, b - r * .22, r * .30, P("#ffffff")); k_ = skia.Path(); k_.addArc(skia.Rect.MakeXYWH(a - r * .52, b + r * .14, r * 1.04, r * .95), 180, 180); k_.close(); c.drawPath(k_, P("#ffffff"))


def torneira(c, W, H, t):
    fundo(c, W, H, "#8fd0f2", "#d8f0fa"); u = min(W, H); cx, cy = W / 2, H * (.12 if W > H else .18); m = "#7d8aa0"
    bloco(c, cx - u * .42, cy + u * .06, u * .46, u * .085, u * .02, P(m)); bloco(c, cx - u * .02, cy + u * .06, u * .085, u * .20, u * .03, P(m)); bloco(c, cx - u * .22, cy - u * .01, u * .05, u * .09, u * .01, P("#5f6b80")); c.save(); c.translate(cx - u * .195, cy - u * .02); c.rotate(-90 * E(t / .5) + 90); bloco(c, -u * .10, -u * .02, u * .20, u * .04, u * .02, P("#e83e6b")); c.restore()
    q = E((t - .35) / .4); v = S((t - .8) / 3.2); gy = cy + u * .66; gh = u * .32; topo = gy - gh * .88 * v
    if q: c.drawRect(skia.Rect.MakeLTRB(cx + u * .003, cy + u * .26, cx + u * .042, cy + u * .26 + (topo - cy - u * .26) * q), P("#3aa0e8", .9))
    if v: c.drawRect(skia.Rect.MakeLTRB(cx - u * .11, topo + math.sin(t * 8) * u * .003, cx + u * .155, gy), P("#3aa0e8", .85))
    k = skia.Path(); k.moveTo(cx - u * .115, gy - gh); k.lineTo(cx - u * .115, gy); k.lineTo(cx + u * .16, gy); k.lineTo(cx + u * .16, gy - gh); c.drawPath(k, traco("#ffffff", u * .014))


def moedas(c, W, H, t):
    fundo(c, W, H); u = min(W, H); base = H * (.80 if W > H else .60); alt = (3, 5, 8, 12)
    for k, n in enumerate(alt):
        cx = W * .5 + (k - 1.5) * u * .23
        for m in range(n):
            q = S((t - .15 - k * .25 - m * .10) / .22)
            if q: y = base - m * u * .044 - (1 - q) * u * .25; r = u * .088; c.drawOval(skia.Rect.MakeXYWH(cx - r, y - u * .012, 2 * r, u * .066), P("#b87a10", q)); c.drawOval(skia.Rect.MakeXYWH(cx - r, y - u * .03, 2 * r, u * .066), P("#ffc93c", q)); c.drawOval(skia.Rect.MakeXYWH(cx - r * .7, y - u * .021, 1.4 * r, u * .046), traco("#e0a020", u * .005, q))


def ceu(c, W, H, cores, sol=None, hz=None):
    hz = hz or H * .62; c.drawRect(skia.Rect.MakeWH(W, H), grad((0, 0), (0, hz), cores)); u = min(W, H)
    if sol: c.drawCircle(W / 2, hz - u * .10, u * .26, brilho(sol, .5, u * .08)); c.drawCircle(W / 2, hz - u * .10, u * .19, P(sol))
    return u, hz


def skyline(c, W, hz, u, cores, luz, t, semente=2, alt=.34, base=.10):
    rn = random.Random(semente); x = -u * .03
    while x < W:
        w = u * (.09 + .07 * rn.random()); h = u * (base + alt * rn.random()); c.drawRect(skia.Rect.MakeXYWH(x, hz - h, w, h), P(cores[rn.randrange(len(cores))])); nx, ny = int(w / (u * .026)), int(h / (u * .036))
        for i in range(nx):
            for j in range(ny):
                if rn.random() < min(.62, .15 + t * .16): c.drawRect(skia.Rect.MakeXYWH(x + u * .008 + i * u * .026, hz - h + u * .012 + j * u * .036, u * .013, u * .018), P(luz[rn.randrange(len(luz))], .9))
        x += w + u * .004


def coqueiro(c, x, y, h, t, tronco="#1a0f2a", folha="#1a0f2a"):
    k = skia.Path(); k.moveTo(x - h * .025, y); k.quadTo(x + h * .02, y - h * .5, x + h * .09, y - h); k.lineTo(x + h * .115, y - h); k.quadTo(x + h * .07, y - h * .5, x + h * .03, y); c.drawPath(k, P(tronco)); tx, ty = x + h * .10, y - h
    for g in range(8): a = math.pi * g / 7 + math.sin(t * 1.4 + x) * .05; r = h * .38; ex, ey = tx - math.cos(a) * r, ty - math.sin(a) * r * .4 + r * .42; mx, my = tx - math.cos(a) * r * .55, ty - math.sin(a) * r * .55 - r * .10; k = skia.Path(); k.moveTo(tx, ty); k.quadTo(mx, my - r * .08, ex, ey); k.quadTo(mx, my + r * .15, tx, ty); c.drawPath(k, P(folha))


def praia(c, W, H, t):
    u, hz = ceu(c, W, H, ["#3a1066", "#d1387f", "#ffb25a"], "#ffe2a0"); skyline(c, W, hz, u, ["#4a1a6a", "#5a2078"], ["#ffe2a0", "#ff9ecb"], 9, 5, .13, .02); c.drawRect(skia.Rect.MakeLTRB(0, hz, W, H), grad((0, hz), (0, H), ["#ff8a5c", "#5a2080"]))
    for n in range(26): y = hz + (H - hz) * (n / 26) ** 1.4; l = u * (.05 + .3 * abs(math.sin(n * 2.3 + t * .8))); c.drawLine(W / 2 - l + math.sin(n * 5) * u * .1, y, W / 2 + l + math.sin(n * 5) * u * .1, y, traco("#ffe2a0", u * .004 * (1 + n * .08), .55))
    coqueiro(c, W * .10, H * 1.02, u * .80, t); coqueiro(c, W * .86, H * 1.02, u * .66, t + 1); W > H and coqueiro(c, W * .21, H * 1.04, u * .52, t + 2)


def predios(c, W, H, t):
    u, hz = ceu(c, W, H, ["#0b0524", "#2a1a6a", "#7a3aa0"], None, H * (.92 if W > H else .70)); d = t * u * .012
    for n in range(40): c.drawCircle((n * 137.5) % W, (n * 71.3) % (hz * .5), u * .0022 * (1 + n % 3), P("#ffffff", .4 + .4 * math.sin(t * 2 + n)))
    c.save(); c.translate(-d, 0); skyline(c, W + u * .3, hz, u, ["#2a1a5a", "#33206a"], ["#8f6bff"], 1, 7, .5, .22); c.restore(); c.save(); c.translate(-d * 2.4, 0); skyline(c, W + u * .4, hz, u, ["#120a30", "#1a1040", "#170c38"], ["#ffd34d", "#ffe9a0", "#35e0ff"], t, 3, .42, .12); c.restore(); c.drawRect(skia.Rect.MakeLTRB(0, hz, W, H), P("#0a0620"))


def helicoptero(c, W, H, t):
    u, hz = ceu(c, W, H, ["#ff7a4d", "#ffb25a", "#ffe2a0"], None, H * (.86 if W > H else .66)); c.save(); c.translate(-t * u * .05, 0); skyline(c, W + u * .5, hz, u, ["#f2a7a0", "#e88f9a"], ["#fff2c4"], 3, 11, .22, .06); c.restore(); c.drawRect(skia.Rect.MakeLTRB(0, hz, W, H), P("#2a8a9a"))
    x, y = W * (.40 + .02 * t), H * (.38 if W > H else .30) + math.sin(t * 1.7) * u * .015; cor = "#3a1a6a"; c.save(); c.translate(x, y); c.rotate(5); z = u * .34
    k = skia.Path(); k.moveTo(-z * .2, -z * .10); k.lineTo(-z * 1.05, -z * .10); k.lineTo(-z * 1.05, -z * .02); k.lineTo(-z * .1, z * .16); k.close(); c.drawPath(k, P(cor)); quad(c, [(-z * 1.08, -z * .30), (-z * .94, -z * .30), (-z * .90, -z * .02), (-z * 1.05, -z * .02)], P("#ff4fb0")); c.drawOval(skia.Rect.MakeXYWH(-z * .42, -z * .26, z * .98, z * .52), P(cor)); k = skia.Path(); k.moveTo(z * .16, -z * .23); k.quadTo(z * .52, -z * .16, z * .53, z * .03); k.lineTo(z * .16, z * .03); k.close(); c.drawPath(k, P("#8fe0f0"))
    c.drawRect(skia.Rect.MakeXYWH(z * .02, -z * .40, z * .05, z * .16), P(cor)); a = abs(math.cos(t * 23)); c.drawLine(z * .045 - z * .95 * a, -z * .40, z * .045 + z * .95 * a, -z * .40, traco("#1a0f2a", z * .035)); c.drawOval(skia.Rect.MakeXYWH(-z * .9, -z * .43, z * 1.9, z * .06), P("#1a0f2a", .16)); b = t * 31; c.drawLine(-z + math.cos(b) * z * .16, -z * .12 + math.sin(b) * z * .16, -z - math.cos(b) * z * .16, -z * .12 - math.sin(b) * z * .16, traco("#1a0f2a", z * .025))
    c.drawLine(-z * .3, z * .38, z * .42, z * .38, traco(cor, z * .035)); c.drawLine(-z * .12, z * .22, -z * .16, z * .38, traco(cor, z * .03)); c.drawLine(z * .22, z * .22, z * .26, z * .38, traco(cor, z * .03)); c.restore()


def ovni(c, W, H, t):
    u, hz = ceu(c, W, H, ["#050318", "#101a4a", "#1f3a6a"], None, H * (.80 if W > H else .62))
    for n in range(70): c.drawCircle((n * 137.5) % W, (n * 91.7) % (hz * .9), u * .002 * (1 + n % 3), P("#ffffff", .4 + .4 * math.sin(t * 3 + n)))
    e = E(t / 1.2); x = W * (.5 + .55 * (1 - e)) + math.sin(t * 1.3) * u * .03; y = H * (.27 if W > H else .22) + math.sin(t * 2) * u * .012; q = S((t - 1.3) / .5)
    if q: quad(c, [(x - u * .08, y + u * .05), (x + u * .08, y + u * .05), (x + u * .26, hz + u * .04), (x - u * .26, hz + u * .04)], skia.Paint(Shader=skia.GradientShader.MakeLinear([skia.Point(x, y), skia.Point(x, hz)], [C("#6fe8ff", .75 * q).toColor(), C("#6fe8ff", .12 * q).toColor()]), AntiAlias=True))
    c.drawOval(skia.Rect.MakeXYWH(x - u * .10, y - u * .11, u * .20, u * .17), P("#9ff0ff", .85)); c.drawOval(skia.Rect.MakeXYWH(x - u * .24, y - u * .045, u * .48, u * .11), P("#8a94b8")); c.drawOval(skia.Rect.MakeXYWH(x - u * .24, y - u * .05, u * .48, u * .08), P("#c3cbe6"))
    for n in range(7): a = (n - 3) / 3.4; c.drawCircle(x + a * u * .21, y + u * .025 * (1 - a * a) + u * .005, u * .011, P("#ffd34d" if int(t * 6 + n) % 2 else "#ff4fb0"))
    c.drawRect(skia.Rect.MakeLTRB(0, hz, W, H), P("#0a1424")); rn = random.Random(4)
    for n in range(26):
        px = W * n / 25 + rn.random() * u * .05; h = u * (.12 + .16 * rn.random())
        if abs(px - W / 2) > u * .24:
            for m in range(3): quad(c, [(px - h * (.30 - m * .06), hz + u * .02 - h * m * .28), (px + h * (.30 - m * .06), hz + u * .02 - h * m * .28), (px, hz - h * (.45 + m * .28))], P("#0a1424"))


def carro_lado(c, x, y, z, cor, giro=0.):
    c.drawOval(skia.Rect.MakeXYWH(x - z * .55, y - z * .02, z * 1.1, z * .06), P("#000000", .35)); k = skia.Path(); k.moveTo(x - z * .5, y - z * .07); k.lineTo(x - z * .5, y - z * .19); k.quadTo(x - z * .36, y - z * .22, x - z * .26, y - z * .22); k.quadTo(x - z * .16, y - z * .36, x - z * .02, y - z * .36); k.quadTo(x + z * .12, y - z * .36, x + z * .21, y - z * .22); k.quadTo(x + z * .45, y - z * .20, x + z * .5, y - z * .12); k.lineTo(x + z * .5, y - z * .07); k.close(); c.drawPath(k, P(cor))
    k = skia.Path(); k.moveTo(x - z * .21, y - z * .22); k.quadTo(x - z * .13, y - z * .325, x - z * .02, y - z * .325); k.quadTo(x + z * .08, y - z * .325, x + z * .155, y - z * .22); k.close(); c.drawPath(k, P("#bfe9f5")); c.drawLine(x - z * .02, y - z * .325, x - z * .02, y - z * .09, traco("#1b1040", z * .008, .6)); bloco(c, x + z * .455, y - z * .165, z * .045, z * .03, z * .01, P("#fff4c0")); bloco(c, x - z * .5, y - z * .18, z * .035, z * .04, z * .008, P("#ff3040"))
    for s in (-.30, .31): c.drawCircle(x + s * z, y - z * .055, z * .085, P("#15101f")); c.drawCircle(x + s * z, y - z * .055, z * .05, P("#d5d5e2")); [c.drawLine(x + s * z, y - z * .055, x + s * z + math.cos(giro + n * 1.257) * z * .045, y - z * .055 + math.sin(giro + n * 1.257) * z * .045, traco("#7a7a90", z * .01)) for n in range(5)]


def registro(c, W, H, t):
    fundo(c, W, H, "#12304a", "#1f5a6a"); u = min(W, H); y = H * (.70 if W > H else .50); e = E(t / .9); z = u * .86; c.drawRect(skia.Rect.MakeLTRB(0, y, W, H), P("#0c2234")); carro_lado(c, W / 2 - (1 - e) * W * .8, y + u * .02, z, "#49c46a", (1 - e) * 14); q = E((t - 1.2) / .22)
    if q: c.save(); c.translate(W / 2, y - z * .62); c.rotate(-7); k = 1 + .7 * (1 - q); c.scale(k, k); w, h = u * .64, u * .145; bloco(c, -w / 2, -h / 2, w, h, u * .02, P("#ffffff", q)); c.drawRoundRect(skia.Rect.MakeXYWH(-w / 2 + u * .01, -h / 2 + u * .01, w - u * .02, h - u * .02), u * .014, u * .014, traco("#2fb36a", u * .008, q)); txt(c, "REGISTRADO", 0, u * .031, u * .086, "#2fb36a", q); c.restore()


def destranca(c, W, H, t):
    fundo(c, W, H, "#2a1a4a", "#4a2a6a"); u = min(W, H); y = H * (.86 if W > H else .56); carro_lado(c, W / 2, y, u * (.92 if W > H else 1.0), "#e8b23a"); q = E((t - 1.4) / .3); x, yy = W / 2, y - u * (.57 if W > H else .62); cor = "#49e07a" if q else "#ff5a78"; c.save(); c.translate(x + u * .055, yy - u * .04); c.rotate(38 * q); k = skia.Path(); k.moveTo(0, 0); k.lineTo(0, -u * .04); k.cubicTo(0, -u * .13, -u * .11, -u * .13, -u * .11, -u * .04); k.lineTo(-u * .11, 0 if not q else -u * .02); c.drawPath(k, traco("#ffffff", u * .022)); c.restore(); bloco(c, x - u * .09, yy - u * .045, u * .18, u * .145, u * .02, P(cor)); c.drawCircle(x, yy + u * .02, u * .018, P("#1b1040")); txt(c, "Destrancado" if q else "Trancado", x + (u * .32 if W > H else 0), yy + (u * .045 if W > H else u * .165), u * .056, cor)
    if t < 1.5: c.drawLine(W / 2 + u * .02, y - u * (.52 - .22 * E((t - .4) / .8)), W / 2 + u * .02, y - u * (.40 - .22 * E((t - .4) / .8)), traco("#e8ecf8", u * .010))


def relogio(c, W, H, t):
    fundo(c, W, H, "#102a4a", "#3a2a7a"); u = min(W, H); cx, cy = W / 2, H * (.47 if W > H else .40); R = u * .33; v = E(t / 3.2); c.drawCircle(cx, cy, R * 1.1, P("#0b1030")); c.drawCircle(cx, cy, R, P("#ffffff")); k = skia.Path(); k.moveTo(cx, cy); k.arcTo(skia.Rect.MakeLTRB(cx - R * .93, cy - R * .93, cx + R * .93, cy + R * .93), -90, 359.9 - 300 * v, False); k.close(); c.drawPath(k, P("#6a5bff", .28)); a = 2 * math.pi * (1 - .8333 * v)
    for n in range(12): b = n * math.pi / 6; c.drawLine(cx + math.sin(b) * R * .84, cy - math.cos(b) * R * .84, cx + math.sin(b) * R * .92, cy - math.cos(b) * R * .92, traco("#1b1040", R * .03))
    c.drawLine(cx, cy, cx, cy - R * .55, traco("#1b1040", R * .06)); c.drawLine(cx, cy, cx + math.sin(a) * R * .78, cy - math.cos(a) * R * .78, traco("#e83e6b", R * .045)); c.drawCircle(cx, cy, R * .06, P("#1b1040")); txt(c, "Menos tempo", cx, cy + R + u * .115, u * .06, "#ffffff", S((t - 1.8) / .3))


def escudo(c, W, H, t):
    fundo(c, W, H, "#0c2a3a", "#1a4a7a"); u = min(W, H); cx, cy = W / 2, H * (.46 if W > H else .40); p_ = 1 + .015 * math.sin(t * 3); z = u * .30 * p_; k = skia.Path(); k.moveTo(cx, cy - z); k.quadTo(cx + z * .5, cy - z * .72, cx + z * .85, cy - z * .72); k.quadTo(cx + z * .92, cy + z * .55, cx, cy + z * 1.08); k.quadTo(cx - z * .92, cy + z * .55, cx - z * .85, cy - z * .72); k.quadTo(cx - z * .5, cy - z * .72, cx, cy - z); c.drawPath(k, brilho("#35a0ff", .5, u * .04)); c.drawPath(k, P("#2f7de0"))
    for n, s in enumerate(("Contrato", "Planilha", "Cliente")):
        a = n * 2.094 + t * .35; q = E((t - .2 - n * .3) / .4); x, y = cx + math.cos(a) * u * (.62 if W > H else .33), cy + math.sin(a) * u * (.30 if W > H else .50); w, h = u * .22, u * .085; bloco(c, x - w / 2, y - h / 2, w, h, u * .02, P("#ffffff", q)); txt(c, s, x, y + u * .015, u * .042, "#1f3a5a", q)
    q = E((t - 1.0) / .3); q and visto(c, cx, cy, z * .5 * (.6 + .4 * q), q, "#19c39c")


def van(c, x, y, z, cor="#f08a2c"):
    bloco(c, x - z * .5, y - z * .46, z * .84, z * .38, z * .06, P(cor)); k = skia.Path(); k.moveTo(x + z * .24, y - z * .46); k.lineTo(x + z * .32, y - z * .46); k.quadTo(x + z * .40, y - z * .44, x + z * .44, y - z * .26); k.quadTo(x + z * .52, y - z * .24, x + z * .52, y - z * .16); k.lineTo(x + z * .52, y - z * .08); k.lineTo(x + z * .24, y - z * .08); k.close(); c.drawPath(k, P(cor))
    c.drawRect(skia.Rect.MakeXYWH(x - z * .5, y - z * .22, z * 1.02, z * .035), P("#fff0d0")); quad(c, [(x + z * .22, y - z * .41), (x + z * .32, y - z * .41), (x + z * .39, y - z * .26), (x + z * .22, y - z * .26)], P("#bfe9f5"))
    for n in (-.43, -.20): bloco(c, x + n * z, y - z * .41, z * .19, z * .14, z * .025, P("#bfe9f5"))
    bloco(c, x + z * .475, y - z * .19, z * .045, z * .05, z * .01, P("#fff4c0")); bloco(c, x - z * .5, y - z * .20, z * .03, z * .06, z * .008, P("#ff3040"))
    for n in (-.28, .28): c.drawCircle(x + n * z, y - z * .07, z * .095, P("#15101f")); c.drawCircle(x + n * z, y - z * .07, z * .05, P("#d5d5e2"))


def acampamento(c, W, H, t, queda=None):
    """Van parada no ar sobre o acampamento; com `queda`, o clarão vem nesse segundo e ela cai."""
    u, hz = ceu(c, W, H, ["#070420", "#1a1550", "#4a2f7a"], None, H * (.80 if W > H else .62)); caiu = queda is not None and t >= queda
    for n in range(70): c.drawCircle((n * 137.5) % W, (n * 91.7) % (hz * .9), u * .002 * (1 + n % 3), P("#ffffff", .4 + .4 * math.sin(t * 3 + n)))
    rn = random.Random(9)
    for n in range(24):
        px = W * n / 23 + rn.random() * u * .05; h = u * (.14 + .18 * rn.random()); quad(c, [(px - h * .28, hz + 2), (px + h * .28, hz + 2), (px, hz - h)], P("#0d1230"))
    c.drawRect(skia.Rect.MakeLTRB(0, hz, W, H), P("#141a30")); tx = W * (.20 if W > H else .22); y0 = hz + u * .07
    quad(c, [(tx - u * .15, y0), (tx + u * .15, y0), (tx, y0 - u * .19)], P("#d8433b")); quad(c, [(tx - u * .035, y0), (tx + u * .035, y0), (tx, y0 - u * .13)], P("#5a1420")); x = W * (.56 if W > H else .55); z = u * (.52 if W > H else .56)
    ar = hz - u * (.24 if W > H else .34) + math.sin(t * 1.6) * u * .012; chao = hz + u * .12; q = min(1, ((t - queda) / .38) ** 2) if caiu else 0; y = ar + (chao - ar) * q; c.drawOval(skia.Rect.MakeXYWH(x - z * .5, chao - u * .02, z, u * .05), P("#000000", .25 + .3 * q))
    if not caiu: c.drawOval(skia.Rect.MakeXYWH(x - z * .55, y - u * .01, z * 1.1, u * .07), brilho("#7fe8ff", .55, u * .03))
    c.save(); c.translate(x, y); c.rotate((math.sin(t * 1.1) * 3) * (1 - q)); van(c, 0, 0, z); c.restore()
    if caiu:
        d = S((t - queda - .38) / .9)
        if 0 < d < 1: [c.drawCircle(x + (n - 3.5) * z * .17 * (1 + d), chao - u * .02 * d, u * .05 * (.5 + d), P("#b9a98c", .55 * (1 - d))) for n in range(8)]
        f = 1 - S((t - queda) / .7); f and c.drawRect(skia.Rect.MakeWH(W, H), P("#ffffff", f))


def vanflutua(c, W, H, t): acampamento(c, W, H, t)
def vancai(c, W, H, t): acampamento(c, W, H, t, 1.5)


def placa(c, W, H, t):
    fundo(c, W, H, "#0f3a2a", "#1f7a4a"); u = min(W, H); cx, cy = W / 2, H * (.47 if W > H else .38); k = .8 + .2 * E(t / .5); w, h = u * .86 * k, u * .42 * k
    bloco(c, cx - w / 2 + u * .012, cy - h / 2 + u * .018, w, h, u * .035, P("#000000", .35)); bloco(c, cx - w / 2, cy - h / 2, w, h, u * .035, P("#ffffff")); c.drawRoundRect(skia.Rect.MakeXYWH(cx - w / 2 + u * .015, cy - h / 2 + u * .015, w - u * .03, h - u * .03), u * .025, u * .025, traco("#1d3f8a", u * .008))
    for a in (-.4, .4): c.drawCircle(cx + a * w, cy - h * .39, u * .012, P("#8a94a8"))
    n = int(S((t - .5) / 1.1) * 7 + .01); txt(c, "HAD YOU"[:n], cx, cy + u * .075, u * .2, "#1d3f8a", f=mono); e = E((t - 2.2) / .4); e and txt(c, "“te peguei”", cx, cy + h / 2 + u * .13, u * .075, "#ffd34d", e)


def calendario(c, W, H, t):
    fundo(c, W, H, "#1a0f3a", "#7a2a6a"); u = min(W, H); cx, cy = W / 2, H * (.46 if W > H else .38); w, h = u * .62, u * .58; meses = ("JUNHO", "JULHO", "AGOSTO", "SETEMBRO", "OUTUBRO", "NOVEMBRO"); f = min(5., t / .75); n = int(f); q = E((f - n - .55) / .45) if n < 5 else 0
    bloco(c, cx - w / 2 + u * .012, cy - h / 2 + u * .02, w, h, u * .03, P("#000000", .35)); bloco(c, cx - w / 2, cy - h / 2, w, h, u * .03, P("#ffffff")); c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(cx - w / 2, cy - h / 2, w, h), u * .03, u * .03), True); c.drawRect(skia.Rect.MakeXYWH(cx - w / 2, cy - h / 2, w, h * .26), P("#e83e6b")); c.restore()
    txt(c, meses[n], cx, cy - h * .315, u * .072, "#ffffff", 1 - q); dias = (30, 31, 31, 30, 31, 30)[n]
    for d in range(dias):
        x, y = cx - w * .40 + d % 7 * w * .133, cy - h * .13 + d // 7 * h * .125; marcado = (n == 0 and d >= 24) or 0 < n < 5 or (n == 5 and d < 19); a = E((t - .15 - (0 if n else (d - 24) * .06)) / .2) if marcado else 0
        a and c.drawCircle(x, y - u * .010, u * .030, P("#ffd34d", a * (1 - q))); txt(c, str(d + 1), x, y, u * .030, "#2a1a4a", (1 - q) * (1 if marcado else .45))
    for k in (-.3, .3): bloco(c, cx + k * w - u * .012, cy - h / 2 - u * .04, u * .024, u * .08, u * .012, P("#c9cfe0"))
    e = E((t - 4.1) / .4)
    if e: x, y = cx - w * .40 + 4 * w * .133, cy - h * .13 + 2 * h * .125 - u * .010; c.drawCircle(x, y, u * .042 * (1.5 - .5 * e), traco("#e83e6b", u * .009, e)); txt(c, "Lançamento", cx, cy + h / 2 + u * .10, u * .066, "#ffffff", e)


def caixa(c, W, H, t):
    fundo(c, W, H, "#0c1c3a", "#2a5a9a"); u = min(W, H); cx, cy = W / 2, H * (.47 if W > H else .39); q = E((t - .7) / .9); w, h = u * .42, u * .56
    x = cx - w / 2; bloco(c, x, cy - h / 2, w, h, u * .02, P("#1f6fd0")); bloco(c, x + u * .02, cy - h / 2 + u * .02, w - u * .04, h - u * .04, u * .012, P("#eef3fb"))
    k = E((t - 1.7) / .35)
    if q > .5:
        p = skia.Paint(Color4f=C("#9aa6bd", (q - .5) * 2 * (1 - .4 * k)), Style=skia.Paint.kStroke_Style, StrokeWidth=u * .006, PathEffect=skia.DashPathEffect.Make([u * .018, u * .014], 0), AntiAlias=True); c.drawCircle(x + w / 2, cy - h * .16, u * .125, p); txt(c, "sem disco", x + w / 2, cy - h * .145, u * .036, "#6a7690", (q - .5) * 2)
    if k: yy = cy + h * .13 + (1 - k) * u * .05; bloco(c, x + w * .10, yy, w * .80, h * .24, u * .014, P("#ffd34d", k)); txt(c, "CÓDIGO", x + w / 2, yy + h * .085, u * .034, "#3a2a10", k); txt(c, "XXXX-XXXX", x + w / 2, yy + h * .18, u * .048, "#3a2a10", k, mono)
    if q < 1: c.save(); c.translate(x, 0); c.scale(max(.02, 1 - q), 1); bloco(c, 0, cy - h / 2, w, h, u * .02, grad((0, cy - h / 2), (w, cy + h / 2), ["#ff5fa8", "#7a3df0"])); c.drawCircle(w / 2, cy + h * .02, u * .11, P("#ffd98a")); [c.drawRect(skia.Rect.MakeXYWH(w * .1, cy + h * (.02 + j * .05), w * .8, h * .018), P("#7a3df0")) for j in range(4)]; txt(c, "JOGO NOVO", w / 2, cy - h * .32, u * .052, "#ffffff"); c.restore()


def fatia(c, W, H, t):
    fundo(c, W, H, "#0f2a2a", "#1f7a5a"); u = min(W, H); cx, cy = W * (.36 if W > H else .5), H * (.48 if W > H else .34); R = u * .30; q = E((t - .8) / .7); ang = 108.
    for ini, var, cor_, d in ((-90 + ang, 360 - ang, "#ffc93c", 0), (-90, ang, "#ff7a4d", q)):
        m = math.radians(ini + var / 2); dx, dy = math.cos(m) * u * .06 * d, math.sin(m) * u * .06 * d; o = skia.Rect.MakeXYWH(cx + dx - R, cy + dy - R, 2 * R, 2 * R); c.drawArc(o.makeOffset(0, u * .025), ini, var, True, P("#000000", .28)); c.drawArc(o, ini, var, True, P(cor_)); o.inset(R * .12, R * .12); c.drawArc(o, ini + 3, var - 6, False, traco("#ffffff", u * .006, .5)); txt(c, "$", cx + dx + math.cos(m) * R * .55, cy + dy + math.sin(m) * R * .55 + u * .035, u * .11, "#5a3a08")
    for n, (s, sub, h_) in enumerate((("Lojas", "Sony, Microsoft e outras", "#ff7a4d"), ("Editora", "Take-Two", "#ffc93c"))):
        a = E((t - 1.4 - n * .5) / .3); x, y = (W * .60, H * (.38 + n * .20)) if W > H else (W * .20, H * (.60 + n * .085))
        if a: c.drawCircle(x, y - u * .02, u * .028, P(h_, a)); esq(c, s, x + u * .055, y, u * .066, "#ffffff", a); esq(c, sub, x + u * .055, y + u * .052, u * .036, "#d8f0e6", a)


def cinema(c, W, H, t):
    fundo(c, W, H, "#0a0612", "#241030"); u = min(W, H); cx = W / 2; w = min(W * .82, u * 1.25); h = w * .46; y = H * (.12 if W > H else .20); c.drawRect(skia.Rect.MakeXYWH(cx - w / 2, y, w, h), brilho("#9fc4ff", .5, u * .06)); c.drawRect(skia.Rect.MakeXYWH(cx - w / 2, y, w, h), grad((0, y), (0, y + h), ["#2a4aa0", "#e8734a"])); c.save(); c.clipRect(skia.Rect.MakeXYWH(cx - w / 2, y, w, h)); rn = random.Random(4)
    for k in range(40): a = rn.random() * 6.283; r = (rn.random() + t * .35) % 1; x0, y0 = cx + math.cos(a) * r * w * .6, y + h * .5 + math.sin(a) * r * h * .8; c.drawLine(x0, y0, x0 + math.cos(a) * u * .05 * r, y0 + math.sin(a) * u * .05 * r, traco("#fff2c4", u * .005, r))
    txt(c, "ESTREIA", cx, y + h * .60, h * .27 * (1 + .03 * math.sin(t * 2)), "#ffffff", 1, tf, "#ffc93c"); c.restore(); rn = random.Random(9); passo = u * .125
    for f in range(4 if W > H else 6):
        yy = y + h + u * (.11 + f * .115); n = int(W / passo) + 2
        for k in range(n):
            x = (k - .5 * (f % 2)) * passo; dy = math.sin(t * 2.4 + rn.random() * 6) * u * .004; h_ = ("#2a1a3a", "#231532", "#1c1029", "#150b20", "#100818", "#0b0511")[f]; c.drawCircle(x, yy + dy, u * .036, P(h_)); bloco(c, x - u * .052, yy + u * .038 + dy, u * .104, u * .16, u * .03, P(h_))


def controle(c, W, H, t):
    fundo(c, W, H, "#150a35", "#4a1f8a"); u = min(W, H); cx, cy = W / 2, H * (.47 if W > H else .40)
    for k in range(4): r = ((t * .35 + k / 4) % 1); c.drawCircle(cx, cy, u * (.22 + r * .55), traco(("#ff4fb0", "#35e0ff")[k % 2], u * .008, (1 - r) * .6))
    c.save(); c.translate(cx, cy + math.sin(t * 2) * u * .012); c.rotate(math.sin(t * 1.3) * 4); z = u * .86; k = skia.Path(); k.moveTo(-.28, -.20); k.cubicTo(-.12, -.26, .12, -.26, .28, -.20); k.cubicTo(.42, -.14, .50, .14, .46, .26); k.cubicTo(.42, .34, .32, .30, .24, .14); k.quadTo(0, .10, -.24, .14); k.cubicTo(-.32, .30, -.42, .34, -.46, .26); k.cubicTo(-.50, .14, -.42, -.14, -.28, -.20); k.close(); k.transform(skia.Matrix.Scale(z, z)); c.drawPath(k, brilho("#000000", .5, u * .03)); c.drawPath(k, P("#f4f5fb"))
    bloco(c, -.30 * z, -.085 * z, .15 * z, .05 * z, u * .008, P("#2a2f45")); bloco(c, -.25 * z, -.135 * z, .05 * z, .15 * z, u * .008, P("#2a2f45"))
    for n, (a, b, h_) in enumerate(((.225, -.13, "#2fc38a"), (.29, -.06, "#e83e6b"), (.225, .01, "#35a0ff"), (.16, -.06, "#ffb03a"))): p = 1 - .18 * (math.sin(t * 5 - n * 1.57) > .85); c.drawCircle(a * z, b * z, .032 * z * p, P(h_))
    for a in (-.115, .115): c.drawCircle(a * z, .055 * z, .062 * z, P("#2a2f45")); c.drawCircle(a * z + math.cos(t * 2.2 + a) * .014 * z, .055 * z + math.sin(t * 2.2 + a) * .014 * z, .042 * z, P("#4a5070"))
    bloco(c, -.09 * z, -.17 * z, .18 * z, .10 * z, u * .012, P("#35e0ff", .55 + .25 * math.sin(t * 3))); c.restore()


def fila(c, W, H, t):
    u, hz = ceu(c, W, H, ["#0b0524", "#3a1066", "#d1387f"], hz=H * (.80 if W > H else .62)); c.drawRect(skia.Rect.MakeLTRB(0, hz, W, H), P("#120a26")); lw = u * .62; x0 = W - lw - u * .04; y0 = hz - u * .50; bloco(c, x0, y0, lw, u * .50, u * .012, P("#2e1660")); bloco(c, x0 + u * .05, y0 + u * .17, lw * .50, u * .24, u * .008, P("#ffe2a0")); bloco(c, x0 + lw * .68, y0 + u * .17, lw * .22, u * .33, u * .008, P("#ffd0a0"))
    for k, h_ in enumerate(("#ff4fb0", "#35e0ff", "#ffc93c")): bloco(c, x0 + u * (.075 + k * .09), y0 + u * .22, u * .065, u * .10, u * .006, P(h_))
    p = .8 + .2 * math.sin(t * 7); txt(c, "GAMES", x0 + lw / 2, y0 + u * .12, u * .095, "#ffffff", 1, tf, "#ff4fb0"); c.drawRoundRect(skia.Rect.MakeXYWH(x0 + u * .06, y0 + u * .025, lw - u * .12, u * .12), u * .02, u * .02, traco("#ff4fb0", u * .006, p)); passo = u * .135; anda = E((t % 2.) / .7) * passo; rn = random.Random(5); n = int((x0 + lw * .7) / passo) + 2; cores = ("#35a0ff", "#ffb03a", "#2fc38a", "#e83e6b", "#8f6bff", "#ff6ec7", "#7fd0f2"); f = int(t // 2)
    for k in range(n):
        x = x0 + lw * .70 - (k + 1) * passo + anda; i = k + f; r = random.Random(i); h = u * (.25 + r.random() * .05); b = abs(math.sin(t * 9 + i)) * u * .008 if (t % 2.) < .7 else 0; bloco(c, x - u * .038, hz - h * .72 - b + u * .02, u * .076, h * .50, u * .03, P(cores[i % 7])); c.drawCircle(x, hz - h * .86 - b + u * .015, u * .033, P(("#f0c8a0", "#b07848", "#7a4a2a")[r.randrange(3)])); [c.drawLine(x + a * u, hz - h * .26 - b, x + a * u * 1.1, hz + u * .012, traco("#1a1030", u * .024)) for a in (-.017, .017)]


def compra(c, W, H, t):
    fundo(c, W, H, "#1a0f3a", "#a02a6a"); u, x, y, w, h = celular(c, W, H); cx = x + w / 2; bloco(c, x + w * .16, y + h * .10, w * .68, h * .36, u * .02, grad((x, y + h * .1), (x + w, y + h * .46), ["#ff5fa8", "#7a3df0"])); c.drawCircle(cx, y + h * .27, u * .075, P("#ffd98a")); [c.drawRect(skia.Rect.MakeXYWH(x + w * .16, y + h * (.28 + j * .045), w * .68, h * .016), P("#7a3df0")) for j in range(4)]; txt(c, "Pré-venda", cx, y + h * .55, u * .046, "#26304f"); txt(c, "R$ 449,90", cx, y + h * .645, u * .070, "#26304f"); a = 1 - .06 * math.exp(-((t - 1.6) / .12) ** 2); q = E((t - 1.75) / .25); bw = w * .76 * a; bloco(c, cx - bw / 2, y + h * .74, bw, h * .115 * a, u * .03, P("#19c39c" if q > .5 else "#e83e6b")); txt(c, "Reservado" if q > .5 else "Comprar", cx, y + h * .815, u * .048, "#ffffff")
    k = E((t - .5) / .9); dx, dy = cx + (1 - k) * u * .5, y + h * .82 + (1 - k) * u * .3; q < 1 and (c.drawCircle(dx, dy, u * .036, P("#ffffff", .55 * (1 - q))), c.drawCircle(dx, dy, u * .036, traco("#26304f", u * .005, 1 - q)))


def bolsa(c, W, H, t):
    fundo(c, W, H, "#0a1626", "#163a5a"); u = min(W, H); x0, x1 = W * .10, W * .90; ym = H * (.40 if W > H else .34); [c.drawLine(x0, H * .16 + k * u * .13, x1, H * .16 + k * u * .13, traco("#ffffff", u * .002, .14)) for k in range(6 if W > H else 8)]; rn = random.Random(8); pts = []; v = 0.
    for k in range(61): v = 0. if k == 0 else v; alvo = (0. if k < 20 else -4. * min(1, (k - 20) / 14) if k < 40 else -4. + 2.7 * min(1, (k - 40) / 14)); pts.append((x0 + (x1 - x0) * k / 60, ym - alvo * u * .072 + rn.uniform(-1, 1) * u * .010))
    f = S((t - .2) / 3.) * 60; n = int(f)
    for k in range(n): (a, b), (d, e) = pts[k], pts[k + 1]; c.drawLine(a, b, d, e, traco("#ff5a6a" if 20 <= k < 40 else "#2fd38a" if k >= 40 else "#9fc4ff", u * .012))
    c.drawCircle(*pts[n], u * .020, P("#ffffff")); y = ym + u * .42
    for m, (s, sub, h_, q) in enumerate((("quase −4%", "dia do lançamento", "#ff5a6a", E((t - 1.9) / .3)), ("+2,7%", "dia seguinte", "#2fd38a", E((t - 3.) / .3)))): x = W * ((.36, .74) if W > H else (.29, .73))[m]; txt(c, s, x, y, u * .085, h_, q); txt(c, sub, x, y + u * .06, u * .040, "#ffffff", q)


def online(c, W, H, t):
    fundo(c, W, H, "#0a0f35", "#2a2a8a"); u = min(W, H); cx, cy = W / 2, H * (.43 if W > H else .38); R = u * .25; c.drawCircle(cx, cy, R, brilho("#35a0ff", .6, u * .05)); c.drawCircle(cx, cy, R, grad((cx - R, cy - R), (cx + R, cy + R), ["#3aa0e8", "#1a3a9a"]))
    for k in range(4): a = math.cos(t * .5 + k * math.pi / 4); c.drawOval(skia.Rect.MakeLTRB(cx - R * abs(a), cy - R, cx + R * abs(a), cy + R), traco("#bfe4ff", u * .004, .6))
    for k in (-.5, 0, .5): b = R * math.sqrt(1 - k * k); c.drawLine(cx - b, cy + k * R, cx + b, cy + k * R, traco("#bfe4ff", u * .004, .6))
    for k in range(6): a = k * 1.047 + t * .3; rx, ry = (u * .62, u * .32) if W > H else (u * .38, u * .46); x, y = cx + math.cos(a) * rx, cy + math.sin(a) * ry; c.drawLine(cx + (x - cx) * .5, cy + (y - cy) * .5, x, y, traco("#ffd34d", u * .004, .5)); g = (t * .7 + k * .3) % 1; c.drawCircle(cx + (x - cx) * (.5 + .5 * g), cy + (y - cy) * (.5 + .5 * g), u * .010, P("#ffd34d")); bloco(c, x - u * .058, y - u * .040, u * .116, u * .08, u * .012, P(("#ff6ec7", "#2fc38a", "#ffb03a")[k % 3])); bloco(c, x - u * .046, y - u * .030, u * .092, u * .06, u * .006, P("#0f1540"))
    txt(c, "Data: ainda sem anúncio", cx, H * (.90 if W > H else .72), u * .058, "#ffffff", E((t - .8) / .4))


def estudio(c, W, H, t):
    fundo(c, W, H, "#141a35", "#3a4a8a"); u = min(W, H); col, lin = (6, 3) if W > H else (3, 6); dx = W / (col + .4); dy = u * .265; y0 = H * (.17 if W > H else .14); n = 0
    for l in range(lin):
        for k in range(col):
            x, y = dx * (k + .7), y0 + l * dy; r = random.Random(l * 9 + k); a = E((t - .1 - n * .07) / .25); n += 1; bloco(c, x - u * .10, y + u * .135, u * .20, u * .016, u * .006, P("#8a6a4a")); bloco(c, x - u * .080, y - u * .005, u * .16, u * .105, u * .010, P("#0b1030")); bloco(c, x - u * .072, y + u * .003, u * .144, u * .089, u * .005, P(("#ff5fa8", "#35c0e8", "#ffb25a", "#7a5af0", "#2fc38a")[r.randrange(5)], a)); c.drawRect(skia.Rect.MakeXYWH(x - u * .01, y + u * .10, u * .02, u * .036), P("#0b1030"))
            for j in range(3): b = u * (.05 + .07 * (.5 + .5 * math.sin(t * 2.2 + r.random() * 6 + j))); c.drawRect(skia.Rect.MakeXYWH(x - u * .062, y + u * (.018 + j * .024), b, u * .010), P("#ffffff", .75 * a))
            c.drawCircle(x, y + u * .118 + math.sin(t * 2 + n) * u * .002, u * .030, P(("#2a1a14", "#5a3a20", "#1a1420")[r.randrange(3)])); bloco(c, x - u * .045, y + u * .145, u * .09, u * .07, u * .025, P(("#4a6ad0", "#c04a6a", "#3a8a6a")[r.randrange(3)]))


def clube(c, W, H, t):
    fundo(c, W, H, "#0d0424", "#3a0f5a"); u = min(W, H); cx = W / 2; chao = H * (.62 if W > H else .56); gx, gy, R = cx, H * (.20 if W > H else .17), u * .085; cores = ("#ff4fb0", "#35e0ff", "#ffc93c", "#8f6bff")
    for k in range(6):
        x = W * (.08 + .168 * k); a = math.sin(t * 1.1 + k * 1.3) * .45; L = H * .95; f = skia.Path(); f.moveTo(x, -u * .02); f.lineTo(x + math.sin(a - .07) * L, math.cos(a - .07) * L); f.lineTo(x + math.sin(a + .07) * L, math.cos(a + .07) * L); f.close(); c.drawPath(f, P(cores[k % 4], .20 + .10 * math.sin(t * 3 + k)))
    c.drawLine(gx, 0, gx, gy - R, traco("#c9cfe0", u * .004)); c.drawCircle(gx, gy, R * 1.3, brilho("#bfe4ff", .5, u * .04)); c.drawCircle(gx, gy, R, P("#7f8bb0")); c.save(); c.clipPath(skia.Path().addCircle(gx, gy, R), True); rn = random.Random(3)
    for l in range(8):
        for k in range(10): z = .35 + .65 * abs(math.sin(t * 2.2 + rn.random() * 6)); c.drawRect(skia.Rect.MakeXYWH(gx - R + (k + (t * .6) % 1 - 1) * R * .25, gy - R + l * R * .25, R * .22, R * .22), P(("#ffffff", "#bfe4ff", "#ffb8e4")[(k + l) % 3], z))
    c.restore(); pw = min(W * .80, u * 1.1); c.drawRect(skia.Rect.MakeXYWH(cx - pw / 2, chao - u * .05, pw, u * .10), P("#1c0a3a")); c.drawRect(skia.Rect.MakeXYWH(cx - pw / 2, chao - u * .05, pw, u * .008), P("#ff4fb0"))
    for k in range(16): h = u * (.04 + .15 * abs(math.sin(t * (2.6 + k % 3 * .5) + k * .9))); c.drawRect(skia.Rect.MakeXYWH(cx - pw / 2 + (k + .2) * pw / 16, chao - u * .05 - h, pw / 16 * .6, h), P(cores[k % 4], .85))
    rn = random.Random(6); passo = u * .13
    for f in range(4 if W > H else 7):
        y = chao + u * (.14 + f * .105); h_ = ("#241046", "#1d0c3a", "#160930", "#100624", "#0b041a", "#070212", "#04010c")[f]
        for k in range(int(W / passo) + 2):
            x = (k - .5 * (f % 2)) * passo; b = abs(math.sin(t * 4.2 + rn.random() * 1.2)) * u * .022; c.drawCircle(x, y - b, u * .036, P(h_)); bloco(c, x - u * .052, y + u * .036 - b, u * .104, u * .20, u * .03, P(h_))
            if rn.random() < .30: [c.drawLine(x + a * u * .045, y + u * .06 - b, x + a * u * .062, y - u * .085 - b, traco(h_, u * .020)) for a in (-1, 1)]


CENAS={"noite":(8,lambda c,W,H,t:cidade(c,W,H,t,"noite")),"sol":(8,lambda c,W,H,t:cidade(c,W,H,t,"sol")),"retro":(8,lambda c,W,H,t:cidade(c,W,H,t,"retro")),"retron":(8,lambda c,W,H,t:cidade(c,W,H,t,"retron")),"zera":(8,zera),"painel":(8,painel),"botoes":(8,botoes),"codigo":(8,codigo),"garagem":(8,garagem),
    **{f.__name__:(8,f) for f in (terminal,estoque,tokens,contrato,medidor,cartao,cobranca,pagou,nuvem,confere,rede,torneira,moedas,praia,predios,helicoptero,ovni,registro,destranca,relogio,escudo,vanflutua,vancai,placa,calendario,caixa,fatia,cinema,controle,fila,compra,bolsa,online,estudio,clube)}}
def quadro(nome,W,H,t):
    s,fn=CENAS[nome]
    if nome.startswith("retro"):
        w,h=(480,270) if W>H else (270,480); sf=skia.Surface(w,h); fn(sf.getCanvas(),w,h,t); a=sf.toarray(colorType=skia.kRGBA_8888_ColorType)[...,:3]; a=(a//24*24+10).clip(0,255).astype(np.uint8); a=a.repeat(4,0).repeat(4,1); a[::4]=(a[::4]*.82).astype(np.uint8); return np.ascontiguousarray(a)
    sf=skia.Surface(W,H); fn(sf.getCanvas(),W,H,t); return np.ascontiguousarray(sf.toarray(colorType=skia.kRGBA_8888_ColorType)[...,:3])


def arquivo(nome, vertical=False):
    """Caminho do vídeo da animação; desenha na primeira vez (cerca de um minuto) e guarda."""
    if nome not in CENAS:
        return None
    destino = PASTA / f"{nome}{'_v' if vertical else ''}.mp4"
    if not destino.exists():
        PASTA.mkdir(parents=True, exist_ok=True)
        w, h = (1080, 1920) if vertical else (1920, 1080)
        rascunho = destino.with_suffix(".parte.mp4")
        ff = subprocess.Popen([ferramenta("ffmpeg"), "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-",
                               "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", str(rascunho)], stdin=subprocess.PIPE)
        for n in range(CENAS[nome][0] * FPS):
            ff.stdin.write(quadro(nome, w, h, n / FPS).tobytes())
        ff.stdin.close()
        if ff.wait():
            return None
        rascunho.replace(destino)
    return str(destino)
