#!/usr/bin/env python3
"""Raymarcher de la escena 3D -> bitmap multicolor C64 (160x200)."""
import sys, itertools
import numpy as np
from PIL import Image
from c64 import *
OUT = sys.argv[1]; PREV = sys.argv[2] if len(sys.argv) > 2 else None
W, H = 160, 200
rng = np.random.RandomState(26)

# ---------------------------------------------------------------- SDF basicos
def box(p, c, b, r=0.):
    q = np.abs(p-np.array(c))-np.array(b)+r
    return np.linalg.norm(np.maximum(q,0),axis=1)+np.minimum(q.max(1),0)-r
def sph(p, c, r): return np.linalg.norm(p-np.array(c),axis=1)-r
def cap(p, a, b, r):
    a,b=np.array(a,float),np.array(b,float); pa=p-a; ba=b-a
    h=np.clip(pa@ba/(ba@ba),0,1)[:,None]; return np.linalg.norm(pa-ba*h,axis=1)-r
def cone(p, c, r, h):     # base en c, altura h
    q=p-np.array(c); d=np.hypot(q[:,0],q[:,2]); s=np.hypot(r,h)
    return np.maximum((d*h+(q[:,1]-h)*r)/s, -q[:,1])
def cyl(p, c, r, h):
    q=p-np.array(c); return np.maximum(np.hypot(q[:,0],q[:,2])-r, np.abs(q[:,1])-h)
def to_local(p, o, ang):
    q=p-np.array(o); c,s=np.cos(ang),np.sin(ang)
    return np.stack([q[:,0]*c-q[:,2]*s, q[:,1], q[:,0]*s+q[:,2]*c],1)
def to_world(q, o, ang):
    q=np.atleast_2d(np.array(q,float)); c,s=np.cos(ang),np.sin(ang)
    return np.stack([q[:,0]*c+q[:,2]*s, q[:,1], -q[:,0]*s+q[:,2]*c],1)+np.array(o)

SNOW,WALL,TREE,TRUNK,SMAN,CARROT,COAL,HAT,SCARF,SIGN,POST,BRICK,FWALL,FROOF,STICK,PINE,SKY,DOORSTEP = range(18)
HO, HA = (-0.85,0.0,11.6), np.radians(33)      # casa (origen, giro)
HW, HD, HH, RH = 1.12, 1.35, 1.15, 1.25        # semiancho, semifondo, alto pared, alto tejado
SO = (1.17,0.0,8.5)                           # muneco
TO = (1.75,0.0,14.2)                           # arbol
GO, GA = (3.92,0.0,10.3), np.radians(-10)      # letrero
TIERS=[(0.45,1.62,1.75),(1.35,1.32,1.55),(2.2,1.0,1.4),(3.0,.7,1.35)]
FAR=[(-1.7,27,1.35,.5),(6.4,27,1.45,.45),(9.6,28,1.6,-.45),(12.6,27,1.4,.4),(1.0,29,1.2,-.4)]
PINES=[(-3.2,26,2.0),(.2,27,2.2),(8.0,27.5,2.4),(11.2,28,2.6),(13.9,27,2.4),(5.0,28,2.0),(-6.9,8.9,1.0)]
for i in range(6): PINES.append((rng.uniform(-6,14),rng.uniform(25,33),rng.uniform(1.4,2.2)))

def roofd(l, w, h, d, base, th):
    ax=np.abs(l[:,0]); n=np.array([h,w])/np.hypot(h,w)
    dist=(ax*n[0]+(l[:,1]-base-h)*n[1])
    return np.maximum(np.maximum(np.abs(dist)-th, np.abs(l[:,2])-d), ax-w*1.17)
def scene(p):
    ds=[]; ms=[]
    def add(d,m): ds.append(d); ms.append(m)
    add((p[:,1]-ground(p[:,0],p[:,2]))*.62, SNOW)
    l=to_local(p,HO,HA)
    body=box(l,(0,HH/2,0),(HW,HH/2+.1,HD))
    n=np.array([RH,HW])/np.hypot(RH,HW)
    gab=np.maximum(np.maximum(np.abs(l[:,0])*n[0]+(l[:,1]-HH-RH)*n[1], HH-.05-l[:,1]), np.abs(l[:,2])-HD)
    add(np.minimum(body,gab),WALL)
    add(roofd(l,HW,RH,HD+.24,HH+.10,.10),SNOW)
    add(box(l,(.55,2.15,.35),(.17,.55,.17)),BRICK)
    add(box(l,(.55,2.74,.35),(.22,.07,.22),.04),SNOW)
    add(box(l,(0,.05,-HD-.25),(.42,.07,.25)),DOORSTEP)
    t=1e9
    wob=.07*np.cos(9*np.arctan2(p[:,2]-TO[2],p[:,0]-TO[0]))
    for y,r,h in TIERS: t=np.minimum(t,cone(p,(TO[0],y,TO[2]),r,h)*.8+wob*.6)
    add(t,TREE); add(cyl(p,(TO[0],.2,TO[2]),.2,.5),TRUNK)
    x,y,z=SO
    b=np.minimum(sph(p,(x,.42,z),.52),sph(p,(x,1.08,z),.37)); add(np.minimum(b,sph(p,(x,1.62,z),.33)),SMAN)
    add(cap(p,(x-.05,1.60,z-.3),(x-.24,1.56,z-.55),.05),CARROT)
    coal=1e9
    for c in [(-.17,1.73,-.27),(.10,1.73,-.29),(-.05,1.12,-.36),(-.05,.92,-.35),(-.05,.55,-.50)]:
        coal=np.minimum(coal,sph(p,(x+c[0],c[1],z+c[2]),.05))
    add(coal,COAL)
    add(np.minimum(cyl(p,(x,1.93,z),.34,.035),cyl(p,(x,2.1,z),.21,.17)),HAT)
    add(np.minimum(cyl(p,(x,1.33,z),.29,.06),cap(p,(x+.15,1.32,z-.27),(x+.2,.95,z-.38),.07)),SCARF)
    add(np.minimum(cap(p,(x-.3,1.15,z),(x-.8,1.5,z-.1),.03),cap(p,(x+.3,1.15,z),(x+.68,1.55,z-.1),.03)),STICK)
    l=to_local(p,GO,GA)
    add(box(l,(0,1.42,0),(1.50,.70,.07)),SIGN)
    add(np.minimum(box(l,(-1.12,.4,.04),(.08,.6,.06)),box(l,(1.12,.4,.04),(.08,.6,.06))),POST)
    add(box(l,(0,2.15,0),(1.56,.085,.14),.07),SNOW)
    for fx,fz,s,ang in FAR:
        gy=float(ground(np.array(fx),np.array(fz)))-.05
        l=to_local(p,(fx,gy,fz),ang)/s
        n=np.array([.75,.75])/np.hypot(.75,.75)
        w=np.minimum(box(l,(0,.45,0),(.72,.5,.8)),
          np.maximum(np.maximum(np.abs(l[:,0])*n[0]+(l[:,1]-1.62)*n[1],.9-l[:,1]),np.abs(l[:,2])-.8))
        add(w*s,FWALL); add(roofd(l,.72,.72,.95,1.0,.09)*s,FROOF)
    for fx,fz,h in PINES:
        gy=float(ground(np.array(fx),np.array(fz)))
        add(np.minimum(cone(p,(fx,gy+.15,fz),h*.33,h*.65),cone(p,(fx,gy+h*.4,fz),h*.24,h*.6)),PINE)
    return np.array(ds), np.array(ms)
def dist(p): return scene(p)[0].min(0)

# ---------------------------------------------------------------- marcha de rayos
xs=(np.arange(W)*2+1.0); ys=np.arange(H)+.5
X,Y=np.meshgrid(xs,ys)
dx=(X.ravel()-160)/F; dy=(100-Y.ravel())/F
D=np.stack([dx, dy*CP-SP, dy*SP+CP],1); D/=np.linalg.norm(D,axis=1)[:,None]
N=W*H; t=np.full(N,3.0); act=np.arange(N); hit=np.zeros(N,bool)
for i in range(200):
    d=dist(EYE+D[act]*t[act,None]); t[act]+=d
    h=d<.0012*t[act]; hit[act[h]]=True
    act=act[(~h)&(t[act]<55)]
    if not len(act): break
Pt=EYE+D*t[:,None]
mat=np.full(N,SKY); hi=np.where(hit)[0]; ph=Pt[hi]
ds,ms=scene(ph); mat[hi]=ms[ds.argmin(0)]
e=.012; nn=np.zeros_like(ph)
for k in range(3):
    o=np.zeros(3); o[k]=e; nn[:,k]=dist(ph+o)-dist(ph-o)
nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-9
L=np.array([.62,.62,-.48]); L/=np.linalg.norm(L)
lam=np.clip(nn@L,0,1)
sh=np.ones(len(hi)); tt=np.full(len(hi),.06)          # sombras suaves
for i in range(40):
    d=dist(ph+nn*.03+L*tt[:,None]); sh=np.minimum(sh,np.clip(9*d/tt,0,1)); tt+=np.clip(d,.03,.5)
ao=np.clip(dist(ph+nn*.25)/.25,0,1)
shade=np.zeros(N); shade[hi]=(.20+.80*lam*(.25+.75*sh))*(.45+.55*ao)
norm=np.zeros((N,3)); norm[hi]=nn

# ---------------------------------------------------------------- color por material
BAY=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16.+1/32.
bay=np.tile(BAY,(H//4,W//4)).ravel()
col=np.zeros(N,int)
def ramp(idx,r,v):
    r=np.array(r); v=np.clip(v,0,.9999)*(len(r)-1)
    b=np.floor(v).astype(int); b2=np.minimum(b+1,len(r)-1)
    col[idx]=np.where(v-b>bay[idx],r[b2],r[b])
yy=Y.ravel()
I=mat==SKY; ramp(I,[0,6,6],(yy[I]-2)/95)
I=mat==SNOW
v=(shade[I]-.16)*1.22
pi=Pt[I]
path=boy_path()[::2]                      # huellas del trineo
dm=np.full(len(pi),9.)
for q in path: dm=np.minimum(dm,np.hypot(pi[:,0]-q[0],pi[:,2]-q[1]))
isg=np.abs(pi[:,1]-ground(pi[:,0],pi[:,2]))<.03
v=np.where(isg&(pi[:,2]<17)&(np.abs(dm-.13)<.055),v-.28,v)
v=np.where(pi[:,2]>19, v*.72, v)
ramp(I,[6,14,3,1],v)
door=to_world([[0,0,-HD-.9]],HO,HA)[0]    # luz calida de la puerta sobre la nieve
glow=np.zeros(N); ii=np.where(I)[0]
glow[ii]=np.where(isg,1-np.hypot(pi[:,0]-door[0],pi[:,2]-door[2]),0)
J=glow>bay*.9; col[J]=np.where(glow[J]>.45+bay[J]*.5,1,7)
I=mat==WALL; l=to_local(Pt[I],HO,HA); ln=to_local(norm[I]+np.array(HO),HO,HA)
front=ln[:,2]<-.7; side=ln[:,0]>.7
v=shade[I]*1.15+np.where(front,.22,.05)-.42*((l[:,1]/.2)%1<.22)
ramp(I,[0,9,8,8],v); c=col[I]
def rect(u,v,cx,cy,w,h): return (np.abs(u-cx)<w)&(np.abs(v-cy)<h)
u,vv,ud=l[:,0],l[:,1],l[:,2]
c[front&rect(u,vv,0,.42,.30,.50)]=1
c[front&rect(u,vv,0,.42,.24,.44)]=5
w=front&(np.hypot(u,vv-.62)<.15)&(np.hypot(u,vv-.62)>.07); c[w]=2
def window(sel,uu,cx,cy,w,h):
    o=sel&rect(uu,vv,cx,cy,w,h); i_=sel&rect(uu,vv,cx,cy,w-.06,h-.05); c[o]=1; c[i_]=7
    c[i_&((np.abs(uu-cx)<.028)|(np.abs(vv-cy)<.022))]=9
window(front,u,-.72,.62,.25,.27); window(front,u,.72,.62,.25,.27)
window(front,u,0,1.55,.24,.24)
window(side,ud,-.62,.62,.32,.27); window(side,ud,.62,.62,.32,.27)
col[I]=c
I=mat==DOORSTEP; col[I]=1
I=mat==BRICK; q=Pt[I]; ramp(I,[9,2,10],shade[I]*1.3)
b=((q[:,1]/.13)%1<.2); c=col[I]; c[b]=9; col[I]=c
I=mat==TREE; q=Pt[I]; v=(shade[I]-.10)*1.25
ramp(I,[6,5,5,13],v+.10*np.sin(q[:,1]*16+9*np.arctan2(q[:,2]-TO[2],q[:,0]-TO[0])))
c=col[I]
for y,r,h in TIERS:                       # nieve en la punta de las ramas
    rr=np.hypot(q[:,0]-TO[0],q[:,2]-TO[2]); k=(np.abs(q[:,1]-y-.07)<.075)&(rr>r*.75); c[k&(shade[I]>.25)]=1
col[I]=c
col[mat==TRUNK]=9
I=mat==SMAN; ramp(I,[14,3,1,1],shade[I]*1.5)
col[mat==CARROT]=8; col[mat==COAL]=0; col[mat==STICK]=9; col[mat==SIGN]=9
I=mat==HAT; ramp(I,[0,0,11],shade[I])
I=mat==SCARF; ramp(I,[2,2,10],shade[I])
I=mat==POST; q=to_local(Pt[I],GO,GA); col[I]=np.where(((q[:,1]*2.6+q[:,0]*2)%1)<.5,2,1)
I=mat==FWALL; ramp(I,[0,9,8],shade[I]*1.3)
for fx,fz,s,ang in FAR:
    q=to_local(Pt[I],(fx,float(ground(np.array(fx),np.array(fz)))-.05,fz),ang)/s
    near=(np.abs(q[:,2])<1)&(np.abs(q[:,0])<1)&(np.abs(q[:,1]-.55)<.2)
    k=near&(np.abs(np.abs(q[:,0])-.34)<.17)&(q[:,2]<-.7)
    k|=near&(np.abs(np.abs(q[:,2])-.38)<.18)&(np.abs(q[:,0])>.7)
    c=col[I]; c[k]=7; col[I]=c
I=mat==FROOF; ramp(I,[14,3,1],shade[I]*1.1)
I=mat==PINE; ramp(I,[0,6,5],shade[I]*1.4)

img=col.reshape(H,W); M=mat.reshape(H,W)
skym=M==SKY                               # luna y estrellas
r=np.hypot((X-262),(Y-27)); moon=(r<17)&skym
crat=(np.hypot(X-256,Y-22)<4)|(np.hypot(X-268,Y-32)<5)|(np.hypot(X-266,Y-18)<2.5)
img[moon]=np.where(crat[moon],15,7); img[moon&(np.hypot(X-267,Y-22)<13)&~crat]=1
img[skym&~moon&(r<27)&((27-r)/14>bay.reshape(H,W))]=14
for i in range(70):
    sx,sy=rng.randint(0,W),rng.randint(0,88)
    if skym[sy,sx] and r[sy,sx]>30: img[sy,sx]=1 if i%3 else 14

# ---------------------------------------------------------------- texto del letrero
FONT={'F':"11111 11000 11110 11000 11000 11000 11000",'E':"11111 11000 11110 11000 11000 11000 11111",
'L':"11000 11000 11000 11000 11000 11000 11111",'I':"11 11 11 11 11 11 11",'Z':"11111 00011 00110 00110 01100 11000 11111",
'N':"11001 11101 11111 11111 11011 11001 11001",'A':"01110 11011 11011 11111 11011 11011 11011",
'V':"11011 11011 11011 11011 11011 01110 00100",'D':"11110 11011 11011 11011 11011 11011 11110",
'0':"01110 11011 11011 11011 11011 11011 01110",'2':"01110 11011 00011 00110 01100 11000 11111",'6':"01110 11000 11000 11110 11011 11011 01110"}
sg=np.where(M==SIGN); x0,x1,y0,y1=sg[1].min(),sg[1].max(),sg[0].min(),sg[0].max()
print("letrero px",x0,x1,y0,y1)
def text(s,cy,c,sy):
    gl=[FONT[k].split() for k in s]; w=sum(len(g[0])+1 for g in gl)-1; x=(x0+x1+1-w)//2
    for g in gl:
        for j,row in enumerate(g):
            for i,b in enumerate(row):
                if b=='1': img[cy+j*sy:cy+j*sy+sy,x+i]=c
        x+=len(g[0])+1
text("FELIZ",y0+3,1,1); text("NAVIDAD",y0+12,7,2); text("2026",y0+28,1,1)

# ---------------------------------------------------------------- luces (color RAM animada)
def vis(p,tol=.35):
    sx,sy,z=project(p); i=np.clip(sy,0,199).astype(int); j=np.clip(sx/2,0,159).astype(int)
    tz=(t*(D@np.array([0,-SP,CP]))).reshape(H,W)
    return [(a,b) for a,b,c in zip(j,i,z) if c<tz[b,a]+tol]
pts=[(s_*s*HW,HH+RH-s*RH+.02,-HD-.28) for s in np.linspace(0,1.12,9) for s_ in (-1,1)]
hs=vis(to_world(pts,HO,HA))
hs+=vis(to_world([(HW*1.2,HH-.14,z) for z in np.linspace(-HD-.1,HD+.2,9)],HO,HA))
hs+=vis(to_world([(x,y,-HD-.05) for x,y in [(-.36,.2),(-.36,.55),(-.36,.9),(.36,.2),(.36,.55),(.36,.9),(0,1.02)]],HO,HA))
ts=[]
for k in range(120):                      # guirnalda en espiral
    f=k/120.; y=.55+f*3.35; a=f*2*np.pi*6.5
    r_=max([(rad*(1-(y-by)/hh)) for by,rad,hh in TIERS if by<=y<=by+hh] or [0])+.03
    ts.append((TO[0]+r_*np.cos(a),y,TO[2]+r_*np.sin(a)))
used={}
def place(lst,wd,ht):
    n=0
    for x,y in lst:
        cx,cy=x//4,y//8
        if (cx,cy) in used: continue
        used[(cx,cy)]=(min(x,cx*4+4-wd),min(max(y-1,cy*8),cy*8+8-ht),wd,ht,n%4); n+=1
place(hs,2,3); place(vis(np.array(ts),.12),2,3)
print("luces",len(used))

# ---------------------------------------------------------------- conversion a celdas
BG=6
dist2=((PAL[:,None]-PAL[None])**2*np.array([.3,.59,.11])).sum(-1)
bmp=bytearray(8000); scr=bytearray(1000); cram=bytearray(1000); fl=bytearray(1000); out=np.zeros((H,W),int)
FRONT=[WALL,TREE,TRUNK,HAT,SIGN,POST,BRICK,SMAN,SCARF,CARROT,COAL,STICK]
ll=[]
for cy in range(25):
    for cx in range(40):
        blk=img[cy*8:cy*8+8,cx*4:cx*4+4]; mm=M[cy*8:cy*8+8,cx*4:cx*4+4]
        cnt=np.bincount(blk.ravel(),minlength=16).astype(float)
        lt=used.get((cx,cy)); k=2 if lt else 3
        need=(not lt) and np.isin(mm,FRONT).mean()<=.12
        pres=[c for c in range(16) if cnt[c]>0 and c!=BG]
        best=None
        for cb in itertools.combinations(pres,min(k,len(pres))):
            cs=list(cb); e=(cnt*dist2[:,[BG]+cs].min(1)).sum()
            if need and 1 not in cs and len(cs)==k and (mm==SKY).any(): e+=2400
            if best is None or e<best[0]: best=(e,cs)
        cs=best[1]
        if need and 1 not in cs and len(cs)<3: cs=cs+[1]
        cs=cs+[0]*(k-len(cs))
        pal=[BG]+cs+([7] if lt else [])       # ranura 3 = color RAM (luces)
        idx=dist2[blk][:,:,pal[:k+1]].argmin(2)
        o=cy*40+cx
        if lt:
            px,py,wd,ht,gr=lt; idx[py-cy*8:py-cy*8+ht, px-cx*4:px-cx*4+wd]=3; ll.append((o,gr))
        for j in range(8): bmp[o*8+j]=int(idx[j,0]<<6|idx[j,1]<<4|idx[j,2]<<2|idx[j,3])
        scr[o]=pal[1]<<4|pal[2]; cram[o]=pal[3]
        fl[o]=pal.index(1) if need and 1 in pal else 0
        out[cy*8:cy*8+8,cx*4:cx*4+4]=np.array(pal)[idx]
for nm,dat in (("bitmap",bmp),("screen",scr),("colram",cram),("flakecell",fl)):
    open(OUT+"/"+nm+".bin","wb").write(dat)
with open(OUT+"/lights.asm","w") as f:
    f.write("; generado por render_scene.py\nNLIGHTS = %d\n"%len(ll))
    f.write("light_lo .byte "+",".join(str(a&255) for a,_ in ll)+"\n")
    f.write("light_hi .byte "+",".join(str((a+0xd800)>>8) for a,_ in ll)+"\n")
    f.write("light_gr .byte "+",".join(str(g) for _,g in ll)+"\n")
st=project((TO[0],TIERS[-1][0]+TIERS[-1][2]+.02,TO[2])); ch=project(to_world([(.55,2.8,.35)],HO,HA)[0])
print("estrella",st,"chimenea",ch)
with open(OUT+"/anchors.txt","w") as f: f.write("%d %d %d %d\n"%(st[0],st[1],ch[0],ch[1]))
if PREV: Image.fromarray(PAL[out].astype(np.uint8)).resize((960,600),0).save(PREV)
print("celdas que tapan la nieve:",sum(1 for o in range(1000) if fl[o]==0))
