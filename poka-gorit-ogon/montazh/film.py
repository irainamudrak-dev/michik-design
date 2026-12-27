import numpy as np,cv2,sys,subprocess
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1); W,H=1080,1920; FPS=24
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,np.float32)-a)/(b-a),0,1))
y,x=np.mgrid[0:H,0:W].astype(np.float32)
rg=np.random.default_rng(5)
def tile(s,n=1024):
    a=cv2.copyMakeBorder(rg.standard_normal((n,n)).astype(np.float32),128,128,128,128,cv2.BORDER_WRAP); a=cv2.GaussianBlur(a,(0,0),s)[128:-128,128:-128]; return a/a.std()
N1,N2,N3=tile(34),tile(15),tile(6)
def nz(T,u,v): return cv2.remap(T,(u%1023).astype(np.float32),(v%1023).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
def load(f,w=None,box=None):
    i=cv2.imread(f)
    if box: i=i[box[1]:box[3],box[0]:box[2]]
    if w: i=cv2.resize(i,(w,round(i.shape[0]*w/i.shape[1])),interpolation=cv2.INTER_AREA)
    return i[...,::-1].astype(np.float32)/255
def cam(z,cx,cy,px=0,py=0): # screen -> source coordinates, zoom about (cx,cy)
    return cx+(x-cx)/z+px,cy+(y-cy)/z+py
R=lambda im,mx,my,b=cv2.BORDER_REFLECT:cv2.remap(im,mx.astype(np.float32),my.astype(np.float32),cv2.INTER_LINEAR,borderMode=b)
def dots(L,im):
    ov=np.zeros((H,W,3),np.float32)
    for px,py,rad,c in L:
        r_=int(rad*3)+1; X0,Y0=int(px)-r_,int(py)-r_; a0,b0,a1,b1=max(X0,0),max(Y0,0),min(X0+2*r_+1,W),min(Y0+2*r_+1,H)
        if a0<a1 and b0<b1: ov[b0:b1,a0:a1]+=np.exp(-((x[b0:b1,a0:a1]-px)**2+(y[b0:b1,a0:a1]-py)**2)/(2*rad**2))[...,None]*np.asarray(c,np.float32)
    return im+ov*(1-.5*np.clip(im,0,1))
GOLD=np.array([1.35,.78,.28])
def flick(t): return .09*np.sin(2*np.pi*.55*t)+.05*np.sin(2*np.pi*1.7*t+1)+.035*np.sin(2*np.pi*3.3*t+2)
EM=[(rg.uniform(0,3.4),rg.uniform(0,1),rg.uniform(120,260),rg.uniform(0,6.3),rg.uniform(1.3,3.2),rg.uniform(.5,1)) for _ in range(150)]
def embers(t,n,x0,x1,y0,k=1,spread=1):
    o=[]
    for t0,u,v,ph,s,a in EM[:n]:
        g=(t-t0)%3.4; o.append((x0+u*(x1-x0)+spread*(26*np.sin(g*1.9+ph)+14*np.sin(g*4.1+ph*2)),y0-g*v,s,GOLD*a*k*np.sin(np.pi*g/3.4)**.7))
    return o
def flames(t,h0,k): # rising procedural fire from the bottom edge
    v=nz(N1,x*1.1+30*np.sin(t),y*.55+t*330)*.55+nz(N2,x*1.0,y*.6+t*470)*.35+nz(N3,x,y*.7+t*600)*.12
    f=np.clip((y-(H-h0))/h0,-.6,1)*1.55-.62+v*.42; f=np.clip(f,0,1)
    f=cv2.GaussianBlur(f,(0,0),2.6)*(.80+.16*nz(N2,x,y*.6+t*520)); return np.stack([ss(0,.6,f),ss(.05,1.1,f)*.74,ss(.4,1.3,f)*.42],-1)*k
def fin(im,t,fi=0): 
    im=im+np.random.default_rng(int(t*FPS)+977).normal(0,.008,(H,W,1)); return (np.clip(im,0,1)*255).astype(np.uint8)
def firewarp(im,mask,mx,my,t,A,sc=1.0):
    m=R(mask,mx,my); a=nz(N1,mx*1.0,my*.7+t*210)*.6+nz(N2,mx,my*.7+t*300)*.5; b=nz(N1,mx+400,my*.7+t*210)*.6+nz(N2,mx+300,my*.8+t*300)*.4
    return R(im,mx+m*a*A,my+m*b*A*1.5),m
hot=lambda im,a=.45,b=.8:cv2.GaussianBlur(ss(a,b,im[...,0])*ss(.12,.42,im[...,0]-im[...,2]),(0,0),6)
# ---------- 2 elder
def S2():
    im=load('elder.png',W)[:H]; im=cv2.copyMakeBorder(im,0,max(0,H-im.shape[0]),0,0,cv2.BORDER_REPLICATE)
    prot=np.exp(-np.maximum(((x-620)/165)**2+((y-400)/235)**2-0,0)**2*.9); body=np.exp(-(((x-560)/250)**2+((y-1150)/420)**2)**2)
    mask=np.clip(hot(im)*1.1+.10,0,1)*(1-prot)*(1-.55*body); beard=np.exp(-((x-690)/85)**2-((y-930)/260)**2); mask=np.maximum(mask,beard*.45)
    soft=cv2.GaussianBlur(im,(0,0),38); lum=soft.mean(2,keepdims=True); ghost=np.concatenate([lum*1.25,lum*.62,lum*.20],-1)
    warm=hot(im,.3,.8)
    def f(t):
        z=1.0+.13*ss(0,9.5,t)*1+.0; mx,my=cam(z,620,430); fl=flick(t)
        rev=float(ss(.7,3.6,t)); A=7+20*(1-rev)
        mk=np.clip(mask+(1-rev)*.5,0,1); g,m=firewarp(im,mk,mx,my,t,A)
        th=nz(N1,x*.9,y*.7+t*150)*.16+nz(N2,x,y*.8+t*230)*.10; k=ss(-.38,.38,rev*1.9-.45-(((x-600)/900)**2+((y-560)/1500)**2)*.5+th)[...,None]
        gh=(.62+.38*rev)*R(ghost,mx+nz(N1,x,y*.6+t*260)*40,my)*(.8+fl)
        o=gh*(1-k)+g*k*(1+(R(warm,mx,my)*fl*1.1)[...,None]*np.array([1,.85,.6]))
        o=o+flames(t,1150-650*rev,(.85-.55*rev)*(1+fl))*(1-.6*np.clip(o,0,1))
        o=dots(embers(t,120,-40,1120,1950,1.0),o); return fin(o,t)
    return f
# ---------- 3 / 5 family
def fam():
    im=cv2.imread('family.png')[...,::-1].astype(np.float32)/255; hh,ww=im.shape[:2]; yy,xx=np.mgrid[0:hh,0:ww].astype(np.float32)
    e=np.exp(-np.maximum((((xx-1062)/125)**2+((yy-1175)/170)**2),0)**2)
    reg=cv2.GaussianBlur(cv2.fillPoly(np.zeros((hh,ww),np.float32),[np.array([[690,1420],[760,1180],[900,960],[1130,930],[1330,1180],[1290,1360],[1400,1500],[1360,1690],[790,1690]])],1),(0,0),30)
    hand=np.exp(-((xx-1310)/110)**4-((yy-1470)/75)**4); mask=hot(im,.5,.85)*reg*(1-e)*(1-hand); return im,mask,cv2.GaussianBlur(hot(im,.25,.7),(0,0),6),reg
def Sf(z0,z1,c0,c1,T,em,amp):
    im,mask,warm,reg=fam()
    def f(t):
        p=float(ss(-.5,T+.5,t)); z=z0+(z1-z0)*p; cx=c0[0]+(c1[0]-c0[0])*p; cy=c0[1]+(c1[1]-c0[1])*p; s=(2628/H)/z
        cx=np.clip(cx,W/2*s,1855-W/2*s); cy=np.clip(cy,H/2*s,2627-H/2*s)
        mx,my=cx+(x-W/2)*s,cy+(y-H/2)*s; fl=flick(t+3)
        g,m=firewarp(im,mask,mx,my,t,amp); o=g*(1+(R(warm,mx,my)*fl*1.3)[...,None]*np.array([1,.85,.6]))
        ex,ey=(1060-cx)/s+W/2,(1380-cy)/s+H/2; q=1/s
        o+=(np.exp(-((x-ex)/(430*q))**2-((y-ey)/(420*q))**2)*(.05+fl*.35))[...,None]*np.array([1,.55,.18])
        o=dots(embers(t,em,ex-250*q,ex+230*q,ey+190*q,1.0,q*.8),o); return fin(o,t)
    return f
# ---------- 4 juniper
def S4():
    d=np.load('juniper.npz'); j,a=d['rgb'],d['a']; gr_=j.mean(2,keepdims=True); j=(gr_+(j-gr_)*.55)*np.array([.86,.80,.74],np.float32); j=j*(.45+.75*np.exp(-((x-520)/430)**2-((y-1480)/330)**2))[...,None]+(j*np.exp(-((x-520)/250)**2-((y-1470)/200)**2)[...,None])*np.array([.75,.38,.10],np.float32)
    far=ss(1330,1180,y)*0+np.clip((1420-y)/420,0,1); near=np.clip((y-1700)/200,0,1)
    pj=np.dstack([j*a[...,None],a]); b1=cv2.GaussianBlur(pj,(0,0),5); b2=cv2.GaussianBlur(pj,(0,0),9); 
    pj=pj*(1-far-near).clip(0,1)[...,None]+b1*far[...,None]+b2*near[...,None]
    g1=np.exp(-((x-900)/520)**2-((y-330)/560)**2)[...,None]*np.array([.13,.23,.40])+np.exp(-((x-420)/620)**2-((y-1560)/420)**2)[...,None]*np.array([.26,.13,.045])+np.array([.018,.026,.045])
    win=cv2.GaussianBlur(((abs(x-880)<150)&(abs(y-330)<190)&(abs(x-880)>8)&(abs(y-330)>8)).astype(np.float32),(0,0),22); g1=g1+cv2.GaussianBlur(win,(0,0),60)[...,None]*np.array([.08,.14,.24])
    # lyre scroll, a mirrored pair of spirals
    th=np.linspace(0,1,260); arm=[]
    for s_ in (-1,1):
        P=[]
        for u in th:
            if u<.42: v=u/.42; P.append((s_*(7+77*v*v*(3-2*v)+26*np.sin(np.pi*v)**2),300-330*v))
            else:
                v=(u-.42)/.58; v=min(max(v,0),1); r_=105*(1-v)**.8+9; an=v*2.45*np.pi; P.append((s_*(198-r_*np.cos(an)),-30-r_*np.sin(an)))
        arm.append(np.array(P))
    ex,ey=520,1470
    def f(t):
        z=1+.08*ss(-.5,7,t); mx,my=cam(z,540,1500); fl=flick(t+1)
        o=R(g1.astype(np.float32),mx,my)
        # smoke plume
        h=np.clip((ey-y)/1400,0,1); cx=ex+60*np.sin(y*.004+t*.5)*h+nz(N1,y*0+77,y*.35+t*60)*46*h; wd=26+250*h**1.1
        wx=x+nz(N1,x*.6,y*.45+t*85)*60*h+nz(N2,x*.7,y*.5+t*110)*20*h
        s=nz(N1,wx*1.25,y*.5+t*120)*.6+nz(N2,wx*1.2,y*.45+t*150)*.45; fil=np.exp(-(s/.42)**2)
        dens=np.exp(-((wx-cx)/wd)**2)*ss(0,.03,h)*(1-ss(.55,1,h))*(.25+.75*fil)*.50
        tint=np.array([.62,.68,.78])*(1-np.exp(-((y-ey)/330)**2))[...,None]+np.array([.95,.70,.45])*np.exp(-((y-ey)/330)**2)[...,None]
        o=o*(1-dens[...,None]*.6)+dens[...,None]*tint
        J=R(pj,mx,my); lit=1+fl*1.2; o=o*(1-J[...,3:4])+J[...,:3]*1.15*np.array([lit,1+fl*.8,1])
        d2=np.exp(-((wx-cx)/wd)**2)*np.exp(-((y-ey+40)/70)**2)*.35; o=o*(1-d2[...,None])+d2[...,None]*np.array([.9,.68,.45])
        L=[(ex+dx,ey+dy,s_,np.array([1.5,.55,.14])*(.7+fl*2)*k) for dx,dy,s_,k in ((0,6,7,.9),(-9,10,4,.8),(10,3,4,.8),(2,4,28,.28))]
        # ornament grows in the smoke as golden dust
        on=ss(1.3,3.6,t); off=1-ss(5.0,6.3,t); ln=np.zeros((H,W),np.float32); n=int(on*259)
        for ia,A in enumerate(arm):
            Q=A[:n+1]*1.05+[540,640]; w1=np.array([4*np.sin(t*1.1+Q[:,1]*.02),5*np.sin(t*.8+Q[:,0]*.018)]).T; Q=Q+w1
            if n>2: cv2.polylines(ln,[np.round(Q*16).astype(np.int32)],False,1.0,3,cv2.LINE_AA,4)
            rr=np.random.default_rng(40+ia)
            for i in range(0,n,2):
                jx,jy=rr.normal(0,3.2,2); tw=.5+.5*np.sin(t*rr.uniform(2,5)+rr.uniform(0,6)); L.append((Q[i,0]+jx,Q[i,1]+jy-3*max(0,t-5),rr.uniform(1.1,2.3),GOLD*tw*.75*off))
        if n>2:
            q=cv2.GaussianBlur(ln,(0,0),1.6)*.35+cv2.GaussianBlur(ln,(0,0),9)*1.1+cv2.GaussianBlur(ln,(0,0),30)*1.4
            o=o+(q*off)[...,None]*np.array([.95,.66,.34])*.62
        o=dots(L+embers(t,22,ex-60,ex+60,ey,.7,1.6),o); return fin(o*ss(-.3,.4,t),t)
    return f
# ---------- 6 spark
def S5():
    k=W/1392; im=load('spark_c.png',W); sk=(ss(860,780,y[:im.shape[0]]) if im.shape[0]<=H else ss(860,780,np.mgrid[0:im.shape[0],0:W][0].astype(np.float32)))[...,None]*1.0; bl=cv2.GaussianBlur(im[...,2],(0,0),2); cap=np.stack([np.minimum(im[...,0],bl*.62),np.minimum(im[...,1],bl*.80),im[...,2]],-1); yq,xq=np.mgrid[0:im.shape[0],0:W].astype(np.float32); pt=(np.exp(-(((xq-790)/230)**2+((yq-560)/300)**2)**2)*(yq<840))[...,None]; cap=np.stack([np.minimum(cap[...,0],bl*.44),np.minimum(cap[...,1],bl*.60),np.minimum(cap[...,2],cv2.GaussianBlur(im[...,2],(0,0),40)*1.5)],-1)*pt+cap*(1-pt); im=im*(1-sk)+cap*sk; im=cv2.copyMakeBorder(im,0,0,0,0,cv2.BORDER_REFLECT); hh=im.shape[0]
    C=np.array([(300,1480),(330,1290),(420,1010),(600,800),(780,560),(930,520),(1010,700),(975,1010),(958,1168)],float) # chimney -> sky -> lit window
    def path(u):
        u=np.clip(u,0,1)*(len(C)-1); i=int(min(u,len(C)-2)); f=u-i; P=[C[max(i-1,0)],C[i],C[i+1],C[min(i+2,len(C)-1)]]
        return .5*((2*P[1])+(-P[0]+P[2])*f+(2*P[0]-5*P[1]+4*P[2]-P[3])*f*f+(-P[0]+3*P[1]-3*P[2]+P[3])*f**3)
    pr=lambda s:(lambda v:.75*v+.25*v*v*(3-2*v))(np.clip((s-.35)/4.3,0,1))
    rr=np.random.default_rng(3); Q=[(s,rr.normal(0,7,2),rr.normal(0,16,2),rr.uniform(1.2,3.4),rr.uniform(.35,1),rr.uniform(.8,2.3)) for s in np.arange(.35,4.7,.011)]
    sn=[(rr.uniform(-60,W+60),rr.uniform(0,H),rr.uniform(1.1,3.2),rr.uniform(45,95),rr.uniform(.25,.6),rr.uniform(0,6.3)) for _ in range(230)]+[(rr.uniform(-60,W+60),rr.uniform(0,H),rr.uniform(9,16),170,.14,0) for _ in range(12)]
    smk=np.exp(-((x-330)/120)**2-((y-1220)/190)**2)*(1-ss(1345,1375,y))
    def f(t):
        z=1.02+.16*ss(0,6,t); fx,fy=640,1000; mx,my=cam(z,fx,fy); n=nz(N1,mx,my*.6+t*70); n2=nz(N2,mx+200,my*.6+t*90); sm=R(smk,mx,my)
        g=R(im,mx+sm*(n*20+n2*8),my+sm*n2*8); T=lambda p:((p[0]-fx)*z+fx,(p[1]-fy)*z+fy)
        L=[]
        for s,o0,v,rad,a,life in Q:
            g_=t-s
            if 0<g_<life: p=path(pr(s))+o0+v*g_+np.array([0,9*g_*g_]); X,Y=T(p); L.append((X,Y,rad,GOLD*a*(1-g_/life)**1.3*(.7+.3*np.sin(g_*22+s*90))))
        u=pr(t); X,Y=T(path(u)); al=float(ss(.3,.6,t)*(1-ss(4.65,4.9,t))); pu=1+.12*np.sin(t*17)
        for rad,c in ((5,[1.6,1.35,.95]),(15,[.95,.55,.18]),(60,[.30,.16,.05]),(190,[.10,.05,.015])): L.append((X,Y,rad*pu,np.array(c)*al))
        for sx,s,v,a in (): pass
        fl_=float(ss(4.55,4.85,t)); X,Y=T((958,1168))
        if fl_>0: k_=fl_*(.55+.6*np.exp(-(t-4.75)**2*9)); L+= [(X,Y,22,np.array([1.2,.75,.3])*k_),(X,Y,95,np.array([.5,.27,.09])*k_)]
        for sx,sy,s,v,a,ph in sn: L.append(((sx-v*.3*t+12*np.sin(t*.9+ph))%(W+120)-60,(sy+v*t)%(H+60)-30,s,np.array([.8,.88,1])*a))
        return fin(dots(L,g),t)
    return f
# ---------- 7 woman
def S6():
    im=load('woman_c.png',W); im=im[:H] if im.shape[0]>=H else cv2.copyMakeBorder(im,0,H-im.shape[0],0,0,cv2.BORDER_REPLICATE)
    wx_,wt,hw=533.,1090.,28.; TL=2.75
    r_=np.random.default_rng(4); NF=[(lambda n:n/n.std())(cv2.GaussianBlur(r_.standard_normal((1900,200)).astype(np.float32),(0,0),s)) for s in (20,9)]
    x0,x1,y0,y1=433,633,900,1110; fX,fY=x[y0:y1,x0:x1],y[y0:y1,x0:x1]
    warm=np.clip((im[...,0]-im[...,2])*1.9,0,1); warm=cv2.GaussianBlur(warm,(0,0),3); dist=np.exp(-((x-533)**2/520**2+(y-1000)**2/640**2)); reach=np.clip(.35+.65*dist,0,1)*np.clip(warm+.15,0,1)
    blue=ss(.02,.12,im[...,2]-im[...,0])*(x>700)*(y<1000); blue=cv2.GaussianBlur(cv2.erode(blue.astype(np.float32),np.ones((5,5))),(0,0),3)
    sn=[(r_.uniform(700,W+40),r_.uniform(0,1050),r_.uniform(2.2,5),r_.uniform(40,80),r_.uniform(.18,.42),r_.uniform(0,6.3)) for _ in range(75)]
    def flame(t,gr):
        g=(1+.035*np.sin(2*np.pi*t*.9)+.03*np.sin(2*np.pi*t*2.3+1)); Ht=120*g*gr; v=(wt+4-fY)/max(Ht,1); vv=np.clip(v,0,1); sway=5*np.sin(2*np.pi*t*.37)+2.5*np.sin(2*np.pi*t*.83+2)
        n=lambda k,sp:cv2.remap(NF[k],(fX-x0)*.8+5,((fY-y0)+(t*95)*sp).astype(np.float32),cv2.INTER_LINEAR)
        cx=wx_+sway*vv**1.6+vv**1.2*(n(0,1)*5+n(1,1.5)*2); prof=hw*(.35+.65*gr)*(1.02+.10*np.sin(np.pi*np.clip(vv*1.6,0,1)))*(1-vv**1.45)**.95
        f=np.clip(np.where((v>0)&(v<1),1-np.abs(fX-cx)/np.maximum(prof,.6),-1),-1,1); a=ss(-.02,.42,f)*ss(0,.10,v); core=ss(.25,.85,f)*ss(.04,.25,v)*(1-ss(.55,.95,v))
        c=np.stack([np.ones_like(a),.50+.36*ss(.05,.6,f)+.10*core,.10+.24*ss(.2,.8,f)+.42*core],-1); al=a*(.55+.45*ss(.05,.3,v))
        return cv2.GaussianBlur(c*al[...,None]*1.05,(0,0),1.2),cv2.GaussianBlur(al,(0,0),1.2)
    S=[(1010,250),(900,420),(760,760),(600,960),(533,1072)]; S=np.array(S,float)
    def path(u):
        u=np.clip(u,0,1)*(len(S)-1); i=int(min(u,len(S)-2)); f=u-i; P=[S[max(i-1,0)],S[i],S[i+1],S[min(i+2,len(S)-1)]]
        return .5*((2*P[1])+(-P[0]+P[2])*f+(2*P[0]-5*P[1]+4*P[2]-P[3])*f*f+(-P[0]+3*P[1]-3*P[2]+P[3])*f**3)
    pr=lambda s:float(ss(.3,TL,s))
    Q=[(s,r_.normal(0,3,2),r_.normal(0,9,2),r_.uniform(1,2.2),r_.uniform(.3,.8),r_.uniform(.5,1.3)) for s in np.arange(.3,TL,.022)]
    def f(t):
        gr=float(ss(TL-.05,TL+1.1,t)); fl=flick(t+5)*.55*gr; li=.50+.50*float(ss(TL,TL+1.5,t))
        o=im*(1-(1-li)*(.35+.65*reach)[...,None]*np.array([.92,.97,.9]))*(1+(reach*fl)[...,None]*np.array([1.1,.9,.6]))
        a=nz(N1,x*0+20,y*0+t*40); 
        L=[]
        for sx,sy,s,v,al,ph in sn: L.append((sx+10*np.sin(t*.8+ph)-v*.2*t%50,(sy+v*t)%1050,s,np.array([.75,.85,1])*al))
        o=o*(1-blue[...,None])+dots(L,o)*blue[...,None]
        if gr>0:
            c,al=flame(t,gr); r=o[y0:y1,x0:x1]; r[:]=r*(1-.85*al[...,None])+c
            o=o+((np.exp(-((x-533)**2+(y-1030)**2)/110**2)*.20+np.exp(-((x-533)**2+(y-1030)**2)/330**2)*.13)*(gr+fl*1.5))[...,None]*np.array([1,.55,.18])
        L=[]
        for s,o0,v,rad,a_,life in Q:
            g_=t-s
            if 0<g_<life: p=path(pr(s))+o0+v*g_; L.append((p[0],p[1],rad,GOLD*a_*(1-g_/life)))
        k=float(ss(.25,.6,t)*(1-ss(TL,TL+.25,t)))
        if k>0:
            p=path(pr(t)); L+=[(p[0],p[1],rad,np.array(c)*k) for rad,c in ((4,[1.6,1.35,.95]),(12,[.9,.5,.16]),(55,[.26,.14,.04]))]
        b=float(np.exp(-((t-TL-.12)/.22)**2)); L+=[(533,1065,60,np.array([.7,.4,.14])*b)]
        o=dots(L+[(p,1020+(q-1020)*.28,s,c*gr*.8) for p,q,s,c in embers(t,9,505,560,1020,.7,.5)],o).astype(np.float32)
        z=1.0+.10*ss(-.5,9.4,t); mx,my=cam(z,560,900); return fin(R(o,mx,my),t)
    return f
def S1():
    s=open('s1.py').read().split("k=int(sys.argv[1])")[0].replace('p=t/9;','p=t/10.6;'); g={}; exec(s,g); return g['frame']
SC={'1':(S1,9.7),'2':(S2,8.4),'3':(lambda:Sf(1.0,1.16,(760,1314),(960,1290),10.2,60,13),10.2),'4':(S4,5.7),'5':(lambda:Sf(1.55,1.95,(1060,1270),(1060,1200),4.2,80,15),4.2),'6':(S5,5.7),'7':(S6,8.2)}
D=.7
if __name__=='__main__':
    n=sys.argv[1]; mk,T=SC[n]; f=mk()
    if sys.argv[2]=='p':
        cv2.imwrite(f'p{n}.png',np.hstack([cv2.resize(f(float(t)),(400,711),interpolation=cv2.INTER_AREA) for t in sys.argv[3:]])[...,::-1]); sys.exit()
    k,K=int(sys.argv[2]),int(sys.argv[3]); tot=round((T+D)*FPS); a,b=tot*k//K,tot*(k+1)//K
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-preset','veryfast','-crf','13','-pix_fmt','yuv420p',f'c{n}_{k}.mp4'],stdin=subprocess.PIPE)
    for i in range(a,b): p.stdin.write(f(i/FPS).tobytes())
    p.stdin.close(); p.wait()
